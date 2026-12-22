---
name: docs
description: Write or update documentation with the dev-team technical-writer agent.
argument-hint: "[what to document]"
disable-model-invocation: true
context: fork
agent: dev-team:technical-writer
background: false
---

Write or update the documentation described below. If nothing is specified, make the README enough for a newcomer to install, run and use the project.

Request: $ARGUMENTS
