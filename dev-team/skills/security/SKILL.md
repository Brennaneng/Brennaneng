---
name: security
description: Run a security review with the dev-team security-engineer agent.
argument-hint: "[area to review]"
disable-model-invocation: true
context: fork
agent: dev-team:security-engineer
background: false
---

Review the security of the area below, or of the whole project if none is given. For each finding give severity, file and line, how it could be exploited, and the specific fix. List what you did not check.

Request: $ARGUMENTS
