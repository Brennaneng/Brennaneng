import base64
import json
from typing import Optional

import httpx


def _headers() -> dict:
    from config import settings
    return {
        "Authorization": f"Bearer {settings.github_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def _require_token() -> Optional[str]:
    from config import settings
    if not settings.github_token:
        return "Error: GITHUB_TOKEN is not configured."
    return None


def create_branch(repo: str, branch_name: str, base_branch: str = "main", **_) -> str:
    err = _require_token()
    if err:
        return err
    try:
        owner, name = repo.split("/", 1)
        with httpx.Client() as client:
            ref_resp = client.get(
                f"https://api.github.com/repos/{owner}/{name}/git/ref/heads/{base_branch}",
                headers=_headers(),
            )
            if ref_resp.status_code != 200:
                return f"Error getting base branch SHA: {ref_resp.text}"
            sha = ref_resp.json()["object"]["sha"]

            create_resp = client.post(
                f"https://api.github.com/repos/{owner}/{name}/git/refs",
                headers=_headers(),
                json={"ref": f"refs/heads/{branch_name}", "sha": sha},
            )
            if create_resp.status_code in (200, 201):
                return f"Branch '{branch_name}' created from '{base_branch}'."
            return f"Error creating branch: {create_resp.text}"
    except Exception as e:
        return f"Error: {e}"


def push_files(repo: str, branch: str, files: list, commit_message: str, **_) -> str:
    """files is a list of {"path": str, "content": str}"""
    err = _require_token()
    if err:
        return err
    try:
        owner, name = repo.split("/", 1)
        with httpx.Client() as client:
            results = []
            for f in files:
                path = f["path"]
                content = f["content"]
                encoded = base64.b64encode(content.encode()).decode()

                # Check if file exists to get SHA for update
                existing = client.get(
                    f"https://api.github.com/repos/{owner}/{name}/contents/{path}",
                    headers=_headers(),
                    params={"ref": branch},
                )
                payload: dict = {
                    "message": commit_message,
                    "content": encoded,
                    "branch": branch,
                }
                if existing.status_code == 200:
                    payload["sha"] = existing.json()["sha"]

                resp = client.put(
                    f"https://api.github.com/repos/{owner}/{name}/contents/{path}",
                    headers=_headers(),
                    json=payload,
                )
                if resp.status_code in (200, 201):
                    results.append(f"Pushed: {path}")
                else:
                    results.append(f"Failed to push {path}: {resp.text}")
            return "\n".join(results)
    except Exception as e:
        return f"Error: {e}"


def create_pull_request(
    repo: str, title: str, body: str, head: str, base: str = "main", **_
) -> str:
    err = _require_token()
    if err:
        return err
    try:
        owner, name = repo.split("/", 1)
        with httpx.Client() as client:
            resp = client.post(
                f"https://api.github.com/repos/{owner}/{name}/pulls",
                headers=_headers(),
                json={"title": title, "body": body, "head": head, "base": base},
            )
            if resp.status_code == 201:
                return f"PR created: {resp.json().get('html_url', '')}"
            return f"Error creating PR: {resp.text}"
    except Exception as e:
        return f"Error: {e}"


SCHEMAS = {
    "create_branch": {
        "name": "create_branch",
        "description": "Create a new git branch in a GitHub repository.",
        "input_schema": {
            "type": "object",
            "properties": {
                "repo": {"type": "string", "description": "GitHub repo in 'owner/name' format."},
                "branch_name": {"type": "string", "description": "Name for the new branch."},
                "base_branch": {"type": "string", "description": "Branch to base off. Defaults to 'main'."},
            },
            "required": ["repo", "branch_name"],
        },
    },
    "push_files": {
        "name": "push_files",
        "description": "Push one or more files to a GitHub repository branch.",
        "input_schema": {
            "type": "object",
            "properties": {
                "repo": {"type": "string", "description": "GitHub repo in 'owner/name' format."},
                "branch": {"type": "string", "description": "Target branch name."},
                "files": {
                    "type": "array",
                    "description": "List of files to push.",
                    "items": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string"},
                            "content": {"type": "string"},
                        },
                        "required": ["path", "content"],
                    },
                },
                "commit_message": {"type": "string", "description": "Git commit message."},
            },
            "required": ["repo", "branch", "files", "commit_message"],
        },
    },
    "create_pull_request": {
        "name": "create_pull_request",
        "description": "Open a pull request on GitHub.",
        "input_schema": {
            "type": "object",
            "properties": {
                "repo": {"type": "string", "description": "GitHub repo in 'owner/name' format."},
                "title": {"type": "string", "description": "PR title."},
                "body": {"type": "string", "description": "PR description (markdown)."},
                "head": {"type": "string", "description": "Source branch."},
                "base": {"type": "string", "description": "Target branch. Defaults to 'main'."},
            },
            "required": ["repo", "title", "body", "head"],
        },
    },
}
