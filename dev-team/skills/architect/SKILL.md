---
name: architect
description: Design or review the architecture with the dev-team software-architect agent.
argument-hint: "<system or decision>"
disable-model-invocation: true
context: fork
agent: dev-team:software-architect
background: false
---

Design the architecture for the request below, or review the existing one if that is what it asks. Include a component diagram in Mermaid, the data flow, the interfaces, the decisions with their trade-offs, and the main risks.

Request: $ARGUMENTS
