"""
Progress Tracking Utilities
===========================

Functions for tracking and displaying progress of the autonomous coding agent.
Uses feature_list.json (JSON format chosen to prevent unintended model edits).
"""

import json
from datetime import datetime
from pathlib import Path


def count_passing_tests(project_dir: Path) -> tuple[int, int]:
    """
    Count passing and total tests in feature_list.json.

    Returns:
        (passing_count, total_count)
    """
    tests_file = project_dir / "feature_list.json"

    if not tests_file.exists():
        return 0, 0

    try:
        tests = json.loads(tests_file.read_text())
        total = len(tests)
        passing = sum(1 for t in tests if t.get("passes", False))
        return passing, total
    except (json.JSONDecodeError, IOError):
        return 0, 0


def get_category_breakdown(project_dir: Path) -> dict[str, tuple[int, int]]:
    """
    Get passing/total counts by category.

    Returns:
        Dict of {category: (passing, total)}
    """
    tests_file = project_dir / "feature_list.json"

    if not tests_file.exists():
        return {}

    try:
        tests = json.loads(tests_file.read_text())
        categories: dict[str, tuple[int, int]] = {}
        for t in tests:
            cat = t.get("category", "uncategorized")
            passing, total = categories.get(cat, (0, 0))
            total += 1
            if t.get("passes", False):
                passing += 1
            categories[cat] = (passing, total)
        return categories
    except (json.JSONDecodeError, IOError):
        return {}


def print_session_header(session_num: int, is_initializer: bool) -> None:
    """Print a formatted header for the session."""
    session_type = "INITIALIZER" if is_initializer else "CODING AGENT"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print("\n" + "=" * 70)
    print(f"  SESSION {session_num}: {session_type}")
    print(f"  Started: {timestamp}")
    print("=" * 70)
    print()


def print_progress_summary(project_dir: Path) -> None:
    """Print a summary of current progress."""
    passing, total = count_passing_tests(project_dir)

    if total > 0:
        pct = (passing / total) * 100
        bar_width = 40
        filled = int(bar_width * passing / total)
        bar = "█" * filled + "░" * (bar_width - filled)

        print(f"\n  Progress: [{bar}] {passing}/{total} ({pct:.1f}%)")

        # Category breakdown
        categories = get_category_breakdown(project_dir)
        if categories:
            print("  By category:")
            for cat, (cat_passing, cat_total) in sorted(categories.items()):
                print(f"    {cat}: {cat_passing}/{cat_total}")
    else:
        print("\n  Progress: feature_list.json not yet created")

    # Check for progress file
    progress_file = project_dir / "claude-progress.txt"
    if progress_file.exists():
        lines = progress_file.read_text().strip().split("\n")
        if lines:
            # Show last 3 lines of progress
            recent = lines[-3:]
            print("\n  Recent progress:")
            for line in recent:
                print(f"    {line}")
