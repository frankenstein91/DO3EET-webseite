#!/usr/bin/env python3
"""Manage GitHub issues for missing English translations of *.de.md files.

Designed to run from .github/workflows/translation-reminder.yml on GitHub Actions
using the `gh` CLI (authenticated via GITHUB_TOKEN).
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import tomllib


CONTENT_DIR = Path("content")
IGNORED_PREFIXES = ("content/tags/",)
IGNORED_PATHS = {
    "content/post/first.de.md",
}
TRANSLATION_LABEL = "translation"
DE_PATH_RE = re.compile(r"`([^`]+\.de\.md)`")


def is_ignored_path(de_path: str) -> bool:
    return de_path in IGNORED_PATHS or any(
        de_path.startswith(prefix) for prefix in IGNORED_PREFIXES
    )


def extract_title(de_file: Path) -> str:
    """Extract the article title from TOML (+++) or YAML (---) frontmatter."""
    try:
        text = de_file.read_text(encoding="utf-8")
    except OSError:
        return de_file.name

    # TOML frontmatter: +++ ... +++
    if text.startswith("+++"):
        end = text.find("\n+++", 3)
        if end != -1:
            fm = text[3:end]
            try:
                data = tomllib.loads(fm)
                title = data.get("title")
                if isinstance(title, str) and title.strip():
                    return title.strip()
            except tomllib.TOMLDecodeError:
                pass

    # YAML frontmatter: --- ... ---
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            fm = text[3:end]
            match = re.search(r"^title\s*:\s*(.+)$", fm, flags=re.MULTILINE)
            if match:
                raw = match.group(1).strip()
                if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in ("'", '"'):
                    raw = raw[1:-1]
                if raw.strip():
                    return raw.strip()

    # Fallback regex for any title = '...' / title = "..."
    match = re.search(r"""^title\s*=\s*(['"])(.*?)\1\s*$""", text, flags=re.MULTILINE)
    if match and match.group(2).strip():
        return match.group(2).strip()

    return de_file.name


def format_issue_title(de_file: Path) -> str:
    title = extract_title(de_file)
    if title == de_file.name:
        return f"Übersetzung fehlt: {title}"
    return f'Übersetzung fehlt: "{title}"'


def format_issue_body(de_path: str, en_path: str) -> str:
    return (
        "Eine englische Übersetzung wird für die folgende Datei benötigt:\n\n"
        f"**Quelldatei:** `./{de_path}`\n\n"
        f"Sobald die Übersetzungsdatei unter `./{en_path}` existiert, "
        "wird dieses Issue automatisch geschlossen."
    )


def normalize_repo_path(raw_path: str) -> str:
    cleaned = Path(raw_path.strip()).as_posix()
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned.lstrip("/")


def to_en_path(de_path: str) -> str:
    if not de_path.endswith(".de.md"):
        raise ValueError(f"Expected .de.md path, got: {de_path}")
    return de_path[: -len(".de.md")] + ".en.md"


def run_gh(args: list[str], dry_run: bool = False) -> str:
    if dry_run:
        print(f"[DRY-RUN] gh {' '.join(args)}")
        return ""

    max_attempts = 4
    for attempt in range(1, max_attempts + 1):
        result = subprocess.run(
            ["gh", *args],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            return result.stdout

        err = (result.stderr or "").strip()
        is_rate_limit = any(
            token in err.lower()
            for token in ("rate limit", "secondary rate", "429", "403")
        )
        if attempt < max_attempts and is_rate_limit:
            wait = 65 * attempt
            print(
                f"Rate limit hit on `gh {' '.join(args[:3])}` "
                f"(attempt {attempt}/{max_attempts}), sleeping {wait}s...",
                file=sys.stderr,
                flush=True,
            )
            time.sleep(wait)
            continue

        print(f"Command failed: gh {' '.join(args)}\n{err}", file=sys.stderr)
        result.check_returncode()

    return ""


def fetch_open_translation_issues(repo: str, issues_json: list[str] | None) -> list[dict]:
    if issues_json:
        issues: list[dict] = []
        for path in issues_json:
            with open(path, encoding="utf-8") as fh:
                issues.extend(json.load(fh))
    else:
        output = run_gh(
            [
                "api",
                "--paginate",
                "--slurp",
                f"/repos/{repo}/issues?state=open&labels={TRANSLATION_LABEL}&per_page=100",
            ]
        )
        pages = json.loads(output) if output.strip() else []
        issues = [item for page in pages for item in page]

    # GitHub's /issues endpoint also returns PRs; keep only real issues.
    return [i for i in issues if "pull_request" not in i]


def find_german_files() -> list[str]:
    if not CONTENT_DIR.exists():
        return []
    return sorted(
        p.as_posix()
        for p in CONTENT_DIR.rglob("*.de.md")
        if not is_ignored_path(p.as_posix())
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print actions without mutating GitHub issues.",
    )
    parser.add_argument(
        "--issues-json",
        nargs="+",
        help="Read open issues from local JSON file(s) instead of calling gh api.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=1.0,
        help="Seconds to sleep between mutating GitHub API calls (default: 1.0).",
    )
    args = parser.parse_args()

    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if not args.issues_json and not repo:
        print("Error: GITHUB_REPOSITORY environment variable is not set.", file=sys.stderr)
        return 1

    open_issues = fetch_open_translation_issues(repo, args.issues_json)
    print(f"Loaded {len(open_issues)} open '{TRANSLATION_LABEL}' issues.")

    # Step 1: Close issues whose English translation exists or whose German source was removed.
    remaining_by_path: dict[str, list[dict]] = {}
    closed_translated = 0
    closed_obsolete = 0

    for issue in sorted(open_issues, key=lambda x: x["number"]):
        number = issue["number"]
        body = issue.get("body") or ""
        match = DE_PATH_RE.search(body)
        if not match:
            print(f"Skipping issue #{number}: no .de.md path found in body.")
            continue

        de_path = normalize_repo_path(match.group(1))
        en_path = to_en_path(de_path)

        if Path(en_path).is_file():
            print(f"Closing #{number}: translation found ({en_path}).")
            run_gh(
                [
                    "issue",
                    "close",
                    str(number),
                    "--reason",
                    "completed",
                    "--comment",
                    f"✅ Übersetzung für `./{de_path}` wurde gefunden (`./{en_path}`). "
                    "Dieses Issue wird automatisch geschlossen.",
                ],
                dry_run=args.dry_run,
            )
            closed_translated += 1
            if not args.dry_run and args.delay > 0:
                time.sleep(args.delay)
        elif is_ignored_path(de_path):
            print(f"Closing #{number}: path is excluded from translation tracking ({de_path}).")
            run_gh(
                [
                    "issue",
                    "close",
                    str(number),
                    "--reason",
                    "not planned",
                    "--comment",
                    f"ℹ️ `./{de_path}` ist vom Übersetzungs-Tracking ausgeschlossen. "
                    "Dieses Issue wird automatisch geschlossen.",
                ],
                dry_run=args.dry_run,
            )
            closed_obsolete += 1
            if not args.dry_run and args.delay > 0:
                time.sleep(args.delay)
        elif not Path(de_path).is_file():
            print(f"Closing #{number}: German source file no longer exists ({de_path}).")
            run_gh(
                [
                    "issue",
                    "close",
                    str(number),
                    "--reason",
                    "not planned",
                    "--comment",
                    f"ℹ️ Quelldatei `./{de_path}` existiert nicht mehr. "
                    "Dieses Issue wird automatisch geschlossen.",
                ],
                dry_run=args.dry_run,
            )
            closed_obsolete += 1
            if not args.dry_run and args.delay > 0:
                time.sleep(args.delay)
        else:
            remaining_by_path.setdefault(de_path, []).append(issue)

    # Step 2: Close duplicate open issues for the same .de.md file (keep the oldest).
    closed_duplicates = 0
    kept_by_path: dict[str, dict] = {}

    for de_path, issues in sorted(remaining_by_path.items()):
        kept = issues[0]
        kept_by_path[de_path] = kept
        for dup in issues[1:]:
            dup_num = dup["number"]
            kept_num = kept["number"]
            print(f"Closing duplicate #{dup_num} for {de_path} (keeping #{kept_num}).")
            run_gh(
                [
                    "issue",
                    "close",
                    str(dup_num),
                    "--reason",
                    "not planned",
                    "--comment",
                    f"ℹ️ Duplikat von #{kept_num} für `./{de_path}`. "
                    "Dieses Issue wird automatisch geschlossen.",
                ],
                dry_run=args.dry_run,
            )
            closed_duplicates += 1
            if not args.dry_run and args.delay > 0:
                time.sleep(args.delay)

    # Step 3: Repair broken titles caused by the previous `cut -d '"'` bug (e.g. "title = '...'").
    repaired_titles = 0
    for de_path, issue in sorted(kept_by_path.items()):
        current_title = issue.get("title") or ""
        if current_title.startswith('Übersetzung fehlt: "title = '):
            fixed_title = format_issue_title(Path(de_path))
            if fixed_title != current_title:
                print(f"Fixing title of #{issue['number']}: {current_title} -> {fixed_title}")
                run_gh(
                    [
                        "issue",
                        "edit",
                        str(issue["number"]),
                        "--title",
                        fixed_title,
                    ],
                    dry_run=args.dry_run,
                )
                repaired_titles += 1
                if not args.dry_run and args.delay > 0:
                    time.sleep(args.delay)

    # Step 4: Create issues for any .de.md file missing an .en.md translation and open issue.
    created = 0
    for de_path in find_german_files():
        en_path = to_en_path(de_path)
        if is_ignored_path(de_path):
            print(f"Closing #{number}: path is excluded from translation tracking ({de_path}).")
            run_gh(
                [
                    "issue",
                    "close",
                    str(number),
                    "--reason",
                    "not planned",
                    "--comment",
                    f"ℹ️ `{de_path}` ist eine sprachspezifische Taxonomie-/Tag-Seite "
                    "(keine 1:1-Übersetzung erforderlich). Dieses Issue wird automatisch geschlossen.",
                ],
                dry_run=args.dry_run,
            )
            closed_obsolete += 1
            if not args.dry_run and args.delay > 0:
                time.sleep(args.delay)
        elif Path(en_path).is_file():
            continue
        if de_path in kept_by_path:
            continue

        issue_title = format_issue_title(Path(de_path))
        issue_body = format_issue_body(de_path, en_path)
        print(f"Creating issue for {de_path}: {issue_title}")
        run_gh(
            [
                "issue",
                "create",
                "--title",
                issue_title,
                "--body",
                issue_body,
                "--label",
                TRANSLATION_LABEL,
            ],
            dry_run=args.dry_run,
        )
        created += 1
        if not args.dry_run and args.delay > 0:
            time.sleep(args.delay)

    print(
        f"Summary: closed_translated={closed_translated}, "
        f"closed_obsolete={closed_obsolete}, "
        f"closed_duplicates={closed_duplicates}, "
        f"repaired_titles={repaired_titles}, "
        f"created={created}, "
        f"open_remaining={len(kept_by_path) + created}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
