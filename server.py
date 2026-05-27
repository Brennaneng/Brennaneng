import uuid
from contextlib import asynccontextmanager

import anthropic
from fastapi import BackgroundTasks, FastAPI, HTTPException

from config import settings
from agents.project_manager import ProjectManagerAgent
from models.schemas import AgentOutputs, ProjectRequest, ProjectResponse, ProjectStatus

# In-memory project state store (swap for Redis/DB in production)
_projects: dict[str, dict] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.anthropic_client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    yield


app = FastAPI(
    title="Multi-Agent Development System",
    description="Orchestrates Product Owner, UI/UX, Developer, and QA agents to deliver software projects.",
    version="1.0.0",
    lifespan=lifespan,
)


def _run_pipeline(project_id: str, brief: str, client: anthropic.Anthropic) -> None:
    _projects[project_id]["status"] = ProjectStatus.running
    try:
        pm = ProjectManagerAgent(client=client, model=settings.model)
        result = pm.run_pipeline(
            brief=brief,
            project_id=project_id,
            projects_dir=settings.projects_dir,
        )
        _projects[project_id]["status"] = ProjectStatus.complete
        _projects[project_id]["outputs"] = result["outputs"]
    except Exception as e:
        _projects[project_id]["status"] = ProjectStatus.failed
        _projects[project_id]["error"] = str(e)


@app.post("/project", response_model=ProjectResponse, status_code=202)
async def create_project(request: ProjectRequest, background_tasks: BackgroundTasks):
    """Submit a project brief. Returns a project_id immediately; poll GET /project/{id} for results."""
    project_id = str(uuid.uuid4())
    _projects[project_id] = {"status": ProjectStatus.pending, "brief": request.brief}
    background_tasks.add_task(
        _run_pipeline, project_id, request.brief, app.state.anthropic_client
    )
    return ProjectResponse(project_id=project_id, status=ProjectStatus.pending)


@app.get("/project/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str):
    """Get the current status and outputs of a project."""
    project = _projects.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project '{project_id}' not found.")

    outputs = None
    if project.get("outputs"):
        outputs = AgentOutputs(**project["outputs"])

    return ProjectResponse(
        project_id=project_id,
        status=project["status"],
        outputs=outputs,
        error=project.get("error"),
    )


@app.get("/projects", response_model=list[ProjectResponse])
async def list_projects():
    """List all projects and their statuses."""
    return [
        ProjectResponse(
            project_id=pid,
            status=data["status"],
            error=data.get("error"),
        )
        for pid, data in _projects.items()
    ]
