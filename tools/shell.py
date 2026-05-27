import subprocess


def run_command(command: str, working_dir: str = ".", timeout: int = 60, **_) -> str:
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=working_dir,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        output = []
        if result.stdout:
            output.append(result.stdout)
        if result.stderr:
            output.append(f"[stderr]\n{result.stderr}")
        output.append(f"[exit code: {result.returncode}]")
        return "\n".join(output)
    except subprocess.TimeoutExpired:
        return f"Error: command timed out after {timeout}s"
    except Exception as e:
        return f"Error running command: {e}"


SCHEMAS = {
    "run_command": {
        "name": "run_command",
        "description": "Execute a shell command and return stdout, stderr, and exit code.",
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Shell command to run."},
                "working_dir": {
                    "type": "string",
                    "description": "Directory to run the command in. Defaults to current directory.",
                },
                "timeout": {
                    "type": "integer",
                    "description": "Max seconds to wait before killing the command. Defaults to 60.",
                },
            },
            "required": ["command"],
        },
    }
}
