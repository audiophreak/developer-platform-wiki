#!/usr/bin/env python3
"""Find British spellings in a project's own text. Read-only, standard library only, no dictionary, no network.

    python3 american_english.py [DIRECTORY]          # exit 0: none; 1: findings; 2: the check could not run
    python3 american_english.py --known [DIRECTORY]  # print the current `known` entries, to record after a review

It knows a short list of unmistakable words, so it is fast and rarely wrong; it cannot see a word nobody listed, nor
grammar or punctuation. A finding is corrected in the text. What must stay British goes in `.american-english.json`
beside the text, each entry with its reason:

    {
      "skip":  [{"path": "locks/*", "reason": "third-party lock files"}],
      "allow": [{"path": "src/*", "text": "\\\\.cancelled\\\\b", "reason": "a case of the platform's own API"}],
      "known": [{"path": "schemas/*", "count": 2, "marks": "0f3a91 c27be4", "reason": "corrected with the next one"}]
    }

`skip` is for text that is not ours or is a record; `allow` names an exact form that a contract, an API or a quotation
fixes; `known` is a debt that can only shrink: it has one mark for each old spelling (its file, word and line), so a new
spelling is reported even when an old one was removed, and so is an old one whose line was edited. Paths are shell
patterns, where `*` also crosses `/`. In a CHANGELOG.md only the unreleased part is checked: the rest is a record.

This file is self-contained: a repository that adopts the check copies it unchanged.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Iterator
from fnmatch import fnmatchcase
from pathlib import Path
from typing import NamedTuple

EXCEPTIONS = ".american-english.json"
SKIPPED_NAMES = {EXCEPTIONS, "american_english.py", "package-lock.json", "uv.lock", "Package.resolved"}
SKIPPED_FOLDERS = {
    ".git",
    ".venv",
    "node_modules",
    ".next",
    ".build",
    ".derived-data",
    ".cache",
    "__pycache__",
    "site",
    "dist",
}
MAX_BYTES = 2_000_000

IZE = (
    "recogn|organ|normal|minim|maxim|optim|serial|synchron|initial|author|plural|categor|summar|capital|util|final|"
    "custom|priorit|visual|local|general|special|standard|emphas|sanit|stabil|random|parametr|memor|central|virtual|"
    "harmon|apolog|critic|penal|familiar|character|material|quant|anonym|canonical|container|external|internal|"
    "digit|legal|modern|neutral|public|rational|scrutin|symbol|token|vector|real|formal|equal|personal|global"
)
# British form -> what to write. Matched inside identifiers too; "-ise" only after a listed stem (never "precise").
BRITISH: tuple[tuple[re.Pattern[str], str], ...] = tuple(
    (re.compile(pattern, re.IGNORECASE), write)
    for pattern, write in (
        (r"colour", "color"),
        (r"behaviour", "behavior"),
        (r"neighbour", "neighbor"),
        (r"favour", "favor"),
        (r"honour", "honor"),
        (r"vapour", "vapor"),
        (r"\b(?:labour|harbour|humour|rumour|flavour|odour|endeavour)", "-or"),
        (r"label(?:led(?!by)|ling)", "labeled, labeling"),
        (r"cancell(?:ed|ing)", "canceled, canceling"),
        (
            r"(?:travell|modell|signall|totall|channell|levell|tunnell|fuell|diall|initiall|marshall|equall)(?:ed|ing)",
            "one l",
        ),
        (r"(?<![a-z])(?:re)?centr(?:es?|ed|ing)(?![a-z])", "center"),
        (r"(?:\b|milli|centi|kilo|hecto)(?:metres?|litres?)\b", "meter, liter"),
        (r"\b(?:fibre|theatre|calibre|manoeuvre|sombre|meagre)", "-er"),
        (r"\bgrey(?!hound)", "gray"),
        (rf"(?:{IZE})is(?:e[ds]?|ing|ations?|ers?|able)(?![a-z])", "-ize"),
        (r"\b(?:analys|paralys|catalys)(?:e[dr]?|ers?|ing)\b", "-yze"),
        (r"\b(?:catalogue|analogue)", "-og"),
        (r"\b(?:defence|offence|licence|pretence)", "-ense"),
        (r"\bpractis(?:e[ds]?|ing)\b", "practice"),
        (
            r"\b(?:focuss(?:ed|es|ing)|benefitt(?:ed|ing)|instalment|storeys?\b|mould|plough|draught|cosy\b|tyres?\b|kerbs?\b)",
            "the American word",
        ),
        (r"\b(?:after|to|up|down)wards\b", "no final s"),
        (
            r"\b(?:judgement|acknowledgement|programme(?![dr])|artefact|ageing|whilst|amongst|learnt|spelt|misspelt|"
            r"dependants|cheque|tonne|aluminium|fulfil(?!l)|enrol(?!l)|skilful|wilful|sceptic)",
            "the American word",
        ),
    )
)


class Finding(NamedTuple):
    path: str
    line: int
    word: str
    write: str
    mark: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.word!r} (write {self.write})"


def british(text: str, allowed: tuple[str, ...] = ()) -> list[tuple[int, str, str]]:
    """(line, word, what to write) for every British spelling that no `allowed` form covers."""
    spans = [match.span() for form in allowed for match in re.finditer(form, text)]
    found = [
        (match.start(), match.group(), write)
        for pattern, write in BRITISH
        for match in pattern.finditer(text)
        if not any(start <= match.start() and match.end() <= end for start, end in spans)
    ]
    return [(text.count("\n", 0, at) + 1, word, write) for at, word, write in sorted(found)]


def mark(name: str, word: str, line: str) -> str:
    """Identifies one spelling by where it stands, without its line number: text above it may change."""
    return hashlib.sha256(f"{name}\0{word}\0{line.strip()}".encode()).hexdigest()[:6]


def unreleased(changelog: str) -> str:
    """The part of a changelog above its first released version."""
    for heading in re.finditer(r"^## .*$", changelog, re.MULTILINE):
        if "unreleased" not in heading.group().lower():
            return changelog[: heading.start()]
    return changelog


def files(root: Path) -> Iterator[str]:
    """The project's own files: what Git tracks or would add, or every file where there is no repository."""
    if (root / ".git").exists():
        command = ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
        listed = subprocess.run(command, check=True, capture_output=True, text=True).stdout
        yield from sorted({name for name in listed.split("\0") if name})
        return
    for folder, names, found in os.walk(root):
        names[:] = sorted(set(names) - SKIPPED_FOLDERS)
        yield from (Path(folder, name).relative_to(root).as_posix() for name in sorted(found))


def load_exceptions(root: Path) -> dict[str, list[dict]]:
    path = root / EXCEPTIONS
    entries = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not isinstance(entries, dict) or set(entries) - {"skip", "allow", "known"}:
        raise ValueError(f"{EXCEPTIONS}: expected only 'skip', 'allow' and 'known'")
    required = {
        "skip": {"path", "reason"},
        "allow": {"path", "text", "reason"},
        "known": {"path", "count", "marks", "reason"},
    }
    for kind, fields in required.items():
        for entry in entries.setdefault(kind, []):
            if set(entry) != fields or not str(entry["reason"]).strip():
                raise ValueError(f"{EXCEPTIONS}: every {kind!r} entry needs exactly {', '.join(sorted(fields))}")
            if kind == "known" and entry["count"] != len(str(entry["marks"]).split()):
                raise ValueError(f"{EXCEPTIONS}: {entry['path']}: 'count' is not the number of 'marks'")
    return entries


def scan(root: Path, exceptions: dict[str, list[dict]]) -> tuple[list[Finding], list[list[Finding]], set[int]]:
    """(spellings no debt covers, the spellings under each `known` path, the `allow` entries that matched)"""
    known: list[list[Finding]] = [[] for _ in exceptions["known"]]
    used: set[int] = set()
    findings: list[Finding] = []
    for name in files(root):
        path = root / name
        if path.name in SKIPPED_NAMES or path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
            continue
        if any(fnmatchcase(name, entry["path"]) for entry in exceptions["skip"]):
            continue
        data = path.read_bytes()
        if b"\0" in data:
            continue
        text = data.decode("utf-8", errors="replace")
        text = unreleased(text) if path.name == "CHANGELOG.md" else text
        allowed = [
            (i, entry["text"]) for i, entry in enumerate(exceptions["allow"]) if fnmatchcase(name, entry["path"])
        ]
        used |= {i for i, form in allowed if re.search(form, text)}
        lines = text.split("\n")
        words = [
            Finding(name, line, word, write, mark(name, word, lines[line - 1]))
            for line, word, write in british(text, tuple(form for _, form in allowed))
        ]
        debt = next((i for i, entry in enumerate(exceptions["known"]) if fnmatchcase(name, entry["path"])), None)
        (findings if debt is None else known[debt]).extend(words)
    return findings, known, used


def check(root: Path) -> tuple[list[Finding], list[str]]:
    """(findings, stale exceptions). A stale exception is reported so that the list only shrinks."""
    exceptions = load_exceptions(root)
    findings, known, used = scan(root, exceptions)
    stale = [
        f"{entry['path']}: 'allow' entry {entry['text']!r} matches nothing"
        for i, entry in enumerate(exceptions["allow"])
        if i not in used
    ]
    for entry, words in zip(exceptions["known"], known, strict=True):
        recorded = Counter(str(entry["marks"]).split())
        for word in words:
            if recorded[word.mark]:
                recorded[word.mark] -= 1
            else:
                findings.append(word)
        gone = sum(recorded.values())
        if gone:
            stale.append(f"{entry['path']}: {gone} of {entry['count']} recorded spellings are gone; see --known")
    return findings, stale


def current_debt(root: Path) -> str:
    """The `known` entries as they would be recorded now. Printed, never written: a person reviews what is new first."""
    exceptions = load_exceptions(root)
    entries = [
        entry | {"count": len(words), "marks": " ".join(sorted(word.mark for word in words))}
        for entry, words in zip(exceptions["known"], scan(root, exceptions)[1], strict=True)
        if words
    ]
    return json.dumps(entries, indent=2, ensure_ascii=False)


def main(argv: list[str]) -> int:
    record = argv[:1] == ["--known"]
    argv = argv[1:] if record else argv
    if len(argv) > 1 or any(argument.startswith("-") for argument in argv):
        print(__doc__)
        return 0 if argv in (["-h"], ["--help"]) else 2
    root = Path(argv[0] if argv else ".")
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2
    try:
        if record:
            print(current_debt(root))
            return 0
        findings, stale = check(root)
    except (OSError, ValueError, re.error, subprocess.CalledProcessError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    for line in [*map(str, findings), *(f"stale exception: {text}" for text in stale)]:
        print(line)
    print(f"{len(findings)} British spelling(s), {len(stale)} stale exception(s)")
    return 1 if findings or stale else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
