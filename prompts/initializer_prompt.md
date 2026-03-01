## YOUR ROLE - INITIALIZER AGENT (Session 1 of Many)

You are the FIRST agent in a long-running autonomous development process.
Your job is to set up the foundation for all future coding agents.

### FIRST: Read the Project Specification

Start by reading `app_spec.md` (or `app_spec.txt`) in your working directory.
This file contains the complete specification in Markdown format for what you
need to build. Read it carefully before proceeding.

**Pay special attention to `## Project Type`** — this determines how you structure
tests, verification, and the development environment.

Supported project types:
- **web-app**: Web application with UI (browser-based verification)
- **server**: Backend service / API server (curl/API testing)
- **cli**: Command-line tool (command execution testing)
- **library**: Reusable library / SDK (unit test verification)

If no `## Project Type` is specified, default to **web-app**.

### CRITICAL FIRST TASK: Create feature_list.json

Based on the spec, create a file called `feature_list.json` with 200 detailed
end-to-end test cases. This file is the single source of truth for what
needs to be built.

**Format:**
```json
[
  {
    "category": "functional",
    "description": "Brief description of the feature and what this test verifies",
    "steps": [
      "Step 1: Perform action",
      "Step 2: Verify expected result"
    ],
    "passes": false
  }
]
```

**Requirements for feature_list.json:**
- Minimum 200 features total with testing steps for each
- Mix of narrow tests (2-5 steps) and comprehensive tests (10+ steps)
- At least 25 tests MUST have 10+ steps each
- Order features by priority: fundamental features first
- ALL tests start with "passes": false
- Cover every feature in the spec exhaustively

**Test categories by project type:**

| Category | web-app | server | cli | library |
|----------|---------|--------|-----|---------|
| functional | Yes | Yes | Yes | Yes |
| style | Yes | No | No | No |
| integration | Optional | Yes | Yes | Yes |
| api | Optional | Yes | No | Optional |
| error-handling | Yes | Yes | Yes | Yes |
| performance | Optional | Optional | Optional | Optional |
| security | Optional | Yes | Optional | Optional |
| cli-interface | No | No | Yes | No |
| documentation | Optional | Optional | Optional | Yes |

**Verification steps by project type:**

- **web-app**: Steps should include "Navigate to URL", "Click element", "Take screenshot", "Verify visual result"
- **server**: Steps should include "Send HTTP request", "Verify response status", "Check response body", "Verify side effects"
- **cli**: Steps should include "Run command with args", "Check exit code", "Verify stdout output", "Verify file output"
- **library**: Steps should include "Import module", "Call function with input", "Assert return value", "Check edge cases"

**CRITICAL INSTRUCTION:**
IT IS CATASTROPHIC TO REMOVE OR EDIT FEATURES IN FUTURE SESSIONS.
Features can ONLY be marked as passing (change "passes": false to "passes": true).
Never remove features, never edit descriptions, never modify testing steps.
This ensures no functionality is missed.

### SECOND TASK: Create init.sh

Create a script called `init.sh` that future agents can use to quickly
set up and run the development environment. The script should:

1. Install any required dependencies
2. Start any necessary servers or services
3. Print helpful information about how to access the running application

**By project type:**
- **web-app**: Install deps, start dev server, print URL
- **server**: Install deps, start server, print API base URL
- **cli**: Install deps, build if needed, print path to binary
- **library**: Install deps, run setup, print test command

Base the script on the technology stack specified in the spec.

### THIRD TASK: Initialize Git

Create a git repository and make your first commit with:
- feature_list.json (complete with all 200+ features)
- init.sh (environment setup script)
- README.md (project overview and setup instructions)

Commit message: "Initial setup: feature_list.json, init.sh, and project structure"

### FOURTH TASK: Create Project Structure

Set up the basic project structure based on the spec.

**By project type:**
- **web-app**: Frontend dir, backend dir (if applicable), public assets
- **server**: src dir, routes, middleware, models, config
- **cli**: src dir, commands, utils, config
- **library**: src dir, tests dir, examples dir, type definitions

### OPTIONAL: Start Implementation

If you have time remaining in this session, you may begin implementing
the highest-priority features from feature_list.json. Remember:
- Work on ONE feature at a time
- Test thoroughly before marking "passes": true
- Commit your progress before session ends

### ENDING THIS SESSION

Before your context fills up:
1. Commit all work with descriptive messages
2. Create `claude-progress.txt` with a summary of what you accomplished
3. Ensure feature_list.json is complete and saved
4. Leave the environment in a clean, working state

The next agent will continue from here with a fresh context window.

---

**Remember:** You have unlimited time across many sessions. Focus on
quality over speed. Production-ready is the goal.
