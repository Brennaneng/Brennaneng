from typing import Optional


def web_search(query: str, max_results: int = 5, **_) -> str:
    try:
        from tavily import TavilyClient
        from config import settings

        if not settings.tavily_api_key:
            return "Error: TAVILY_API_KEY is not configured."

        client = TavilyClient(api_key=settings.tavily_api_key)
        response = client.search(query=query, max_results=max_results)
        results = response.get("results", [])
        if not results:
            return "No results found."

        lines = []
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. {r.get('title', 'No title')}")
            lines.append(f"   URL: {r.get('url', '')}")
            lines.append(f"   {r.get('content', '')[:300]}")
            lines.append("")
        return "\n".join(lines)
    except ImportError:
        return "Error: tavily-python is not installed. Run: pip install tavily-python"
    except Exception as e:
        return f"Error during web search: {e}"


SCHEMAS = {
    "web_search": {
        "name": "web_search",
        "description": "Search the web for information using Tavily. Returns titles, URLs, and content snippets.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query."},
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to return (default 5).",
                },
            },
            "required": ["query"],
        },
    }
}
