#!/usr/bin/env python3
"""
Autonomous Coding Agent Harness
================================

A long-running autonomous coding harness implementing the two-agent pattern:
- Initializer Agent: Sets up environment, creates feature list, init scripts
- Coding Agent: Makes incremental progress, one feature per session

Based on: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents

Usage:
    python main.py --project-dir ./my-project
    python main.py --project-dir ./my-project --spec ./my-spec.txt
    python main.py --project-dir ./my-project --max-iterations 5
"""

import argparse
import asyncio
import os
import sys
from pathlib import Path

# Allow running inside a Claude Code session (e.g. during testing).
# The SDK spawns a separate claude CLI process, which is safe.
os.environ.pop("CLAUDECODE", None)

from agent import run_autonomous_agent


DEFAULT_MODEL = "claude-sonnet-4-6"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Autonomous Coding Agent Harness",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start a new project with default spec
  python main.py --project-dir ./my-app

  # Use a custom app specification
  python main.py --project-dir ./my-app --spec ./specs/my-spec.txt

  # Use a specific model
  python main.py --project-dir ./my-app --model claude-opus-4-6

  # Limit to 5 iterations (for testing)
  python main.py --project-dir ./my-app --max-iterations 5

  # Resume existing project (auto-detected if feature_list.json exists)
  python main.py --project-dir ./my-app

  # Skip browser verification (headless mode)
  python main.py --project-dir ./my-app --no-browser

Environment Variables:
  ANTHROPIC_API_KEY    Your Anthropic API key (required)
        """,
    )

    parser.add_argument(
        "--project-dir",
        type=Path,
        required=True,
        help="Directory for the project",
    )

    parser.add_argument(
        "--spec",
        type=Path,
        default=None,
        help="Path to custom app specification file (default: built-in spec)",
    )

    parser.add_argument(
        "--max-iterations",
        type=int,
        default=None,
        help="Maximum number of agent iterations (default: unlimited)",
    )

    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=f"Claude model to use (default: {DEFAULT_MODEL})",
    )

    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Skip browser-based verification (headless mode)",
    )

    parser.add_argument(
        "--delay",
        type=int,
        default=3,
        help="Delay in seconds between sessions (default: 3)",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Resolve project directory
    project_dir = args.project_dir.resolve()

    try:
        asyncio.run(
            run_autonomous_agent(
                project_dir=project_dir,
                model=args.model,
                max_iterations=args.max_iterations,
                spec_path=args.spec,
                use_browser=not args.no_browser,
                session_delay=args.delay,
            )
        )
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        print(f"To resume, run: python main.py --project-dir {project_dir}")
    except Exception as e:
        print(f"\nFatal error: {e}")
        raise


if __name__ == "__main__":
    main()
