from tools import filesystem, shell, web_search, github_tools

_HANDLERS: dict = {
    "read_file": filesystem.read_file,
    "write_file": filesystem.write_file,
    "list_directory": filesystem.list_directory,
    "create_directory": filesystem.create_directory,
    "run_command": shell.run_command,
    "web_search": web_search.web_search,
    "create_branch": github_tools.create_branch,
    "push_files": github_tools.push_files,
    "create_pull_request": github_tools.create_pull_request,
}

_SCHEMAS: dict = {
    **filesystem.SCHEMAS,
    **shell.SCHEMAS,
    **web_search.SCHEMAS,
    **github_tools.SCHEMAS,
}


def tool_names() -> list[str]:
    return list(_SCHEMAS)


def get_tools_for_agent(allowed: list[str]) -> list[dict]:
    return [_SCHEMAS[name] for name in allowed if name in _SCHEMAS]


def dispatch(tool_name: str, tool_input: dict) -> str:
    handler = _HANDLERS.get(tool_name)
    if handler is None:
        return f"Error: unknown tool '{tool_name}'"
    return handler(**tool_input)
