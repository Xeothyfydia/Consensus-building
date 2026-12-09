"""Build blinded teacher inputs. Argument: expanded multi_checkpoint_v1/full directory at c71f235."""
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/small_model_hard_numbers"))
from prompts import ANSWER_FORMAT, HN_GUIDANCE

def rows(path):
    with path.open() as stream:
        yield from map(json.loads, stream)

def stamp(value):
    if len(value) == 10:
        value += "T23:59:59.999999Z"
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

def dump(path, records):
    with path.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as out:
        for row in records:
            out.write((json.dumps(row, ensure_ascii=False) + "\n").encode())

def build(full):
    meta = {r["checkpoint_id"]: r for r in rows(full/"checkpoints.jsonl") if r["split"] in ("train", "validation")}
    extra = defaultdict(list)
    validation = ROOT/"experiments/validation_hard_numbers"
    for name in ("evidence.jsonl", "pass2/evidence_pass2.jsonl"):
        for r in rows(validation/name):
            for e in r["evidence"]:
                extra[r["checkpoint_id"]].append((e["published_at_utc"], e["text"], e["source_url"]))
    mix = ROOT/"experiments/small_model_hard_numbers/family_mix"
    for name in ("inputs_political", "inputs_political_followup", "inputs_political_supplement"):
        for r in rows(mix/(name+".jsonl")):
            for e in r["hard_numbers"]["data_points"]:
                if e["source"].startswith("http") and e["series"]:
                    extra[r["id"]].append((e["published"], e["series"], e["source"]))
    packets = []
    skipped = Counter()
    for split, expected in (("train", 2071), ("validation", 499)):
        teacher = list(rows(ROOT/f"training_data/multi_checkpoint_teacher/{split}.jsonl"))
        ids = {r["checkpoint_id"] for r in teacher}
        assert len(ids) == len(teacher) == expected and ids == {k for k,v in meta.items() if v["split"] == split}
        for r in teacher:
            key = r["checkpoint_id"]
            m = meta[key]
            assert all(m[k] == r[k] for k in ("family","as_of_utc","crowd_probability"))
            cutoff = min(stamp(m["as_of_utc"]),stamp(m["crowd_observed_at_utc"]))
            system, user = r["messages"][:2]
            assert [system["role"],user["role"]] == ["system","user"]
            body, guidance = user["content"].rsplit("\nThe crowd probability for Yes is ",1)
            assert guidance.startswith(f'{m["crowd_probability"]:.3f}.') and guidance.rstrip().endswith(ANSWER_FORMAT)
            base, _, legacy = body.partition("\nHARD NUMBERS\n")
            question = m["input"].splitlines()[0]
            assert question in base
            lines = []
            for line in base.splitlines():
                hit = re.match(r"^- (\d{4}-\d\d-\d\d):",line)
                if hit and stamp(hit[1]) >= cutoff:
                    skipped["timeline_lines_with_date_at_or_after_quote_day"] += 1
                    continue
                lines.append(line)
            evidence = []
            for line in legacy.splitlines():
                if line.startswith("- "):
                    hit = re.search(r", published (\d{4}-\d\d-\d\d)",line)
                    if hit and stamp(hit[1]) < cutoff:
                        evidence.append(line)
                    else:
                        skipped["legacy_measures_without_strict_prior_date"] += 1
            for date, fact, source in extra[key]:
                if stamp(date) < cutoff and not any(fact.casefold() in line.casefold() for line in evidence):
                    evidence.append(f"- {fact} (published {date}, {source})")
            if evidence:
                lines.extend(["","HARD NUMBERS",HN_GUIDANCE,"",*evidence])
            text = "\n".join(lines).rstrip()+"\n\nThe crowd probability for Yes is "+guidance
            timeline = any(re.match(r"^- \d{4}-\d\d-\d\d:",l) for l in lines)
            packets.append(dict(checkpoint_id=key,split=split,family=m["family"],event_key=m["event_key"],
                domain=m["domain"],as_of_utc=m["as_of_utc"],crowd_probability=m["crowd_probability"],
                evidence_class="hard_numbers" if evidence else "timeline_only" if timeline else "neither",
                messages=[system,dict(role="user",content=text)]))
    dump(HERE/"inputs.jsonl.gz",packets)
    print(dict(skipped))

if __name__ == "__main__":
    build(Path(sys.argv[1]))
