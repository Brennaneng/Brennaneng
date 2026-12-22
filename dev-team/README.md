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
