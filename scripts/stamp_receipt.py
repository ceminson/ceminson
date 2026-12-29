#!/usr/bin/env python3
"""Defter-i Ziyaretciyan — Cryptographic RFC-6962 Visitor Seal Ledger Processor.

Invoked by .github/workflows/seal-ledger.yml when a visitor opens an issue whose title
starts with `seal:vermilion`, `seal:ink`, or `seal:brass`.
Appends a verified SHA-256 Merkle chain receipt into data/receipts.json and writes a
Markdown receipt reply for the visitor's issue.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER_PATH = ROOT / "data" / "receipts.json"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from archival_calendar import triple_date_info  # noqa: E402

VALID_SEALS = {"vermilion", "ink", "brass"}
SEAL_LABELS = {
    "vermilion": "Surh · Vermilion Seal",
    "ink": "Murekkep · Ink Seal",
    "brass": "Pirinc · Brass Seal",
}
DEFAULT_NOTE = "Stamped the archival ledger."
MAX_NOTE_LEN = 56

# Minimal safety filter for public ledger hygiene
BLOCKED_PATTERNS = [
    r"https?://",
    r"www\.",
    r"<script",
    r"javascript:",
    r"data:text/html",
]


def rfc6962_leaf(seq: int, user: str, seal: str, note: str, gregorian_iso: str) -> str:
    payload = f"{seq}|{user}|{seal}|{note}|{gregorian_iso}".encode("utf-8")
    return hashlib.sha256(b"\x00" + payload).hexdigest()


def rfc6962_chain(prev_root: str, leaf_hash: str) -> str:
    return hashlib.sha256(b"\x01" + bytes.fromhex(prev_root) + bytes.fromhex(leaf_hash)).hexdigest()


def sanitize_note(raw: str) -> str:
    cleaned = re.sub(r"[\r\n\t]+", " ", raw or "")
    cleaned = re.sub(r"<[^>]*>", "", cleaned)
    cleaned = re.sub(r"[^\w\sÇĞİÖŞÜçğıöşü.,:;!?'\-–—()/+@#·]", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    for pat in BLOCKED_PATTERNS:
        if re.search(pat, cleaned, flags=re.IGNORECASE):
            cleaned = ""
            break
    if not cleaned or cleaned.lower() in {"your one-line note here", "your note here", "write your note"}:
        return DEFAULT_NOTE
    if len(cleaned) > MAX_NOTE_LEN:
        cleaned = cleaned[: MAX_NOTE_LEN - 1].rstrip() + "…"
    return cleaned


def parse_issue_title(title: str) -> tuple[str, str] | None:
    m = re.match(r"^\s*seal\s*:\s*(vermilion|ink|brass)\s*(?:\|\s*(.*))?$", title or "", flags=re.IGNORECASE)
    if not m:
        return None
    seal = m.group(1).lower()
    note = sanitize_note(m.group(2) or "")
    return seal, note


def verify_chain(entries: list[dict]) -> str:
    root = "0" * 64
    for entry in entries:
        expected_leaf = rfc6962_leaf(
            int(entry["seq"]),
            str(entry["user"]),
            str(entry["seal"]),
            str(entry["note"]),
            str(entry["gregorian"]),
        )
        if expected_leaf != entry["leaf_hash"]:
            raise ValueError(f"Chain integrity mismatch at seq #{entry['seq']} (leaf)")
        root = rfc6962_chain(root, expected_leaf)
        if root != entry["chain_root"]:
            raise ValueError(f"Chain integrity mismatch at seq #{entry['seq']} (root)")
    return root


def main() -> None:
    ap = argparse.ArgumentParser(description="Append a cryptographic visitor seal to data/receipts.json.")
    ap.add_argument("--user", required=True, help="GitHub handle of the visitor")
    ap.add_argument("--title", required=True, help="GitHub issue title")
    ap.add_argument("--issue", type=int, default=0, help="GitHub issue number")
    ap.add_argument("--comment-out", default="", help="Optional path to write the Markdown receipt reply")
    ap.add_argument("--dry-run", action="store_true", help="Validate without mutating data/receipts.json")
    args = ap.parse_args()

    parsed = parse_issue_title(args.title)
    if not parsed:
        raise SystemExit("SKIP: issue title does not match seal:<vermilion|ink|brass> | <note>")

    seal, note = parsed
    user = re.sub(r"[^A-Za-z0-9\-]", "", args.user.strip())
    if not user or user.lower().endswith("[bot]"):
        raise SystemExit("SKIP: invalid or bot actor")

    data = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    entries = data["entries"]
    prev_root = verify_chain(entries)

    tinfo = triple_date_info()
    today_iso = str(tinfo["iso"])

    # Anti-spam: max 1 seal per user per day
    if any(e["user"].lower() == user.lower() and e["gregorian"] == today_iso for e in entries):
        msg = (
            f"### Archival Ledger Notice\n\n"
            f"@{user}, your seal for **{tinfo['gregorian']} ({tinfo['hijri']})** is already engraved in the ledger. "
            f"One seal per visitor per day keeps the hash chain clean. Thank you for visiting!"
        )
        if args.comment_out:
            Path(args.comment_out).write_text(msg + "\n", encoding="utf-8")
        print("RATE_LIMITED: already stamped today")
        return

    next_seq = len(entries)
    leaf = rfc6962_leaf(next_seq, user, seal, note, today_iso)
    new_root = rfc6962_chain(prev_root, leaf)

    entry = {
        "seq": next_seq,
        "user": user,
        "seal": seal,
        "note": note,
        "gregorian": today_iso,
        "hijri": str(tinfo["hijri"]),
        "rumi": str(tinfo["rumi"]),
        "leaf_hash": leaf,
        "chain_root": new_root,
        "issue": args.issue,
    }

    if not args.dry_run:
        entries.append(entry)
        data["merkle_root"] = new_root
        data["count"] = len(entries)
        LEDGER_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    receipt_md = f"""### Defter-i Ziyaretciyan — Cryptographic Receipt `#{next_seq:04d}`

> *"Everything fades — unless you keep the receipts."*

Your wax seal has been permanently engraved onto [`github.com/ceminson`](https://github.com/ceminson) and chained into the RFC-6962 ledger.

| Field | Verified Value |
| :--- | :--- |
| **Receipt No.** | `#{next_seq:04d}` |
| **Signatory** | `@{user}` |
| **Seal** | `{SEAL_LABELS[seal]}` |
| **Inscription** | `{note}` |
| **Archival Date** | `{tinfo['gregorian']}` · `{tinfo['hijri']}` · `{tinfo['rumi']}` |
| **Leaf Digest (`SHA-256`)** | `{leaf}` |
| **New Merkle Root** | `{new_root}` |

Refresh [`github.com/ceminson`](https://github.com/ceminson) in a few seconds to see your engraved seal live on the profile ledger.
"""
    if args.comment_out:
        Path(args.comment_out).write_text(receipt_md, encoding="utf-8")
    print(f"OK: stamped receipt #{next_seq:04d} for @{user} ({seal}) root={new_root[:16]}...")


if __name__ == "__main__":
    main()
