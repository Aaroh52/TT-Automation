#!/usr/bin/env python3
"""
TikTok Engagement Assistant (manual workflow only)

This script does NOT automate TikTok interactions.
It helps you organize a safe, human-in-the-loop workflow:
- Comment + like on up to 30 videos
- Like 20 additional videos
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass
class VideoTask:
    url: str
    comment: str = ""


def read_video_urls(path: Path) -> list[str]:
    """Read a plain-text list of URLs (one per line)."""
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    urls: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        url = raw.strip()
        if url and not url.startswith("#"):
            urls.append(url)
    return urls


def load_comment_bank(path: Path | None) -> list[str]:
    default_comments = [
        "Great post 🔥",
        "Love this take 👏",
        "This was super helpful, thank you!",
        "So good 🙌",
        "Clean edit, nice work!",
    ]
    if path is None:
        return default_comments

    comments = [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    return comments or default_comments


def cycle_comments(comments: list[str], count: int) -> Iterable[str]:
    for i in range(count):
        yield comments[i % len(comments)]


def build_tasks(urls: list[str], comments: list[str]) -> tuple[list[VideoTask], list[str]]:
    comment_like_urls = urls[:30]
    like_only_urls = urls[30:50]

    comment_like_tasks = [
        VideoTask(url=url, comment=comment)
        for url, comment in zip(comment_like_urls, cycle_comments(comments, len(comment_like_urls)))
    ]

    return comment_like_tasks, like_only_urls


def write_plan(path: Path, comment_like_tasks: list[VideoTask], like_only_urls: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["phase", "video_url", "action", "suggested_comment", "done"])

        for task in comment_like_tasks:
            writer.writerow(["comment_and_like", task.url, "comment+like", task.comment, "no"])

        for url in like_only_urls:
            writer.writerow(["like_only", url, "like", "", "no"])


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Create a manual TikTok engagement checklist (no auto-posting/auto-liking)."
        )
    )
    parser.add_argument(
        "--videos",
        type=Path,
        required=True,
        help="Path to .txt file with TikTok video URLs (one per line)",
    )
    parser.add_argument(
        "--comments",
        type=Path,
        default=None,
        help="Optional .txt file with comment ideas (one per line)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("engagement_plan.csv"),
        help="Output CSV checklist path",
    )

    args = parser.parse_args()

    urls = read_video_urls(args.videos)
    if len(urls) < 50:
        raise ValueError(
            f"Need at least 50 URLs to meet your goal (30 comment+like + 20 like-only). Got {len(urls)}."
        )

    comments = load_comment_bank(args.comments)
    comment_like_tasks, like_only_urls = build_tasks(urls, comments)
    write_plan(args.out, comment_like_tasks, like_only_urls)

    print("Created manual engagement checklist:")
    print(f"- Comment + like tasks: {len(comment_like_tasks)}")
    print(f"- Like-only tasks: {len(like_only_urls)}")
    print(f"- Saved to: {args.out}")


if __name__ == "__main__":
    main()
