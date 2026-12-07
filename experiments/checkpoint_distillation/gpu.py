"""Single-GPU notebook helpers. Inference writes an atomic checkpoint per row."""
from copy import deepcopy
import json
from pathlib import Path
import random
import re
from time import monotonic

from pilot import OLD, blob, save
from prompts import messages, timeline_index, token_ids

STUDENT = "Qwen/Qwen2.5-1.5B-Instruct"
TEACHER = "Qwen/Qwen3-4B-Instruct-2507"
ALTERNATE_TEACHER = "Qwen/Qwen2.5-7B-Instruct"
PHI_TEACHER = "microsoft/Phi-4-mini-instruct"
GEMMA_TEACHER = "google/gemma-3-4b-it"
SMOLLM_TEACHER = "HuggingFaceTB/SmolLM3-3B"
BEFORE = "2026-03-16"


def revision(repo):
    source = blob(OLD, "experiments/teacher_rationales/common.py")
    # Reuse the upstream revision function without importing its single-cutoff dependencies.
    import ast
    fn = next(node for node in ast.parse(source).body
              if isinstance(node, ast.FunctionDef) and node.name == "pinned_revision")
    namespace = {}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "<upstream pinned_revision>", "exec"), namespace)
    pinned = namespace["pinned_revision"](repo, BEFORE)
    if pinned is None:
        raise RuntimeError(f"No revision of {repo} before {BEFORE}")
    return pinned[0]


def load_model(repo, pin, train=False):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if not torch.cuda.is_available():
        raise RuntimeError("This notebook requires one CUDA GPU.")
    tokenizer = AutoTokenizer.from_pretrained(repo, revision=pin)
    if repo == SMOLLM_TEACHER:
        tokenizer.forecasting_no_think = True
    model_class = AutoModelForCausalLM
    if repo == GEMMA_TEACHER:
        from transformers import AutoModelForImageTextToText, AutoProcessor

        model_class = AutoModelForImageTextToText
        if not tokenizer.chat_template:
            tokenizer.chat_template = AutoProcessor.from_pretrained(repo, revision=pin).chat_template
    placement = {"device_map": {"": 0}}
    if not train:
        # Leave space for the 7B model's generation cache, activations and offload transfers.
        gpu_weight_budget = "11GiB" if repo == ALTERNATE_TEACHER else "14GiB"
        placement = {
            "device_map": "auto",
            "max_memory": {0: gpu_weight_budget, "cpu": "12GiB"},
            "offload_folder": "offload",
        }
    model = model_class.from_pretrained(repo, revision=pin, torch_dtype=torch.float16, **placement)
    return model, tokenizer


JSON_FENCE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.I | re.S)
SMOKE_SIZE = 20
SMOKE_MINIMUM = 18
GASOLINE_EXAMPLE = "kalshi:KXAAAGASM-26AUG31-4.10@20260730"


def decode_forecast(text, thinking=False, require_rationale=False):
    if "</think>" in text:
        text = text.split("</think>", 1)[1]
    elif thinking or "<think>" in text:
        raise ValueError("unfinished reasoning")
    text = text.strip()
    fence = JSON_FENCE.fullmatch(text)
    if fence:
        text = fence.group(1)
    try:
        result = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f"invalid JSON at character {error.pos}: {error.msg}") from error
    if not isinstance(result, dict):
        raise ValueError("response is not a JSON object")
    p = result.get("probability")
    if type(p) not in (int, float) or not 0 <= p <= 1:
        raise ValueError("probability must be a number in [0,1]")
    rationale = result.get("rationale", "")
    if not isinstance(rationale, str) or (require_rationale and not rationale.strip()):
        raise ValueError("missing or invalid rationale")
    return {"probability": float(p), "rationale": rationale.strip()}


def parse_forecast(text, thinking=False):
    try:
        return decode_forecast(text, thinking)
    except ValueError:
        return None


def completion(model, tokenizer, conversation, max_new_tokens):
    import torch

    tokens = torch.tensor([token_ids(tokenizer, conversation)], device=model.device)
    config = deepcopy(model.generation_config)
    config.do_sample = False
    config.temperature = None
    config.top_p = None
    config.top_k = None
    with torch.inference_mode():
        output = model.generate(input_ids=tokens, attention_mask=torch.ones_like(tokens),
                                generation_config=config, max_new_tokens=max_new_tokens,
                                pad_token_id=tokenizer.eos_token_id)
    generated = output[0, tokens.shape[1]:]
    return tokenizer.decode(generated, skip_special_tokens=True), len(generated)


def generate(model, tokenizer, conversation, max_new_tokens=128):
    return completion(model, tokenizer, conversation, max_new_tokens)[0]


def smoke_rows(rows):
    train = sorted((row for row in rows if row["split"] == "train"),
                   key=lambda row: row["checkpoint_id"])
    example = next(row for row in train if row["checkpoint_id"] == GASOLINE_EXAMPLE)
    remaining = [row for row in train if row is not example]
    return [example, *random.Random(604).sample(remaining, SMOKE_SIZE - 1)]


class TeacherRunner:
    def __init__(self, teacher=TEACHER):
        from transformers import AutoTokenizer

        self.student_tokenizer = AutoTokenizer.from_pretrained(STUDENT, revision=revision(STUDENT))
        self.teacher = teacher
        self.pin = revision(teacher)
        self.input_token_limit = 1536 if teacher in (PHI_TEACHER, GEMMA_TEACHER, SMOLLM_TEACHER) else 896
        self.model, self.tokenizer = load_model(teacher, self.pin)
        self.prompt_tokenizer = self.tokenizer if teacher == TEACHER else AutoTokenizer.from_pretrained(
            TEACHER, revision=revision(TEACHER)
        )
        self.entries = timeline_index()

    def run(self, rows, output, progress=False):
        output = Path(output)
        diagnostic_path = output.with_name(output.stem + "_diagnostics.json")
        results = json.loads(output.read_text()) if output.exists() else {}
        diagnostics = json.loads(diagnostic_path.read_text()) if diagnostic_path.exists() else {}
        pending = [row for row in rows if results.get(row["checkpoint_id"]) is None]
        if progress:
            print(f"{len(rows) - len(pending)}/{len(rows)} forecasts already saved.", flush=True)
        started = monotonic()
        for index, row in enumerate(pending, 1):
            identifier = row["checkpoint_id"]
            if progress:
                print(f"Generating forecast {index}/{len(pending)}: {identifier}", flush=True)
            limit = 896
            prompt = messages(row, self.entries, "rationale", self.student_tokenizer, limit=limit)
            while len(token_ids(self.prompt_tokenizer, prompt)) > 896:
                limit -= 32
                prompt = messages(row, self.entries, "rationale", self.student_tokenizer, limit=limit)
            if len(token_ids(self.tokenizer, prompt)) > self.input_token_limit:
                raise ValueError(f"Shared prompt exceeds teacher token budget: {identifier}")
            attempts = diagnostics.setdefault(identifier, [])
            results[identifier] = None
            for budget in (128, 256):
                raw, count = completion(self.model, self.tokenizer, prompt, budget)
                error = None
                try:
                    results[identifier] = decode_forecast(raw, require_rationale=True)
                except ValueError as exc:
                    error = str(exc)
                attempts.append({"raw": raw, "generated_tokens": count, "token_limit": budget,
                                 "hit_token_limit": count >= budget, "error": error})
                save(diagnostic_path, diagnostics)
                save(output, results)
                if progress:
                    print(f"  Saved {count} generated tokens: {error or 'valid forecast'}", flush=True)
                if error is None:
                    break
            if progress:
                elapsed = monotonic() - started
                processed = len(rows) - len(pending) + index
                estimate = f" | ETA {elapsed / index * (len(pending) - index) / 60:.1f}m" if index >= 3 else ""
                status = "saved" if error is None else "saved null (retry on resume)"
                print(f"{processed}/{len(rows)} processed | {status} | elapsed {elapsed / 60:.1f}m{estimate}",
                      flush=True)
        return results


def cached_predictions(path, rows, predict):
    import json

    values = json.loads(path.read_text()) if path.exists() else {}
    for row in rows:
        identifier = row["checkpoint_id"]
        if identifier not in values:
            values[identifier] = predict(row)
            save(path, values)
    return values


def choice_scores(model, tokenizer, conversation, choices):
    import torch

    ids = token_ids(tokenizer, conversation)
    choice_ids = [tokenizer.encode(choice, add_special_tokens=False) for choice in choices]
    if any(len(tokens) != 1 for tokens in choice_ids):
        raise ValueError(f"Choices must have one token: {choices}")
    with torch.inference_mode():
        logits = model(input_ids=torch.tensor([ids], device=model.device),
                       use_cache=False).logits[0, -1].float()
    return torch.log_softmax(logits, dim=0)[[tokens[0] for tokens in choice_ids]].tolist()


def frozen_arms(rows, directory, targets):
    import numpy as np
    from scipy.special import softmax
    from sklearn.linear_model import LogisticRegression
    from score import logit

    model, tokenizer = load_model(STUDENT, revision(STUDENT))
    entries = timeline_index()
    arms = ("probe", "per_fact")
    for arm in arms:
        def features(row):
            if arm == "probe":
                scores = choice_scores(model, tokenizer, messages(row, entries, "direction", tokenizer),
                                       ("Raise", "Lower", "Hold"))
            else:
                facts = row["facts"] if row["hard"] or row["family"] != "us-midterms-2026" else []
                ratings = [softmax(choice_scores(model, tokenizer,
                                                messages(row, entries, "fact", tokenizer, fact=fact),
                                                ("Yes", "No", "Hold"))) for fact in facts]
                scores = np.mean(ratings, axis=0).tolist() if ratings else [0.0, 0.0, 1.0]
            return [logit(row["crowd_probability"]), *scores]

        values = cached_predictions(directory / f"{arm}_features.json", rows, features)
        train = [row["checkpoint_id"] for row in rows if row["split"] == "train"]
        fit = LogisticRegression(C=1, max_iter=1000).fit([values[key] for key in train],
                                                         [targets[key] for key in train])
        keys = list(values)
        probabilities = fit.predict_proba([values[key] for key in keys])[:, 1]
        save(directory / f"{arm}.json", dict(zip(keys, probabilities.tolist())))


def lora_arm(rows, forecasts, directory, targets, arm):
    import json

    import torch
    from peft import LoraConfig, get_peft_model
    from scipy.special import softmax
    from transformers import Trainer, TrainingArguments, set_seed
    from transformers.trainer_utils import get_last_checkpoint

    model, tokenizer = load_model(STUDENT, revision(STUDENT), train=True)
    entries = timeline_index()
    set_seed(604)
    model.config.use_cache = False
    model = get_peft_model(model, LoraConfig(r=8, lora_alpha=16, target_modules=["q_proj", "v_proj"],
                                            task_type="CAUSAL_LM"))
    model.enable_input_require_grads()
    mode = {"imitation": "rationale", "direct_outcome": "outcome"}.get(arm, "probability")
    dataset = []
    for row in rows:
        if row["split"] != "train":
            continue
        key = row["checkpoint_id"]
        teacher = forecasts.get(key)
        if arm == "direct_outcome":
            answer = "Yes" if targets[key] else "No"
        else:
            if teacher is None or (arm == "imitation" and not teacher["rationale"]):
                continue
            p = teacher["probability"]
            if arm == "outcome_filtered" and abs(p - targets[key]) >= abs(row["crowd_probability"] - targets[key]):
                continue
            answer = json.dumps({"probability": round(p, 4), **(
                {"rationale": teacher["rationale"]} if arm == "imitation" else {})})
        prompt = messages(row, entries, mode, tokenizer, limit=896)
        prefix = token_ids(tokenizer, prompt)
        completion = tokenizer.encode(answer, add_special_tokens=False) + [tokenizer.eos_token_id]
        if len(prefix) + len(completion) > 1024:
            continue
        dataset.append({"input_ids": prefix + completion, "attention_mask": [1] * (len(prefix) + len(completion)),
                        "labels": [-100] * len(prefix) + completion})
    if not dataset:
        raise ValueError(f"No training rows for {arm}")
    run = directory / arm

    def predict(row, predictor):
        prompt = messages(row, entries, mode, tokenizer)
        if mode == "outcome":
            return float(softmax(choice_scores(predictor, tokenizer, prompt, ("No", "Yes")))[1])
        result = parse_forecast(generate(predictor, tokenizer, prompt))
        return result["probability"] if result else row["crowd_probability"]

    from transformers import TrainerCallback

    class Evaluation(TrainerCallback):
        def on_epoch_end(self, args, state, control, **kwargs):
            epoch = round(state.epoch)
            if epoch not in (1, 2):
                return
            predictor = kwargs["model"]
            predictor.eval()
            try:
                cached_predictions(directory / f"{arm}_epoch{epoch}.json",
                                   [row for row in rows if row["split"] == "validation"],
                                   lambda row: predict(row, predictor))
            finally:
                predictor.train()

    args = TrainingArguments(
        output_dir=str(run), num_train_epochs=2, per_device_train_batch_size=1,
        gradient_accumulation_steps=8, learning_rate=1e-4, fp16=True, gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False}, optim="adamw_torch",
        save_strategy="steps", save_steps=5, save_total_limit=2, report_to="none", seed=604,
    )
    trainer = Trainer(model=model, args=args, train_dataset=dataset, callbacks=[Evaluation()],
                      data_collator=lambda batch: {key: torch.tensor([batch[0][key]])
                                                  for key in ("input_ids", "attention_mask", "labels")})
    last = get_last_checkpoint(str(run)) if run.exists() else None
    trainer.train(resume_from_checkpoint=last)
