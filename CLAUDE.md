# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Project Is

This repo holds two independent versions of the same agent team:

- **`dev-team/`**: a Claude Code plugin that needs no API key. `skills/build/SKILL.md` makes the main session the project manager; `agents/*.md` are the four core roles plus six on-demand specialists. Each specialist has a skill that runs it directly (`context: fork`); the agent file holds how it works and the skill holds the task. Agents share work through `docs/dev-team/` in the target project. `.claude-plugin/marketplace.json` makes this repo installable. Check changes with `claude plugin validate ./dev-team`, try them with `claude --plugin-dir ./dev-team`, and bump `version` in `plugin.json` so installed copies update.
- **The Python API server** (everything else), described below. Changes to one version's prompts do not affect the other.

A multi-agent development system built on the Anthropic SDK. A single REST API call submits a project brief; five specialized Claude agents (Product Owner → UI/UX + backend Developer in parallel → frontend Developer → QA → Project Manager summary) run in stages, each building on the previous agent's output. All agents share a common tool set (file system, shell, web search, GitHub API).

## Running the Server

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in your API keys
uvicorn server:app --reload
```

## Required Environment Variables

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Anthropic API key |
| `GITHUB_TOKEN` | No | GitHub PAT — needed for `create_branch`, `push_files`, `create_pull_request` tools |
| `TAVILY_API_KEY` | No | Tavily API key — needed for `web_search` tool |
| `MODEL` | No | Claude model ID (default: `claude-opus-4-7`) |
| `PROJECTS_DIR` | No | Directory where project outputs are saved (default: `./projects`) |

## Calling the API

```bash
# Submit a project brief (returns project_id immediately)
curl -X POST http://localhost:8000/project \
  -H 'Content-Type: application/json' \
  -d '{"brief": "Build a task management web app with user authentication"}'

# Poll for completion
curl http://localhost:8000/project/{project_id}

# List all projects
curl http://localhost:8000/projects
```

Outputs are also written to `./projects/{project_id}/` as markdown files:
- `requirements.md` — Product Owner output
- `design_spec.md` — UI/UX output
- `src/` — Developer-generated code
- `README.md` — Project README from Developer
- `qa_report.md` — QA report
- `SUMMARY.md` — PM final summary
- `outputs.json` — Raw text from all agents

## Architecture

```
server.py                   FastAPI app; runs pipeline as a background task
agents/
  base_agent.py             BaseAgent class — Anthropic API call loop with tool execution
  project_manager.py        Orchestrates the staged pipeline; holds context-building helpers
  product_owner.py          Requirements, user stories, acceptance criteria
  ui_ux_agent.py            Design spec, components, design tokens, a11y
  developer.py              Writes source code, creates files, commits to git
  qa_agent.py               Runs tests, reviews code, fixes critical bugs
tools/
  registry.py               Central tool registry — maps name → handler + schema
  spawn_agent.py            spawn_agent, run_parallel_agents (built per agent, not in registry)
  filesystem.py             read_file, write_file, list_directory, create_directory
  shell.py                  run_command (subprocess)
  web_search.py             web_search (Tavily)
  github_tools.py           create_branch, push_files, create_pull_request (GitHub REST API)
models/schemas.py           Pydantic models for API request/response
config.py                   pydantic-settings configuration
```

### How the Pipeline Works

`ProjectManagerAgent.run_pipeline()` in `agents/project_manager.py` drives the flow. UI/UX and the Developer's backend phase run in parallel threads; the Developer then builds the frontend from the finished design spec. Each sub-agent receives a `context` string built from the brief plus the relevant prior agents' outputs. The PM agent runs last to synthesize a final summary.

Each agent's allowed tools are declared as `ALLOWED_TOOLS` in its module and passed to `BaseAgent`, which uses `tools/registry.py` to filter schemas and dispatch calls.

### Sub-Agents

`BaseAgent` gives every agent `spawn_agent` and `run_parallel_agents` on top of its `ALLOWED_TOOLS`. Limits are in `tools/spawn_agent.py`: `MAX_SPAWN_DEPTH` (pipeline agents are depth 0; agents at the max depth get no spawn tools) and `MAX_PARALLEL_AGENTS` (per call). Sub-agents can be granted any registry tool, including ones their parent lacks. Parallel agents share the file system with no locking.

### Adding a New Agent

1. Create `agents/your_agent.py` following the pattern in `product_owner.py`:
   - Define `SYSTEM_PROMPT`, `ALLOWED_TOOLS`, and a `create(client, model) -> BaseAgent` factory
2. Add a context-builder helper in `agents/project_manager.py`
3. Insert the agent call in `ProjectManagerAgent.run_pipeline()` at the appropriate pipeline stage
4. Add its output key to `models/schemas.py` → `AgentOutputs`

### Adding a New Tool

1. Implement the handler function and add its Anthropic schema dict to a `SCHEMAS` dict in `tools/`
2. Register both in `tools/registry.py` (`_HANDLERS` and `_SCHEMAS`)
3. Add the tool name to any agent's `ALLOWED_TOOLS` list that should have access
