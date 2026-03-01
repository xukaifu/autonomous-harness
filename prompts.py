"""
Prompt Loading Utilities
========================

Functions for loading prompt templates from the prompts directory.
"""

import shutil
from pathlib import Path


PROMPTS_DIR = Path(__file__).parent / "prompts"


def load_prompt(name: str) -> str:
    """Load a prompt template from the prompts directory."""
    prompt_path = PROMPTS_DIR / f"{name}.md"
    return prompt_path.read_text()


def get_initializer_prompt() -> str:
    """Load the initializer prompt (used for session 1 only)."""
    return load_prompt("initializer_prompt")


def get_coding_prompt() -> str:
    """Load the coding agent prompt (used for sessions 2+)."""
    return load_prompt("coding_prompt")


def copy_spec_to_project(project_dir: Path, spec_path: Path = None) -> None:
    """Copy the app spec file into the project directory.

    Supports both .txt and .md spec files. The destination filename
    preserves the original extension.
    """
    # Check if any spec already exists in project
    for ext in (".txt", ".md"):
        if (project_dir / f"app_spec{ext}").exists():
            return

    if spec_path and spec_path.exists():
        dest_name = "app_spec" + spec_path.suffix
        shutil.copy(spec_path, project_dir / dest_name)
        print(f"  Copied spec from: {spec_path}")
    else:
        # Try .md first, then .txt
        for ext in (".md", ".txt"):
            default_spec = PROMPTS_DIR / f"app_spec{ext}"
            if default_spec.exists():
                shutil.copy(default_spec, project_dir / f"app_spec{ext}")
                print("  Using default app spec")
                break
