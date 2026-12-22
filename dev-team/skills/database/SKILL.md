---
name: database
description: Design or improve the database with the dev-team database-engineer agent.
argument-hint: "<schema, migration or slow query>"
disable-model-invocation: true
context: fork
agent: dev-team:database-engineer
background: false
---

Do the database work described below. Document the schema with a Mermaid diagram, the reason for each index, and how to apply and reverse each migration.

Request: $ARGUMENTS
