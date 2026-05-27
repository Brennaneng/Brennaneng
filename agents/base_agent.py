import anthropic
from tools import registry


class BaseAgent:
    def __init__(
        self,
        role_name: str,
        system_prompt: str,
        allowed_tools: list[str],
        client: anthropic.Anthropic,
        model: str,
    ):
        self.role_name = role_name
        self.system_prompt = system_prompt
        self.allowed_tools = allowed_tools
        self.client = client
        self.model = model

    def run(self, context: str) -> str:
        messages = [{"role": "user", "content": context}]
        tools = registry.get_tools_for_agent(self.allowed_tools)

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
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        result = registry.dispatch(block.name, block.input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result,
                        })

                messages.append({"role": "user", "content": tool_results})
            else:
                # Unexpected stop reason — return whatever text we have
                return "\n".join(text_parts) if text_parts else f"[stopped: {response.stop_reason}]"
