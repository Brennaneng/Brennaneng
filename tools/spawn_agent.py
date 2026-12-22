from concurrent.futures import ThreadPoolExecutor

import anthropic

from tools import registry

MAX_SPAWN_DEPTH = 2
MAX_PARALLEL_AGENTS = 4


def make_spawn_tools(client: anthropic.Anthropic, model: str, depth: int) -> dict:
    """Return {tool_name: (handler, schema)} for an agent running at the given depth."""

    def spawn_agent(role: str, task: str, allowed_tools: list[str], system_prompt: str = "") -> str:
        from agents.base_agent import BaseAgent  # circular import

        agent = BaseAgent(
            role_name=role,
            system_prompt=system_prompt
            or f"You are a {role}. Complete the assigned task using your tools, then report what you did.",
            allowed_tools=allowed_tools,
            client=client,
            model=model,
            depth=depth + 1,
        )
        return agent.run(task)

    def run_one(config: dict) -> str:
        role = config.get("role", "unnamed agent")
        try:
            return f"=== {role} OUTPUT ===\n{spawn_agent(**config)}"
        except Exception as e:
            return f"=== {role} ERROR ===\n{e}"

    def run_parallel_agents(agents: list[dict]) -> str:
        with ThreadPoolExecutor(max_workers=MAX_PARALLEL_AGENTS) as executor:
            return "\n\n".join(executor.map(run_one, agents))

    agent_schema = {
        "type": "object",
        "properties": {
            "role": {"type": "string", "description": "Role, e.g. 'Security Reviewer'."},
            "task": {
                "type": "string",
                "description": "Full task and context, including file paths. The sub-agent sees nothing else.",
            },
            "allowed_tools": {
                "type": "array",
                "items": {"type": "string", "enum": registry.tool_names()},
                "description": "Tools the sub-agent may use.",
            },
            "system_prompt": {"type": "string", "description": "Optional. Generated from role if omitted."},
        },
        "required": ["role", "task", "allowed_tools"],
    }

    return {
        "spawn_agent": (
            spawn_agent,
            {
                "name": "spawn_agent",
                "description": "Run one specialized sub-agent, wait for it, and return its output.",
                "input_schema": agent_schema,
            },
        ),
        "run_parallel_agents": (
            run_parallel_agents,
            {
                "name": "run_parallel_agents",
                "description": (
                    "Run several sub-agents at the same time and return all outputs. "
                    "Only for independent tasks: agents share a file system, so never "
                    "assign two of them the same file."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {"agents": {"type": "array", "items": agent_schema}},
                    "required": ["agents"],
                },
            },
        ),
    }
