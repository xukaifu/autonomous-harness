"""Tests for the security hook allowlist."""

import asyncio
import pytest
from security import (
    extract_commands,
    split_command_segments,
    bash_security_hook,
    validate_pkill_command,
    validate_chmod_command,
    validate_init_script,
)


# --- extract_commands tests ---

def test_simple_command():
    assert extract_commands("ls -la") == ["ls"]

def test_piped_commands():
    assert extract_commands("cat file.txt | grep pattern") == ["cat", "grep"]

def test_chained_commands():
    assert extract_commands("npm install && npm run dev") == ["npm", "npm"]

def test_semicolon_commands():
    assert extract_commands("pwd; ls -la") == ["pwd", "ls"]

def test_path_command():
    assert extract_commands("/usr/bin/python3 script.py") == ["python3"]

def test_variable_assignment():
    assert extract_commands("NODE_ENV=production npm start") == ["npm"]

def test_empty_command():
    assert extract_commands("") == []

def test_malformed_command():
    assert extract_commands("echo 'unclosed") == []


# --- split_command_segments tests ---

def test_split_and():
    assert split_command_segments("a && b") == ["a", "b"]

def test_split_or():
    assert split_command_segments("a || b") == ["a", "b"]

def test_split_semicolon():
    assert split_command_segments("a; b") == ["a", "b"]

def test_split_mixed():
    result = split_command_segments("a && b; c || d")
    assert result == ["a", "b", "c", "d"]


# --- bash_security_hook tests ---

def run_hook(command: str):
    """Helper to run the async hook synchronously."""
    return asyncio.run(
        bash_security_hook({
            "tool_name": "Bash",
            "tool_input": {"command": command},
        })
    )

def test_allowed_command():
    result = run_hook("ls -la")
    assert result == {}

def test_blocked_command():
    result = run_hook("sudo rm -rf /")
    assert result.get("decision") == "block"

def test_blocked_ssh():
    result = run_hook("ssh user@host")
    assert result.get("decision") == "block"

def test_allowed_git():
    result = run_hook("git log --oneline -20")
    assert result == {}

def test_allowed_npm():
    result = run_hook("npm install && npm run dev")
    assert result == {}

def test_non_bash_tool():
    result = asyncio.run(
        bash_security_hook({
            "tool_name": "Read",
            "tool_input": {"file_path": "/etc/passwd"},
        })
    )
    assert result == {}


# --- validate_pkill_command tests ---

def test_pkill_node_allowed():
    allowed, _ = validate_pkill_command("pkill node")
    assert allowed

def test_pkill_random_blocked():
    allowed, reason = validate_pkill_command("pkill systemd")
    assert not allowed

def test_pkill_flag_allowed():
    allowed, _ = validate_pkill_command("pkill -f 'node server.js'")
    assert allowed


# --- validate_chmod_command tests ---

def test_chmod_plus_x_allowed():
    allowed, _ = validate_chmod_command("chmod +x init.sh")
    assert allowed

def test_chmod_777_blocked():
    allowed, reason = validate_chmod_command("chmod 777 file.txt")
    assert not allowed

def test_chmod_recursive_blocked():
    allowed, reason = validate_chmod_command("chmod -R +x .")
    assert not allowed


# --- validate_init_script tests ---

def test_init_sh_allowed():
    allowed, _ = validate_init_script("./init.sh")
    assert allowed

def test_other_script_blocked():
    allowed, reason = validate_init_script("./malicious.sh")
    assert not allowed


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
