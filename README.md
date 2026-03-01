# Autonomous Coding Agent Harness

A long-running autonomous coding harness based on the two-agent pattern from
[Anthropic's engineering blog](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents).

Uses `claude --print` CLI subprocess for reliable, non-interactive agent sessions.

## Supported Project Types

| Type | Description | Verification Method |
|------|-------------|-------------------|
| **web-app** | Web application with UI | Browser automation (user-configured) |
| **server** | Backend service / API | curl / HTTP requests |
| **cli** | Command-line tool | Command execution + exit codes |
| **library** | Reusable library / SDK | Unit tests |

The project type is auto-detected from the `## Project Type` field in your spec.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Harness (main.py)                     │
│  ┌──────────────┐    ┌──────────────┐                   │
│  │  Initializer  │───▶│  Coding Agent │──▶ loop...       │
│  │  Agent (1x)   │    │  (N sessions) │                  │
│  └──────────────┘    └──────────────┘                   │
│         │                    │                           │
│         ▼                    ▼                           │
│  ┌──────────────┐    ┌──────────────┐                   │
│  │ feature_list  │    │   progress   │                   │
│  │    .json      │    │    .txt      │                   │
│  └──────────────┘    └──────────────┘                   │
│         │                    │                           │
│         └────────┬───────────┘                           │
│                  ▼                                       │
│           ┌──────────┐                                   │
│           │   git    │  (checkpoint & recovery)          │
│           └──────────┘                                   │
└─────────────────────────────────────────────────────────┘
```

Each session runs as a `claude --print` subprocess with the prompt passed via stdin,
a 30-minute timeout, and up to 200 turns per session.

## Two-Agent Pattern

1. **Initializer Agent** (first session only):
   - Reads `app_spec.md` (or `app_spec.txt`) project specification
   - Detects project type and adapts test categories accordingly
   - Generates `feature_list.json` with 200+ end-to-end test cases
   - Creates `init.sh` for environment setup
   - Initializes git repo with baseline commit
   - Creates `claude-progress.txt`

2. **Coding Agent** (all subsequent sessions):
   - Reads progress notes and git logs for context
   - Runs verification tests appropriate to the project type
   - Works on ONE feature per session
   - Verifies using the right method (browser / curl / CLI / unit tests)
   - Commits progress and updates logs

## Prerequisites

- **Claude CLI** installed and authenticated (`claude --version` should work)
- **Python 3.10+**

The harness uses the `claude` CLI directly via subprocess. No API key environment
variable is needed — the CLI handles authentication through its own OAuth flow.

For **web-app** projects: configure your preferred browser automation MCP server
(Puppeteer, Playwright, etc.) in your Claude CLI settings. The harness does not
mandate a specific browser tool.

## Usage

```bash
# Start a new project (uses default app spec)
python main.py --project-dir ./my-project

# With custom app spec (Markdown or plain text)
python main.py --project-dir ./my-project --spec ./my-app-spec.md

# Limit iterations (for testing)
python main.py --project-dir ./my-project --max-iterations 3

# Use a specific model
python main.py --project-dir ./my-project --model claude-opus-4-6

# Skip browser verification (even for web-app projects)
python main.py --project-dir ./my-project --no-browser

# Custom delay between sessions (default: 3s)
python main.py --project-dir ./my-project --delay 5

# Resume an existing project (auto-detected if feature_list.json exists)
python main.py --project-dir ./my-project
```

### CLI Options

| Option | Default | Description |
|--------|---------|-------------|
| `--project-dir` | (required) | Directory for the project |
| `--spec` | built-in spec | Path to custom app specification file |
| `--model` | `claude-sonnet-4-6` | Claude model to use |
| `--max-iterations` | unlimited | Maximum number of agent iterations |
| `--no-browser` | false | Skip browser-based verification |
| `--delay` | 3 | Seconds to wait between sessions |

## Project Structure

```
autonomous-harness/
├── main.py              # Entry point, CLI argument parsing
├── agent.py             # Core agent loop (claude --print subprocess)
├── security.py          # Bash command allowlist & validation hooks
├── progress.py          # Progress tracking (feature_list.json reader)
├── prompts.py           # Prompt template loader
├── client.py            # SDK-based client config (alternative path)
├── test_security.py     # Unit tests for security hooks (26 tests)
├── test_spec.md         # Minimal counter app spec for testing
├── requirements.txt     # Python dependencies
└── prompts/
    ├── initializer_prompt.md   # Session 1 instructions
    ├── coding_prompt.md        # Sessions 2+ instructions
    └── app_spec.md             # Default placeholder spec
```

## Key Files Generated (in project directory)

| File | Purpose |
|------|---------|
| `feature_list.json` | Source of truth for all features (JSON, never delete entries) |
| `claude-progress.txt` | Human-readable session log |
| `init.sh` | Environment setup script |
| `app_spec.md` / `app_spec.txt` | Project specification (copied from `--spec` or default) |

## Writing a Good Spec

The spec quality directly determines the output quality. Use the
`app-spec-generator` Claude Code skill to generate specs interactively:

> Just tell Claude Code: "help me create an app spec for [your project]"

The skill will guide you through the required sections for your project type.

### Spec Structure by Project Type

**All types require:** Project Type, Overview, Technology Stack, Core Features, Success Criteria

| Section | web-app | server | cli | library |
|---------|---------|--------|-----|---------|
| Database Schema | If applicable | If applicable | - | - |
| API Endpoints | If applicable | Required | - | - |
| CLI Interface | - | - | Required | - |
| Public API | - | - | - | Required |
| UI Layout | Required | - | - | - |
| Design System | Required | - | - | - |

## Security

The harness restricts which bash commands the agent can execute:

- **Allowlist**: Only pre-approved commands can run (see `security.py`)
- **Blocked commands**: `sudo`, `ssh`, `docker`, `kubectl`, `eval`, etc.
- **Extra validation**: `pkill` limited to dev processes, `chmod` limited to `+x`, only `./init.sh` allowed as script
- **Filesystem**: Agent operates within the project directory

When using the SDK-based path (`client.py`), additional OS-level sandboxing is available.

## Customization

### Custom Prompts

Edit files in `prompts/` to customize agent behavior:
- `initializer_prompt.md` - First session setup instructions
- `coding_prompt.md` - Ongoing coding session instructions

### Browser Automation

For web-app projects, the harness does not mandate a specific browser automation
tool. Configure your preferred MCP server in your Claude CLI settings:

- **Puppeteer**: `npx puppeteer-mcp-server`
- **Playwright**: Use the Playwright MCP server
- **Other**: Any browser automation MCP that provides navigate/click/screenshot tools

## Testing

```bash
# Run security hook unit tests
python -m pytest test_security.py -v

# Quick smoke test with the counter app spec
python main.py --project-dir /tmp/test-counter --spec test_spec.md --max-iterations 2
```
