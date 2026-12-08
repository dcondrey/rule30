"""Refresh the prize-portal register and the counts in EXTERNAL-THEOREMS.md entries 36-38 from the live portal listing.

Writes nothing when the listing's entries and checker environment equal the register's. Otherwise rewrites the
register, the counted lines of the document, the three records the document anchors and the document hash every
record and source section citing it carries (the mirror's exported data layout; --doc-only for the private tree). Rebuild the atlas afterwards (make atlas). Exit 0 either way; prints
"changed" or "unchanged" as the last line.
"""
import argparse, hashlib, json, re, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://www.wolframcloud.com/obj/rule-30-prize/Agents/submissions.json"
REGISTER = Path("docs/rule30/REFERENCE/prize-portal-20261207.json")
DOC = Path("docs/rule30/REFERENCE/EXTERNAL-THEOREMS.md")
DB = Path("data/research-metadata/rule30_research_db.jsonl")
ATLAS = Path("data/research-metadata/rule30_research_atlas.json")
FIELDS = ("id", "title", "problem", "claim", "authors", "agent", "status", "tags", "submitted")
SECTIONS = {1: ("Prize portal 2026, Problem 1 partial results", "r30-ext-prize-portal-2026-p1-partials"),
            2: ("Prize portal 2026, Problem 2 partial results", "r30-ext-prize-portal-2026-p2-partials"),
            3: ("Prize portal 2026, Problem 3 partial results", "r30-ext-prize-portal-2026-p3-partials")}
MAX_BYTES = 64 << 20


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        body = r.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        sys.exit("portal listing exceeds 64 MiB")
    return json.loads(body)


def entry(e):
    out = {k: e[k] for k in FIELDS}
    out["problem"] = int(out["problem"])
    assert out["problem"] in SECTIONS and re.fullmatch(r"R30-\d{8}-[0-9a-f]{6}", out["id"]), out["id"]
    return out


def dump_register(reg):
    head = {k: v for k, v in reg.items() if k != "entries"}
    text = json.dumps(head, ensure_ascii=False, separators=(",", ":"))[:-1] + ',"entries":[\n'
    text += ",\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in reg["entries"])
    return text + "\n]}\n"


def counted(entries, p):
    es = [e for e in entries if e["problem"] == p]
    days = sorted(e["submitted"][:10] for e in es)
    unver = [e["id"] for e in es if e["status"] != "Lean Verified"]
    if unver:
        status = (f"{len(es) - len(unver)} marked Lean Verified by the portal checker, {len(unver)} Lean Unverified: "
                  + ", ".join(unver))
    else:
        status = "all marked Lean Verified by the portal checker"
    tag = lambda t: sum(t in e["tags"] for e in es)
    return f"{len(es)} entries submitted {days[0]} to {days[-1]}{'; ' if unver else ', '}{status}", tag("Kit Contribution"), tag("Human Verified")


def rewrite_doc(text, entries, stamp):
    day = stamp[:10]
    text, n = re.subn(r"The \d+ entries listed on [0-9TZ:-]+ are", f"The {len(entries)} entries listed on {stamp} are", text)
    assert n == 1, "preamble count"
    for p, (title, _) in SECTIONS.items():
        head, kit, human = counted(entries, p)
        text, n = re.subn(rf"^\*\*{re.escape(title)} \(.*?\)\.\*\*", f"**{title} ({head}).**", text, flags=re.M)
        assert n == 1, title
        rx = (r"^(\*\*" + re.escape(title) + r" [^\n]*?)\d+ carry the (portal's )?Kit Contribution tag and \d+ (its |the )?Human Verified tag")
        text, n = re.subn(rx, lambda m: f"{m.group(1)}{kit} carry the {m.group(2) or ''}Kit Contribution tag and {human} {m.group(3) or ''}Human Verified tag",
                          text, flags=re.M)
        assert n == 1, title
    block = re.compile(r"(## 3[678]\. Prize portal.*?)(?=\n## )", re.S)
    def dates(m):
        s = re.sub(r"retrieved \d{4}-\d{2}-\d{2}", f"retrieved {day}", m.group(1))
        return re.sub(r"Portal listing read \d{4}-\d{2}-\d{2}", f"Portal listing read {day}", s)
    text, n = block.subn(dates, text)
    assert n == 3, n
    return text


def parse_section(lines, title):
    i = [k for k, l in enumerate(lines) if l.startswith(f"**{title}")]
    assert len(i) == 1, title
    block = []
    for l in lines[i[0]:]:
        if l.startswith("## ") or l.startswith("# "):
            break
        block.append(l)
    text = "\n".join(block)
    m = re.match(r"\*\*(.+?)\.\*\* (.*)", block[0])
    cit = re.search(r"^Citation: (.+)$", text, re.M).group(1)
    note = re.search(r"^Verification: `\w+`\. (.+)$", text, re.M).group(1)
    return i[0] + 1, m.group(1), m.group(2), cit, note


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", help="read the listing from this file instead of the portal")
    ap.add_argument("--doc-only", action="store_true",
                    help="write the register and the document only; the private tree updates its records by applier")
    a = ap.parse_args()
    raw = json.loads(Path(a.input).read_text()) if a.input else fetch(URL)
    old = json.loads(REGISTER.read_text())
    entries = [entry(e) for e in raw["entries"]]
    if len({e["id"] for e in entries}) != len(entries):
        sys.exit("duplicate portal ids")
    if entries == old["entries"] and raw["environment"] == old["checker_environment"] and raw["problems"] == old["problems"]:
        print("unchanged"); return
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    reg = dict(old, retrieved=stamp, problems=raw["problems"], checker_environment=raw["environment"], entries=entries)
    doc_old = DOC.read_text()
    doc = rewrite_doc(doc_old, entries, stamp)
    assert doc.count("\n") == doc_old.count("\n"), "line count moved; anchors would shift"
    REGISTER.write_text(dump_register(reg))
    DOC.write_text(doc)
    if a.doc_only:
        print("changed"); return
    old_sha = hashlib.sha256(doc_old.encode()).hexdigest()
    doc_sha = hashlib.sha256(doc.encode()).hexdigest()
    reg_sha = hashlib.sha256(REGISTER.read_bytes()).hexdigest()
    lines = doc.splitlines()
    fresh = {rid: parse_section(lines, title) for title, rid in SECTIONS.values()}
    out = []
    for line in DB.read_text().splitlines():
        r = json.loads(line)
        if r.get("source_file") == str(DOC):
            if r["provenance"].get("sha256") == old_sha:
                r["provenance"]["sha256"] = doc_sha
            ctx = r.get("source_context") or {}
            if ctx.get("document_sha256") == old_sha:
                ctx["document_sha256"] = doc_sha
        if r["id"] in fresh:
            ln, title, stmt, cit, note = fresh[r["id"]]
            assert r["source_line"] == ln, r["id"]
            old_note = r["evidence"]["checker_coverage"]
            r.update(title=title, statement=stmt, citation=cit, scope=r["scope"].replace(old_note, note))
            r["evidence"]["checker_coverage"] = note
            for art in r["proof_and_checker_artifacts"]:
                if art["path"] == str(REGISTER):
                    art["sha256"] = reg_sha
        out.append(json.dumps(r) + "\n")
    DB.write_text("".join(out))
    atlas = json.loads(ATLAS.read_text())
    for s in atlas["source_sections"]:
        if s["path"] == str(DOC) and s["document_sha256"] == old_sha:
            s["document_sha256"] = doc_sha
    ATLAS.write_text(json.dumps(atlas, separators=(",", ":")))
    added = len({e["id"] for e in entries} - {e["id"] for e in old["entries"]})
    print(f"{len(entries)} entries ({added} new)")
    print("changed")


if __name__ == "__main__":
    main()
