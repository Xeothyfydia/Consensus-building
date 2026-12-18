"""Matched rationale SFT, one independent adapter per teacher."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "teacher_cpu_preflight"
MODEL = "Qwen/Qwen3.5-2B"
REV = "15852e8c16360a2fea060d615a32b45270f8a8fc"
TEACHER_REV = "97f5941bf617e31c5e237364a8602ce3f03a551a"


def load_rows(path, split):
    with gzip.open(path, "rt") as stream:
        return [r for r in map(json.loads, stream) if r["split"] == split]


def prepare(teacher, directory):
    train = load_rows(DATA / "training_quality/train.jsonl.gz", "train")
    val = load_rows(DATA / "inputs.jsonl.gz", "validation")
    assert len({r["checkpoint_id"] for r in train + val}) == len(train) + len(val) == 2570
    assert len(train) == 2071 and len(val) == 499
    labels = json.loads((HERE / "validation_labels_DO_NOT_PROMPT.json").read_text())
    codex_path = HERE.parents[1] / "training_data/multi_checkpoint_teacher/train.jsonl"
    with codex_path.open() as stream:
        codex = {r["checkpoint_id"]: r for r in map(json.loads, stream)}
    assert set(codex) == {r["checkpoint_id"] for r in train}
    excluded = set(json.loads((DATA / "training_quality/verification.json").read_text())["train_ids_to_exclude_for_strict_family_holdout"])
    examples = []
    gains = []
    for row in val + train:
        key = row["checkpoint_id"]
        path = directory / (hashlib.sha256(key.encode()).hexdigest() + ".json")
        rec = json.loads(path.read_text())
        assert rec["checkpoint_id"] == key and rec["revision"] == TEACHER_REV
        valid = rec["error"] is None and isinstance(rec["probability"], (int, float)) and 0 <= rec["probability"] <= 1
        if row["split"] == "validation":
            y, crowd = labels[row["event_key"]], row["crowd_probability"]
            p = rec["probability"] if valid else crowd
            gains.append((crowd-y)**2 - (p-y)**2)
            continue
        if key in excluded or not valid:
            continue
        target = codex[key]["messages"][-1] if teacher == "codex" else {"role":"assistant","content":rec["answer"]}
        assert target["role"] == "assistant" and target["content"].strip().startswith("RATIONALE:")
        assert [m["role"] for m in row["messages"]] == ["system","user"]
        examples.append((row["messages"], target["content"]))
    gain = sum(gains)/len(gains)
    print(f"Training pairs: {len(examples)}, 27B validation Brier gain vs crowd: {gain:+.6f}", flush=True)
    if teacher == "27b" and gain <= 0:
        print("Skipping 27B student: teacher failed the positive validation gain criterion.")
        return []
    return examples


def append_feedback(tok,item,question,verdict):
    # Keep the original response and its end token unchanged. Only supervise
    # the verdict and its end token in the auxiliary Qwen chat turn.
    assert verdict in ("HELPED","HURT")
    eos=tok.convert_tokens_to_ids("<|im_end|>")
    assert item["labels"][-1]==item["input_ids"][-1]==eos
    suffix="\n<|im_start|>user\n"+question+"<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    context=tok(suffix,add_special_tokens=False).input_ids
    target=tok(verdict,add_special_tokens=False).input_ids+[eos]
    item["input_ids"].extend(context+target)
    item["labels"].extend([-100]*len(context)+target)


def run(args, *, examples=None, model_id=MODEL, revision=REV):
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import (AutoModelForImageTextToText, AutoTokenizer, DataCollatorForSeq2Seq,
                              Trainer, TrainingArguments, set_seed)
    if examples is None:
        examples = prepare(args.teacher,args.forecasts)
    if not examples:
        return
    out = args.output / args.teacher
    out.mkdir(parents=True,exist_ok=True)
    fingerprint = hashlib.sha256(json.dumps(examples,ensure_ascii=False).encode()).hexdigest()
    manifest = out / "dataset.sha256"
    if manifest.exists() and manifest.read_text().strip() != fingerprint:
        raise RuntimeError("Training data changed since previous allocation")
    manifest.write_text(fingerprint+"\n")
    if (out/"complete").exists():
        return
    set_seed(42)
    tok = AutoTokenizer.from_pretrained(model_id,revision=revision)
    items = []
    for msgs,target,*extra in examples:
        prompt = tok.apply_chat_template(msgs,enable_thinking=False,tokenize=False,add_generation_prompt=True)
        ids = tok(prompt,add_special_tokens=False).input_ids
        answer = tok(target,add_special_tokens=False).input_ids + [tok.convert_tokens_to_ids("<|im_end|>")]
        item={"input_ids":ids+answer,"labels":[-100]*len(ids)+answer}
        if extra:
            assert len(extra)==1
            if extra[0] is not None:
                append_feedback(tok,item,*extra[0])
        items.append(item)
    model = AutoModelForImageTextToText.from_pretrained(model_id,revision=revision,dtype=torch.bfloat16)
    model.config.use_cache = False
    model = get_peft_model(model,LoraConfig(task_type="CAUSAL_LM",r=16,lora_alpha=32,lora_dropout=.05,
        target_modules=r".*\.layers\.\d+\..*(q_proj|v_proj|in_proj_qkv)"))
    config = TrainingArguments(output_dir=str(out),num_train_epochs=3,per_device_train_batch_size=2,
        gradient_accumulation_steps=8,learning_rate=1e-4,weight_decay=0,bf16=True,
        gradient_checkpointing=True,gradient_checkpointing_kwargs={"use_reentrant":False},
        save_strategy="steps",save_steps=25,save_total_limit=3,logging_steps=10,report_to="none",seed=42)
    trainer = Trainer(model=model,args=config,train_dataset=items,
        data_collator=DataCollatorForSeq2Seq(tok,pad_to_multiple_of=8))
    checkpoints = [p for p in out.glob("checkpoint-*") if all((p/f).is_file() for f in
        ("trainer_state.json","optimizer.pt","scheduler.pt","adapter_model.safetensors","rng_state.pth"))]
    resume = max(checkpoints,key=lambda p:int(p.name.split("-")[-1])) if checkpoints else None
    trainer.train(resume_from_checkpoint=str(resume) if resume else None)
    trainer.save_model(str(out/"adapter"))
    (out/"complete").write_text(f"{trainer.state.global_step} steps\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("teacher",choices=["codex","27b"])
    parser.add_argument("forecasts",type=Path)
    parser.add_argument("output",type=Path)
    run(parser.parse_args())
