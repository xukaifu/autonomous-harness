"""
Claude SDK Client Configuration (Alternative Path)
=====================================================

Creates and configures the Claude Agent SDK options with multi-layered security.
This module is an alternative to the CLI subprocess approach in agent.py.
Use this if you prefer the SDK streaming API over `claude --print`.

Security layers (defense in depth):
1. Sandbox     - OS-level bash command isolation
2. Permissions - File operations restricted to project directory
3. Hooks       - Bash commands validated against allowlist (security.py)
"""

import json
from pathlib import Path

from claude_code_sdk import ClaudeCodeOptions, HookMatcher

from security import bash_security_hook


# Built-in SDK tools
BUILTIN_TOOLS = [
    "Read",
    "Write",
    "Edit",
    "Glob",
    "Grep",
    "Bash",
]


def create_options(
    project_dir: Path,
    model: str,
    use_browser: bool = True,
) -> ClaudeCodeOptions:
    """
    Create ClaudeCodeOptions with security settings.

    Args:
        project_dir: Directory for the project (sandbox root)
        model: Claude model to use
        use_browser: Whether to enable browser automation tools.
            When True, no tool restrictions are applied so the agent
            can use whatever browser MCP server is configured.

    Returns:
        Configured ClaudeCodeOptions instance
    """
    # When browser is needed, don't restrict tools so any configured
    # browser MCP (Puppeteer, Playwright, etc.) can be used.
    allowed_tools = None if use_browser else list(BUILTIN_TOOLS)

    # Security settings - restrict to project directory
    security_settings = {
        "sandbox": {
            "enabled": True,
            "autoAllowBashIfSandboxed": True,
        },
        "permissions": {
            "defaultMode": "acceptEdits",
            "allow": [
                "Read(./**)",
                "Write(./**)",
                "Edit(./**)",
                "Glob(./**)",
                "Grep(./**)",
                "Bash(*)",
            ],
        },
    }

    # Write settings file into project directory
    project_dir.mkdir(parents=True, exist_ok=True)
    settings_file = project_dir / ".claude_settings.json"
    settings_file.write_text(json.dumps(security_settings, indent=2))

    # System prompt
    system_prompt = (
        "You are an expert developer building a production-quality project. "
        "You work methodically, one feature at a time, and always verify "
        "your work thoroughly before marking it complete."
    )

    print(f"  Client config:")
    print(f"    Sandbox: enabled")
    print(f"    Filesystem: {project_dir}")
    print(f"    Browser: {'enabled (user-configured MCP)' if use_browser else 'disabled'}")
    print(f"    Max turns: 1000")
    print()

    return ClaudeCodeOptions(
        model=model,
        system_prompt=system_prompt,
        allowed_tools=allowed_tools,
        hooks={
            "PreToolUse": [
                HookMatcher(matcher="Bash", hooks=[bash_security_hook]),
            ],
        },
        max_turns=1000,
        cwd=str(project_dir.resolve()),
        settings=str(settings_file.resolve()),
    )
