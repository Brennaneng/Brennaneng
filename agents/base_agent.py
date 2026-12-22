import anthropic
from tools import registry
from tools.spawn_agent import MAX_SPAWN_DEPTH, make_spawn_tools


class BaseAgent:
    def __init__(
        self,
        role_name: str,
        system_prompt: str,
        allowed_tools: list[str],
        client: anthropic.Anthropic,
        model: str,
        depth: int = 0,
    ):
        self.role_name = role_name
        self.system_prompt = system_prompt
        self.allowed_tools = allowed_tools
        self.client = client
        self.model = model
        self.spawn_tools = make_spawn_tools(client, model, depth) if depth < MAX_SPAWN_DEPTH else {}

    def _execute_tool(self, block) -> dict:
        result = {"type": "tool_result", "tool_use_id": block.id}
        try:
            if block.name in self.spawn_tools:
                handler, _ = self.spawn_tools[block.name]
                result["content"] = handler(**block.input)
            elif block.name in self.allowed_tools:
                result["content"] = registry.dispatch(block.name, block.input)
            else:
                raise ValueError(f"tool '{block.name}' is not available to this agent")
        except Exception as e:
            result["content"] = f"Error: {e}"
            result["is_error"] = True
        return result

    def run(self, context: str) -> str:
        messages = [{"role": "user", "content": context}]
        tools = registry.get_tools_for_agent(self.allowed_tools)
        tools += [schema for _, schema in self.spawn_tools.values()]

        while True:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=8096,
                system=self.system_prompt,
                tools=tools,
                messages=messages,
            )

            # Collect any text from this response turn
            text_parts = [
                block.text
                for block in response.content
                if block.type == "text"
            ]

            if response.stop_reason == "end_turn":
                return "\n".join(text_parts) if text_parts else ""

            if response.stop_reason == "tool_use":
                # Append assistant message with full content (text + tool calls)
                messages.append({"role": "assistant", "content": response.content})

                # Execute each tool call and build the tool_result blocks
                tool_results = [
                    self._execute_tool(block)
                    for block in response.content
                    if block.type == "tool_use"
                ]

                messages.append({"role": "user", "content": tool_results})
            else:
                # Unexpected stop reason — return whatever text we have
                return "\n".join(text_parts) if text_parts else f"[stopped: {response.stop_reason}]"
