"""Family-grouped BTF-3 SOTA calibration and matched scalar LoRA runs."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import expit, logit
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit

DATA_HASH = 'df73cad5949125445bb6c5eb2361855d8a33daea803dd2cde109ed7c1d636333'
SEED = 42
MAX_TOKENS = 1024
MAX_SHIFT = 0.5
QWEN35 = "Qwen/Qwen3.5-2B"
QWEN35_REVISION = "15852e8c16360a2fea060d615a32b45270f8a8fc"
RATIONALE_RESERVE = 256
# Broad clusters deliberately keep shared decision processes together.
TOPICS = {
    'middle-east-conflict': r'iran|hormuz|israel|gaza|lebanon|hezbollah|houthi',
    'russia-ukraine': r'russia|ukrain|putin|zelensky|donbas',
    'uk-politics': r'starmer|burnham|labour|reform uk|makerfield|farage|scotland',
    'fed-policy': r'federal reserve|fomc|jerome powell|kevin warsh|fed (?:chair|rate)',
    'colombia-election': r'colombi|cepeda|espriella|paloma valencia',
    'peru-election': r'peru|fujimori|lopez aliaga',
    'space-launches': r'starship|spacex|artemis|new glenn|blue origin|rocket lab',
    'ai-models': r'openai|anthropic|claude|deepseek|gemini|chatgpt|gpt[ -]|qwen|grok|llama|openrouter',
    'us-courts': r'supreme court|scotus',
    'us-elections': r'midterm|congressional district|u\.s\. house|u\.s\. senate|democratic primary|republican primary|gubernatorial',
    'canada-politics': r'carney|british columbia|canadian|canada|quebec',
    'china-taiwan': r'china|taiwan|xi jinping',
    'brazil-politics': r'brazil|bolsonaro|lula',
    'french-politics': r'france|french|macron|le pen',
    'crypto': r'bitcoin|ethereum|stablecoin|solana',
    'apple': r'apple|iphone|wwdc',
    'microsoft': r'microsoft|windows',
}


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DATA_HASH:
        raise ValueError('Use the pinned BTF-3 SOTA archive')
    with gzip.open(path, 'rt', encoding='utf-8') as source:
        return sorted(map(json.loads, source), key=lambda r: r['event_key'])


def families(rows):
    parent = list(range(len(rows)))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    def join(i, j):
        a, b = sorted((root(i), root(j)))
        parent[b] = a

    # Titles and rules only. Related cases are linked before assigning any split.
    titles = [r['input']['question'].lower() for r in rows]
    rules = [r['input']['resolution_criteria'].lower() for r in rows]
    for pattern in TOPICS.values():
        hits = [i for i, title in enumerate(titles) if re.search(pattern, title)]
        for i in hits[1:]:
            join(i, hits[0])
    for documents, cutoff in ((titles, 0.60), (rules, 0.83)):
        features = TfidfVectorizer(analyzer='char', ngram_range=(3, 5), min_df=2).fit_transform(documents)
        similarity = (features @ features.T).tocoo()
        for i, j, value in zip(similarity.row, similarity.col, similarity.data):
            if i < j and value >= cutoff:
                join(i, j)
    return np.array([rows[root(i)]['event_key'] for i in range(len(rows))])


def partition(rows, groups):
    # Search deterministic group assignments for approximate 70/15/15 row counts.
    # Labels and Brier scores are never used to choose a partition.
    indices = np.arange(len(rows))
    target = np.array([.70, .15, .15])
    candidates = []
    for seed in range(SEED, SEED + 512):
        train, hold = next(GroupShuffleSplit(test_size=.30, random_state=seed).split(indices, groups=groups))
        val, test = next(GroupShuffleSplit(test_size=.50, random_state=seed).split(hold, groups=groups[hold]))
        folds = (train, hold[val], hold[test])
        candidates.append((sum(abs(np.array(list(map(len, folds))) / len(rows) - target)), folds))
    folds = min(candidates, key=lambda item: item[0])[1]
    assert len(set(groups)) == sum(len(set(groups[i])) for i in folds)
    return dict(zip(('train', 'validation', 'test'), folds))


def adjusted(p, shift):
    return expit(logit(p) + shift)


def brier(p, y):
    return float(np.mean((p - y) ** 2))


def baselines(p, y, train, test):
    shift = minimize_scalar(lambda s: brier(adjusted(p[train], s), y[train]),
                            bounds=(-6, 6), method='bounded').x
    x = logit(np.clip(p, 1e-6, 1 - 1e-6)).reshape(-1, 1)
    platt = LogisticRegression(C=1e6).fit(x[train], y[train])
    return dict(raw_sota=p[test], global_shift=adjusted(p[test], shift),
                platt=platt.predict_proba(x[test])[:, 1]), float(shift)


def train_lora(rows, folds, include_analysis, output, base):
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModel, AutoTokenizer

    torch.manual_seed(SEED)
    rng = np.random.default_rng(SEED)
    stronger = base == QWEN35
    revision = QWEN35_REVISION if stronger else None
    tokenizer = AutoTokenizer.from_pretrained(base, revision=revision)
    microbatch = 1 if stronger else 4
    use_bfloat16 = stronger and torch.cuda.is_bf16_supported()
    amp_dtype = torch.bfloat16 if use_bfloat16 else torch.float16
    tokenizer.padding_side = "right"

    def encode(row):
        item = row['input']
        lead = (f"SOTA probability of Yes: {row['crowd_probability']:.6f}\n"
                f"Question: {item['question']}\nResolution criteria: {item['resolution_criteria']}\n"
                f"Background: {item['event_details']}\n")
        prefix = tokenizer.encode(lead, add_special_tokens=False)
        rationale = tokenizer.encode('SOTA rationale: ' + item['analysis'], add_special_tokens=False)
        prefix = prefix[:MAX_TOKENS - 1 - RATIONALE_RESERVE]
        budget = MAX_TOKENS - 1 - len(prefix)
        kept = rationale[:budget] if include_analysis else []
        tokens = prefix + kept + [tokenizer.eos_token_id]
        return tokens, len(kept), len(rationale)

    encoded = [encode(row) for row in rows]
    truncation = {}
    for name, fold in folds.items():
        partial = sum(0 < encoded[i][1] < encoded[i][2] for i in fold)
        absent = sum(encoded[i][1] == 0 for i in fold)
        truncation[name] = dict(partial=partial, absent=absent, total=len(fold),
                                affected_rate=(partial + absent) / len(fold))
    if include_analysis:
        print('Rationale token coverage', truncation)

    if stronger:
        from transformers import AutoModelForImageTextToText
        checkpoint = AutoModelForImageTextToText.from_pretrained(
            base, revision=revision, dtype=torch.bfloat16 if use_bfloat16 else torch.float32)
        backbone = checkpoint.model.language_model
        del checkpoint
    else:
        backbone = AutoModel.from_pretrained(base)
    model = get_peft_model(backbone, LoraConfig(
        r=8, lora_alpha=16, lora_dropout=.05, target_modules=['q_proj', 'v_proj'])).cuda()
    head = torch.nn.Linear(model.config.hidden_size, 1).cuda()
    torch.nn.init.zeros_(head.weight)
    torch.nn.init.zeros_(head.bias)
    params = [p for p in model.parameters() if p.requires_grad] + list(head.parameters())
    optimizer = torch.optim.AdamW(params, lr=1e-4)
    scaler = torch.amp.GradScaler('cuda', enabled=not use_bfloat16)

    def batch(indices):
        ids = [encoded[i][0] for i in indices]
        inputs = tokenizer.pad({'input_ids': ids}, padding=True, return_tensors='pt').to('cuda')
        with torch.autocast('cuda', dtype=amp_dtype):
            h = model(**inputs, use_cache=False).last_hidden_state
        last = inputs.attention_mask.sum(1) - 1
        shift = MAX_SHIFT * torch.tanh(head(h[torch.arange(len(ids), device='cuda'), last].float()).squeeze(1))
        p = torch.tensor([rows[i]['crowd_probability'] for i in indices], device='cuda')
        y = torch.tensor([rows[i]['label'] for i in indices], device='cuda', dtype=torch.float32)
        return torch.sigmoid(torch.logit(p) + shift), shift, y

    def batches(indices, size):
        return (indices[i:i+size] for i in range(0, len(indices), size))

    @torch.inference_mode()
    def infer(indices):
        model.eval()
        head.eval()
        return np.concatenate([batch(b)[0].cpu().numpy() for b in batches(indices, microbatch)])

    validation = folds['validation']
    labels = np.array([rows[i]['label'] for i in validation])
    best = brier(np.array([rows[i]['crowd_probability'] for i in validation]), labels)
    selected = 0
    for epoch in range(1, 4):
        model.train()
        head.train()
        for indices in batches(rng.permutation(folds['train']), 4):
            optimizer.zero_grad(set_to_none=True)
            for part in batches(indices, microbatch):
                p, shift, y = batch(part)
                loss = ((p-y).square().sum() + .01 * shift.square().sum()) / len(indices)
                if not torch.isfinite(loss):
                    raise FloatingPointError('Non-finite training loss')
                scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            scaler.step(optimizer)
            scaler.update()
        score = brier(infer(validation), labels)
        print(f'Epoch {epoch}, validation Brier {score:.6f}')
        if score < best:
            best, selected = score, epoch
            model.save_pretrained(output / 'adapter')
            torch.save(head.state_dict(), output / 'head.pt')
    if selected:
        from peft import set_peft_model_state_dict
        from peft.utils import load_peft_weights
        set_peft_model_state_dict(model, load_peft_weights(output / 'adapter', device='cuda'))
        head.load_state_dict(torch.load(output / 'head.pt', weights_only=True))
        test = infer(folds['test'])
    else:
        test = np.array([rows[i]['crowd_probability'] for i in folds['test']])
    return test, dict(selected_epoch=selected, validation_brier=best, rationale_coverage=truncation if include_analysis else None)


def report(rows, groups, test, forecasts):
    y = np.array([rows[i]['label'] for i in test])
    losses = {k: (v-y)**2 for k,v in forecasts.items()}
    rng = np.random.default_rng(SEED)
    clusters = [np.flatnonzero(groups[test] == k) for k in sorted(set(groups[test]))]
    intervals = {}
    for ref, values in losses.items():
        if 'with_analysis' not in losses or ref == 'with_analysis':
            continue
        gain = values - losses['with_analysis']
        if len(clusters) >= 8:
            draws = [gain[np.concatenate([clusters[j] for j in rng.integers(len(clusters), size=len(clusters))])].mean()
                     for _ in range(3000)]
            intervals[ref] = dict(mean=float(gain.mean()), ci95=np.quantile(draws, [.025, .975]).tolist())
    return dict(brier={k: float(v.mean()) for k,v in losses.items()}, family_count=len(clusters),
                gain_over=intervals, predictions=[
                    dict(event_key=rows[i]['event_key'], family=str(groups[i]), outcome=int(y[j]),
                         forecasts={k: float(v[j]) for k,v in forecasts.items()},
                         brier={k: float(v[j]) for k,v in losses.items()},
                         gain_from_analysis={k: float(v[j]-losses['with_analysis'][j])
                                             for k,v in losses.items() if k != 'with_analysis'}
                         if 'with_analysis' in losses else {})
                    for j,i in enumerate(test)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--train', action='store_true')
    parser.add_argument('--model', choices=('Qwen/Qwen2.5-0.5B', QWEN35), default='Qwen/Qwen2.5-0.5B')
    parser.add_argument('--split', type=Path)
    args = parser.parse_args()
    rows = load(args.data)
    if args.split:
        with gzip.open(args.split, 'rt', encoding='utf-8') as handle:
            frozen = json.load(handle)
        if set(frozen) != {'train', 'validation', 'test'}:
            raise ValueError('Invalid split names')
        assignments = [(k, fold, group) for fold, mapping in frozen.items() for k, group in mapping.items()]
        if len(assignments) != len(rows) or {k for k, _, _ in assignments} != {r['event_key'] for r in rows}:
            raise ValueError('Split manifest does not match the dataset')
        lookup = {k: (fold, group) for k, fold, group in assignments}
        groups = np.array([lookup[r['event_key']][1] for r in rows])
        folds = {name: np.array([i for i,r in enumerate(rows) if lookup[r['event_key']][0] == name])
                 for name in ('train', 'validation', 'test')}
        if sum(len(set(groups[i])) for i in folds.values()) != len(set(groups)):
            raise ValueError('Group crosses folds')
    else:
        groups = families(rows)
        folds = partition(rows, groups)
    args.output.mkdir(exist_ok=True, parents=True)
    splits = {name: dict(questions=len(idx), families=len(set(groups[idx]))) for name, idx in folds.items()}
    print(splits)
    (args.output / 'split_manifest.json').write_text(json.dumps(
        {name: {rows[i]['event_key']: str(groups[i]) for i in idx} for name, idx in folds.items()}, indent=2),
        encoding='utf-8')
    p = np.array([r['crowd_probability'] for r in rows])
    y = np.array([r['label'] for r in rows])
    forecasts, shift = baselines(p, y, folds['train'], folds['test'])
    runs = {}
    if args.train:
        import torch
        if not torch.cuda.is_available():
            raise RuntimeError('Use a CUDA-enabled Colab GPU runtime')
        for name in ('without_analysis', 'with_analysis'):
            forecasts[name], runs[name] = train_lora(rows, folds, name == 'with_analysis', args.output / name, args.model)
            torch.cuda.empty_cache()
    result = report(rows, groups, folds['test'], forecasts)
    result.update(splits=splits, global_shift=shift, runs=runs, model=args.model,
                  model_revision=QWEN35_REVISION if args.model == QWEN35 else None)
    (args.output / 'report.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(result['brier'])


if __name__ == '__main__':
    main()
