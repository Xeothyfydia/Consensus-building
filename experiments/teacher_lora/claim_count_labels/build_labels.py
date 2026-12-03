"""Build outcome-blind claim-count-rule labels for the reviewed training archive.

Under the frozen claim-count rule the model sees evidence only for packets with
two or more claims. Those packets get a teacher judgment (raise, lower or hold,
i.e. log_odds_shift +0.1, -0.1 or 0). Packets with fewer than two claims are
shown without evidence and their target is hold by rule, so they are listed here
without an answer. Outcomes (the *_scores.jsonl files) are never read.

Run from the repository root:  python experiments/teacher_lora/claim_count_labels/build_labels.py
"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEACHER = HERE.parent
sys.path.insert(0, str(TEACHER))
sys.path.insert(0, str(HERE))
from runtime import parse  # noqa: E402
import train_labels  # noqa: E402
import validation_labels  # noqa: E402

ARCHIVE = TEACHER / "updated_dataset" / "updated_teacher_packets.zip"
ARCHIVE_SHA256 = "3dd26c48779e31a250f8f5bf1f3aabf2533794f09eda58c9583ec8ffa56d0264"
NOTEBOOK = TEACHER.parent.parent / "notebooks" / "evaluate_schema_constrained_forecasts.ipynb"
HELD_OUT = [
    TEACHER / "fresh_batch_2026_12" / "fresh_batch_2026_12.zip",
    TEACHER / "fresh_batch_2" / "fresh_batch_2.zip",
]


def old_labels():
    """The 57 earlier teacher labels: expanded_labels_33.jsonl plus the two lists embedded in the notebook."""
    rows = {}
    for line in (TEACHER / "expanded_labels_33.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            rows[row["event_key"]] = row["answer"]
    source = "\n".join("".join(cell["source"]) for cell in json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"])
    for match in re.finditer(r"\[json\.loads\(line\) for line in '(.*?)'\.splitlines\(\)\]", source):
        for line in match.group(1).encode().decode("unicode_escape").encode("latin-1").decode("utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                rows.setdefault(row["event_key"], row["answer"])
    assert len(rows) == 57, len(rows)
    return rows


def judgment(shift):
    return "crowd_too_low" if shift > 0 else "crowd_too_high" if shift < 0 else "no_change"


def template(packet):
    """No-change label for background-only packets (congressional roster or the California map change)."""
    text = " ".join(c["text"] for c in packet["evidence"]).lower()
    pct = f"{packet['crowd_probability'] * 100:.3g}%"
    if "proposition 50" in text:
        return dict(evidence=[1, 2], counterpoint=[2], rationale=(
            "The claims describe California's approved 2026 congressional map, so the district may not match the old one. "
            f"They give no polling or candidate evidence for the redrawn seat, so keep the crowd's {pct} forecast."))
    return dict(evidence=[1], counterpoint=[2], rationale=(
        "Claim 1 identifies the current officeholder and party. Claim 2 notes that the contract turns on the 2026 result "
        "and that incumbency is not a win probability. The packet has no polling, candidate or campaign evidence, "
        f"so keep the crowd's {pct} forecast."))


def main():
    data = ARCHIVE.read_bytes()
    assert hashlib.sha256(data).hexdigest() == ARCHIVE_SHA256
    old = old_labels()
    rows, counts = [], {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for split, prefix, labels in (("train", "t", train_labels), ("validation", "v", validation_labels)):
            packets = [json.loads(l) for l in archive.read(f"{split}_packets.jsonl").decode().splitlines() if l.strip()]
            multi = [p for p in packets if len(p["evidence"]) >= 2]
            remap = getattr(labels, "REMAP", {})
            used = set()
            for index, packet in enumerate(multi):
                tag = f"{prefix}{index:03d}"
                key = packet["event_key"]
                if tag in labels.NEW:
                    shift, evidence, counterpoint, rationale = labels.NEW[tag]
                    answer, source = dict(evidence=evidence, counterpoint=counterpoint, rationale=rationale, log_odds_shift=shift), "new"
                elif key in old:
                    answer = {k: v for k, v in old[key].items() if k != "judgment"}
                    source = "earlier"
                    if tag in remap:
                        shift, rationale = remap[tag]
                        answer["log_odds_shift"] = shift
                        if rationale:
                            answer["rationale"] = rationale
                        source = "earlier, shift mapped to the rule"
                    else:
                        assert answer["log_odds_shift"] in (0, 0.1, -0.1), (tag, answer["log_odds_shift"])
                else:
                    answer, source = dict(template(packet), log_odds_shift=0), "template"
                used.add(tag)
                answer = dict(judgment=judgment(answer["log_odds_shift"]), **answer)
                parse(json.dumps(answer), packet, legacy=True)
                assert answer["log_odds_shift"] in (0, 0.1, -0.1)
                rows.append(dict(event_key=key, split=split, claims=len(packet["evidence"]), source=source, answer=answer))
            assert set(labels.NEW) <= used and set(remap) <= used, sorted((set(labels.NEW) | set(remap)) - used)
            for packet in packets:
                if len(packet["evidence"]) < 2:
                    rows.append(dict(event_key=packet["event_key"], split=split, claims=len(packet["evidence"]), source="rule", answer=None))
            counts[split] = dict(packets=len(packets), two_or_more_claims=len(multi))
        held = set()
        families = {json.loads(l)["family"] for split in ("train", "validation")
                    for l in archive.read(f"{split}_scores.jsonl").decode().splitlines() if l.strip()}
    # Leakage: no held-out event key or family may appear in the training or validation splits.
    for path in HELD_OUT:
        with zipfile.ZipFile(path) as archive:
            for line in archive.read("scores.jsonl").decode().splitlines():
                if line.strip():
                    row = json.loads(line)
                    held.add(row["event_key"])
                    assert row["family"] not in families, row["family"]
    assert not held & {r["event_key"] for r in rows}
    out = HERE / "labels.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    summary = {}
    for split in ("train", "validation"):
        labelled = [r for r in rows if r["split"] == split and r["answer"]]
        summary[split] = dict(counts[split],
                              raise_=sum(r["answer"]["log_odds_shift"] > 0 for r in labelled),
                              lower=sum(r["answer"]["log_odds_shift"] < 0 for r in labelled),
                              hold=sum(r["answer"]["log_odds_shift"] == 0 for r in labelled),
                              sources={s: sum(r["source"] == s for r in labelled) for s in sorted({r["source"] for r in labelled})})
    summary["held_out_event_keys_checked"] = len(held)
    summary["labels_sha256"] = hashlib.sha256(out.read_bytes()).hexdigest()
    print(json.dumps(summary, indent=2).replace("raise_", "raise"))


if __name__ == "__main__":
    main()
