"""Test 1: give each validation/test question a much longer background, built from the full text of
its own verified pre-forecast background sources.

The single-cutoff rows carry a short summary of those sources (median about 40 words). The archived
payloads of the same sources are stored locally (work/simple_forecasting, work/historical_archive_payloads),
hash-checked and captured before the forecast date. Here each source is converted to plain text
(Wikipedia wikitext, HTML or PDF), split into sentences, and the most relevant sentences are kept
until the whole background (summary plus excerpts) reaches 2,048 estimated tokens:
  1. sentences that contain one of the reviewer's support quotes for that source, plus 2 neighbours on each side;
  2. then the sentences that share the most content words with the question and resolution criteria.
Kept sentences are shown per source in document order, with "..." marking gaps.

Only the background_sources block of event_reviews_DO_NOT_PROMPT.json is read (source ids, payload paths,
capture times, support quotes). Labels, outcome sources and explanations are never read.

Writes the long-background arm with the same opaque ids and batches as the frozen first round.
Usage: python -X utf8 experiments/zero_shot_background/build_long_background.py KEY_JSON OUT_DIR
"""
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wikitext_text as wt  # noqa: E402

REPO = HERE.parents[1]
DATA = REPO / "training_data" / "simple_forecasting_v1" / "verification"
CAP_TOKENS = 2048
NEIGHBOURS = 2
BATCH = 50
STOP = set("""the and for that with this from will have has had are was were been being which their there they them
than then into onto over under about after before between would could should shall must also only more most such
other some what when where while whose resolves resolve resolved question market markets yes no any each its
this that these those 2025 2026 2027 will not does did""".split())


def tokens(text):
    return int(len(text) / 3.6) + 1  # same estimate as build_multi_checkpoint_pilot.py


def words(text):
    return {w for w in re.findall(r"[a-z][a-z\-]{3,}", text.lower()) if w not in STOP}


def norm(text):
    return " ".join(re.sub(r"[^a-z0-9%]+", " ", text.lower()).split())


def html_sentences(raw):
    soup = BeautifulSoup(raw, "html.parser")
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "form", "svg", "iframe"]):
        tag.decompose()
    for div in soup.select("#wm-ipp-base, #wm-ipp, #donato, .wb-autocomplete-suggestions"):
        div.decompose()  # Wayback toolbar
    blocks = []
    for el in soup.find_all(["h1", "h2", "h3", "h4", "p", "li", "td", "th", "blockquote", "figcaption"]):
        if el.find(["p", "li", "td"]):
            continue  # leaf blocks only, so text is not repeated
        t = " ".join(el.get_text(" ", strip=True).split())
        if len(t) >= 25:
            blocks.append(t)
    if not blocks:
        blocks = [" ".join(soup.get_text(" ", strip=True).split())]
    return split_sentences(blocks)


def split_sentences(blocks):
    out = []
    for b in blocks:
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"(])", b):
            s = " ".join(s.split())
            if len(s) >= 25:
                out.append(s[:600])
    return out


def pdf_sentences(path):
    text = subprocess.run(["pdftotext", "-q", str(path), "-"], capture_output=True, text=True).stdout
    paras = [" ".join(p.split()) for p in re.split(r"\n\s*\n", text)]
    return split_sentences([p for p in paras if len(p) >= 25])


def wiki_sentences(raw):
    page = next(iter(json.loads(raw)["query"]["pages"].values()))
    rev = page["revisions"][0]
    text = rev["slots"]["main"].get("content") or rev["slots"]["main"].get("*", "")
    out = []
    for section, s in wt.sentences(text):
        s = s.replace("Table row: ", "")
        out.append((f"[{section}] " if section and s.startswith(("Poll", "Date")) else "") + s[:600])
    return out, rev.get("timestamp")


def source_sentences(src):
    path = REPO / src["payload_file"]
    raw = path.read_bytes()
    if raw[:5] == b"%PDF-":
        return pdf_sentences(path), None
    text = raw.decode("utf-8", errors="replace")
    if text.lstrip().startswith("{") and '"query"' in text[:200]:
        return wiki_sentences(text)
    return html_sentences(text), None


def quote_hit(sentence, quotes):
    ns = norm(sentence)
    for q in quotes:
        nq = norm(wt.clean_inline(wt.strip_templates(q)) or q)
        if len(nq) >= 12 and (nq in ns or (len(nq) > 60 and nq[:60] in ns)):
            return True
    return False


def build_background(row, sources):
    e = row["input"]
    summary = e["event_details"]
    as_of = dt.datetime.fromisoformat(e["forecast_as_of_utc"].replace("Z", "+00:00"))
    topic = words(e["question"] + " " + e["resolution_criteria"])
    budget = CAP_TOKENS - tokens(summary) - 20
    docs, audit = [], []
    for src in sources:
        cap = src.get("capture_timestamp")
        if cap and dt.datetime.strptime(cap[:14], "%Y%m%d%H%M%S").replace(tzinfo=dt.timezone.utc) >= as_of:
            audit.append({"source_id": src["source_id"], "skipped": "captured_after_forecast"})
            continue
        try:
            sents, wiki_ts = source_sentences(src)
        except Exception as exc:  # noqa: BLE001
            audit.append({"source_id": src["source_id"], "skipped": f"parse_error {type(exc).__name__}"})
            continue
        if wiki_ts and dt.datetime.fromisoformat(wiki_ts.replace("Z", "+00:00")) >= as_of:
            audit.append({"source_id": src["source_id"], "skipped": "revision_after_forecast"})
            continue
        # drop exact repeats (menus, bylines)
        seen, uniq = set(), []
        for s in sents:
            if s not in seen:
                seen.add(s)
                uniq.append(s)
        quotes = src.get("support_quotes") or []
        docs.append({"src": src, "sents": uniq,
                     "hit": [quote_hit(s, quotes) for s in uniq],
                     "score": [len(words(s) & topic) / (1 + len(words(s))) ** 0.5 for s in uniq]})
    chosen = {i: set() for i in range(len(docs))}
    used = 0

    def take(d, j):
        nonlocal used
        if j in chosen[d] or not (0 <= j < len(docs[d]["sents"])):
            return True
        cost = tokens(docs[d]["sents"][j]) + 1
        if used + cost > budget:
            return False
        chosen[d].add(j)
        used += cost
        return True

    # 1. support-quote sentences and neighbours, round-robin across sources so no source starves the rest
    queues = [[j + k for j, h in enumerate(doc["hit"]) if h for k in [0] + [x for n in range(1, NEIGHBOURS + 1) for x in (-n, n)]]
              for doc in docs]
    while any(queues):
        for d, q in enumerate(queues):
            if q:
                take(d, q.pop(0))
    # 2. best topical sentences across all sources
    ranked = sorted(((doc["score"][j], d, j) for d, doc in enumerate(docs) for j in range(len(doc["sents"]))
                     if doc["score"][j] > 0), reverse=True)
    for _, d, j in ranked:
        take(d, j)
    parts = [summary]
    for d, doc in enumerate(docs):
        if not chosen[d]:
            continue
        src = doc["src"]
        when = (src.get("capture_timestamp") or "")[:8]
        when = f"{when[:4]}-{when[4:6]}-{when[6:]}" if len(when) == 8 else "before the forecast date"
        host = re.sub(r"^https?://(www\.)?", "", src.get("source_url", "")).split("/")[0]
        lines, last = [], None
        for j in sorted(chosen[d]):
            if last is not None and j != last + 1:
                lines.append("...")
            lines.append(doc["sents"][j])
            last = j
        parts.append(f"Source excerpt ({host}, captured {when}):\n" + "\n".join(lines))
    text = "\n\n".join(parts)
    return text, {"summary_tokens": tokens(summary), "background_tokens": tokens(text),
                  "sources": len(sources), "sources_used": sum(1 for d in chosen if chosen[d]), "audit": audit}


def main():
    key = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    reviews = {e["event_key"]: e["background_sources"]
               for e in json.loads((DATA / "event_reviews_DO_NOT_PROMPT.json").read_text(encoding="utf-8"))}
    rows = {}
    for split in ("validation", "test"):
        for line in (DATA / f"{split}.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            rows[r["event_key"]] = r
    items, stats = [], {}
    for qid in sorted(key):
        r = rows[key[qid]["event_key"]]
        e = r["input"]
        bg, info = build_background(r, reviews[r["event_key"]])
        stats[qid] = info
        items.append({"id": qid, "question": e["question"], "resolution_criteria": e["resolution_criteria"],
                      "background": bg, "forecast_as_of_utc": e["forecast_as_of_utc"],
                      "crowd_probability_yes": e["crowd_probability"], "crowd_observed_at_utc": e["crowd_observed_at_utc"],
                      "crowd_source": e["crowd_source"], "crowd_probability_kind": e["crowd_probability_kind"]})
    d = out / "long_background"
    d.mkdir(parents=True, exist_ok=True)
    for b in range(0, len(items), BATCH):
        (d / f"batch_{b // BATCH + 1:02d}.jsonl").write_text(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items[b:b + BATCH]), encoding="utf-8")
    (out / "long_background_stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    import statistics as st
    print({"rows": len(items),
           "summary_tokens_median": st.median(s["summary_tokens"] for s in stats.values()),
           "background_tokens_median": st.median(s["background_tokens"] for s in stats.values()),
           "background_tokens_p10": sorted(s["background_tokens"] for s in stats.values())[len(stats) // 10],
           "background_tokens_max": max(s["background_tokens"] for s in stats.values()),
           "rows_with_no_excerpt": sum(s["sources_used"] == 0 for s in stats.values()),
           "skipped_sources": sum(len(s["audit"]) for s in stats.values())})


if __name__ == "__main__":
    main()
