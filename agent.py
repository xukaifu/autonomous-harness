"""
Agent Session Logic
===================

Core agent interaction functions for running autonomous coding sessions.
Implements the two-agent pattern: initializer (session 1) + coding agent (sessions 2+).

Uses the `claude` CLI directly via subprocess for maximum reliability.
"""

import asyncio
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from progress import (
    print_session_header,
    print_progress_summary,
    count_passing_tests,
)
from prompts import get_initializer_prompt, get_coding_prompt


# Valid project types
VALID_PROJECT_TYPES = {"web-app", "server", "cli", "library"}


def detect_project_type(project_dir: Path) -> str:
    """Detect project type from the app spec file.

    Looks for '## Project Type' section in app_spec.md or app_spec.txt.
    Returns one of: web-app, server, cli, library.
    Defaults to 'web-app' if not specified.
    """
    for ext in (".md", ".txt"):
        spec_file = project_dir / f"app_spec{ext}"
        if spec_file.exists():
            content = spec_file.read_text()
            match = re.search(
                r"##\s*Project\s*Type\s*\n+\s*(\S+)",
                content,
                re.IGNORECASE,
            )
            if match:
                ptype = match.group(1).strip().lower()
                if ptype in VALID_PROJECT_TYPES:
                    return ptype
    return "web-app"


def find_claude_cli() -> str:
    """Find the claude CLI binary."""
    result = subprocess.run(["which", "claude"], capture_output=True, text=True)
    if result.returncode == 0:
        return result.stdout.strip()
    # Common locations
    for path in [
        Path.home() / ".local" / "bin" / "claude",
        Path("/usr/local/bin/claude"),
        Path("/opt/homebrew/bin/claude"),
    ]:
        if path.exists():
            return str(path)
    raise FileNotFoundError(
        "claude CLI not found. Install it from: https://docs.anthropic.com/en/docs/claude-code"
    )


def run_agent_session(
    prompt: str,
    project_dir: Path,
    model: str,
    allowed_tools: list[str],
    max_turns: int = 200,
) -> tuple[str, str]:
    """
    Run a single agent session via the claude CLI.

    Uses `claude --print` for reliable, non-interactive execution.

    Returns:
        (status, response_text) where status is "continue" or "error"
    """
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] Running claude CLI session...\n")

    claude_bin = find_claude_cli()

    cmd = [
        claude_bin,
        "--print",
        "--model", model,
        "--max-turns", str(max_turns),
        "--output-format", "text",
    ]

    # Only restrict tools if a non-empty list is provided.
    # Empty list means no restriction (all tools available).
    for tool in allowed_tools:
        cmd.extend(["--allowedTools", tool])

    # Remove CLAUDECODE env var to allow nested execution
    env = dict(__import__("os").environ)
    env.pop("CLAUDECODE", None)

    try:
        result = subprocess.run(
            cmd,
            input=prompt,
            cwd=str(project_dir),
            capture_output=True,
            text=True,
            env=env,
            timeout=1800,  # 30 minute timeout per session
        )

        response_text = result.stdout
        if response_text:
            print(response_text)

        if result.stderr:
            # Filter out noise, show actual errors
            errors = [
                line for line in result.stderr.split("\n")
                if line.strip()
                and "warning" not in line.lower()
                and "debug" not in line.lower()
            ]
            if errors:
                print(f"  [stderr: {'; '.join(errors[:3])}]")

        print("-" * 70 + "\n")

        if result.returncode != 0:
            print(f"  CLI exited with code {result.returncode}")
            return "error", response_text

        return "continue", response_text

    except subprocess.TimeoutExpired:
        print("\n  [Timeout] Session exceeded 30 minutes")
        return "error", "timeout"
    except Exception as e:
        print(f"\n  [Error] {e}")
        return "error", str(e)


async def run_autonomous_agent(
    project_dir: Path,
    model: str,
    max_iterations: Optional[int] = None,
    spec_path: Optional[Path] = None,
    use_browser: bool = True,
    session_delay: int = 3,
) -> None:
    """
    Run the autonomous agent loop.
    """
    print("\n" + "=" * 70)
    print("  AUTONOMOUS CODING AGENT HARNESS")
    print("=" * 70)
    print(f"\n  Project:    {project_dir}")
    print(f"  Model:      {model}")
    if max_iterations:
        print(f"  Max iter:   {max_iterations}")
    else:
        print(f"  Max iter:   unlimited")

    # Verify claude CLI exists
    try:
        claude_bin = find_claude_cli()
        print(f"  CLI:        {claude_bin}")
    except FileNotFoundError as e:
        print(f"\n  ERROR: {e}")
        return

    print()

    # Create project directory
    project_dir.mkdir(parents=True, exist_ok=True)

    # Copy app spec to project if provided or use default
    has_spec = (project_dir / "app_spec.txt").exists() or (project_dir / "app_spec.md").exists()
    if spec_path and spec_path.exists():
        if not has_spec:
            dest_name = "app_spec" + spec_path.suffix
            shutil.copy(spec_path, project_dir / dest_name)
            print(f"  Copied spec from: {spec_path}")
    elif not has_spec:
        prompts_dir = Path(__file__).parent / "prompts"
        for ext in (".md", ".txt"):
            default_spec = prompts_dir / f"app_spec{ext}"
            if default_spec.exists():
                shutil.copy(default_spec, project_dir / f"app_spec{ext}")
                print("  Using default app spec")
                break
        else:
            print("  WARNING: No app_spec found. Create app_spec.md or use --spec flag.")
            return

    # Detect project type from spec
    project_type = detect_project_type(project_dir)
    print(f"  Type:       {project_type}")

    # Determine browser usage: explicit --no-browser overrides, otherwise auto-detect
    if not use_browser:
        needs_browser = False
    else:
        needs_browser = project_type == "web-app"

    print(f"  Browser:    {'enabled' if needs_browser else 'disabled'}")

    # Check if this is a fresh start or continuation
    feature_list = project_dir / "feature_list.json"
    is_first_run = not feature_list.exists()

    if is_first_run:
        print("\n  Status: FRESH START - will use initializer agent")
        print()
        print("  " + "=" * 60)
        print("  NOTE: First session may take 10-20+ minutes.")
        print("  " + "=" * 60)
    else:
        print("\n  Status: CONTINUING existing project")
        print_progress_summary(project_dir)

    print()

    # Allowed tools
    # Core tools are always available. For web-app projects that need
    # browser automation, we don't restrict tools so the agent can use
    # whatever browser MCP server the user has configured (Puppeteer,
    # Playwright, etc.).
    if needs_browser:
        allowed_tools = []  # Empty = no restriction, all tools available
    else:
        allowed_tools = ["Read", "Write", "Edit", "Glob", "Grep", "Bash"]

    # Main loop
    iteration = 0

    while True:
        iteration += 1

        if max_iterations and iteration > max_iterations:
            print(f"\n  Reached max iterations ({max_iterations})")
            break

        print_session_header(iteration, is_first_run and iteration == 1)

        # Choose prompt based on session type
        if is_first_run and iteration == 1:
            prompt = get_initializer_prompt()
        else:
            prompt = get_coding_prompt()

        # Run the session
        status, response = run_agent_session(
            prompt=prompt,
            project_dir=project_dir,
            model=model,
            allowed_tools=allowed_tools,
            max_turns=200,
        )

        # Post-session summary
        passing, total = count_passing_tests(project_dir)
        if total > 0:
            pct = (passing / total) * 100
            print(f"  Progress: {passing}/{total} features passing ({pct:.1f}%)")

            if passing == total:
                print("\n  ALL FEATURES PASSING! Project complete.")
                break

        if status == "error":
            print("  Session had an error, will retry with fresh context...")

        # Delay between sessions
        if max_iterations is None or iteration < max_iterations:
            print(f"\n  Next session in {session_delay}s...")
            await asyncio.sleep(session_delay)

    # Final summary
    print("\n" + "=" * 70)
    print("  SESSION COMPLETE")
    print("=" * 70)
    print(f"\n  Project: {project_dir}")
    print_progress_summary(project_dir)
    print()
    print("  To resume: python main.py --project-dir " + str(project_dir))
    print("=" * 70)
