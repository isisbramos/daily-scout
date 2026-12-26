"""Metadados privados de simulação. Sem texto editorial, URLs ou chamadas de rede."""
from collections import Counter
from hashlib import sha256
import json
import logging
from pathlib import Path
import tempfile

import requests


def reference(url):
    return sha256(url.encode()).hexdigest()[:24] if isinstance(url, str) and url else None


def failure(exc):
    if isinstance(exc, requests.HTTPError):
        response = exc.response
        return f"http_{response.status_code}" if response is not None else "http_error"
    if isinstance(exc, requests.Timeout):
        return "timeout"
    if isinstance(exc, requests.ConnectionError):
        return "connection_error"
    return "processing_error"


def feed_status(feed):
    if feed.bozo:
        return "partial_parse" if feed.entries else "parse_error"
    if not feed.get("version"):
        return "unknown_format"
    return "ok" if feed.entries else "empty"


def availability(item, entry):
    """Observar o resumo e trecho limpos na entrada da curadoria."""
    donor = getattr(item, "_t2_summary_from", None)
    row = dict(ref=reference(item.url), source=item.source_id,
               summary_chars=len(entry.get("summary", "")),
               excerpt_chars=len(entry.get("excerpt", "")))
    if row["summary_chars"]:
        row["summary_from"] = donor[0] if donor else item.source_id
        row["summary_ref"] = reference(donor[1]) if donor else row["ref"]
        row["inherited"] = donor is not None
    return row


def selection(rows, content):
    """URL exata e única. Manter lacunas explícitas, sem adivinhar pelo título."""
    counts = Counter(row["ref"] for row in rows)
    slots = {}
    missing = []
    for section in ("main_find", "quick_finds", "launches", "radar"):
        values = content.get(section) or []
        if section == "main_find" and values:
            values = [values]
        if not isinstance(values, list):
            missing.append(section)
            continue
        for index, item in enumerate(values):
            key = reference(item.get("url")) if isinstance(item, dict) else None
            slot = f"{section}:{index}"
            if key and counts[key] == 1:
                slots.setdefault(key, []).append(slot)
            else:
                missing.append(slot)
    return {"slots": slots, "unmatched": missing}


class Trace:
    def __init__(self, edition):
        self.data = {"version": 1, "edition": edition, "mode": "dry_run",
                     "reddit": [], "items": [], "stages": {}}

    def inputs(self, items, entries):
        self.data["items"] = [availability(i, e) for i, e in zip(items, entries, strict=True)]

    def stage(self, name, content):
        self.data["stages"][name] = selection(self.data["items"], content)

    def encode(self):
        return json.dumps(self.data, separators=(",", ":"), ensure_ascii=False).encode()

    def save(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        # Uma execução não sobrescreve a anterior, mesmo após abstenção.
        with tempfile.NamedTemporaryFile(dir=folder, prefix="t2_trace_", suffix=".json",
                                         delete=False) as out:
            out.write(self.encode())
        logging.getLogger("daily-scout").info("[T2] Registro local: %s", Path(out.name).name)
