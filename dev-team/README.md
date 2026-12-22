# Dev team

A product team for Claude Code. Give it a brief, and your main session acts as project manager, directing four agents: Product Owner, UI/UX Designer, Developer and QA Engineer. It runs on your Claude plan, so it needs no API key. Agents running in parallel use up your plan's limits faster.

## Install

In Claude Code:

```
/plugin marketplace add brennaneng/brennaneng
/plugin install dev-team@brennaneng
```

## Use

Open any project and run:

```
/dev-team:build A booking site for a dog groomer, with online payments
```

It pauses for your approval once the requirements are written. The team shares its work in `docs/dev-team/` inside your project.

You can also ask for one agent: "Use the dev-team qa-engineer agent to test the checkout page."

## Specialists

These stay out of the way until you ask. Name them in a brief, or run one directly:

| Command | Agent | Does |
|---|---|---|
| `/dev-team:architect` | software-architect | Designs system structure, chooses technology and reviews architecture for scale, cost and maintainability |
| `/dev-team:security` | security-engineer | Reviews code, dependencies and configuration for vulnerabilities, with evidence and fixes |
| `/dev-team:devops` | devops-engineer | Sets up builds, CI, containers, hosting configuration, monitoring and release steps |
| `/dev-team:database` | database-engineer | Designs schemas, migrations, indexes and queries, and fixes slow or unsafe data access |
| `/dev-team:docs` | technical-writer | Writes READMEs, setup guides, API references and user guides, checked against the code |
| `/dev-team:research` | market-researcher | Researches competitors, users, pricing and demand, with sources, before a product is built |

## Models

The Product Owner, technical writer and market researcher run on Sonnet to save usage. Every other agent, and the project manager, uses the model your session is on, so `/model` changes them. To change one agent, edit or remove the `model:` line in the top block of its file in `agents/`.

## Update

```
/plugin marketplace update brennaneng
/plugin update dev-team@brennaneng
```
