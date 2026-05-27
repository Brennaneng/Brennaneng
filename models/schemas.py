from enum import Enum
from typing import Optional
from pydantic import BaseModel


class ProjectStatus(str, Enum):
    pending = "pending"
    running = "running"
    complete = "complete"
    failed = "failed"


class ProjectRequest(BaseModel):
    brief: str


class AgentOutputs(BaseModel):
    product_owner: Optional[str] = None
    ui_ux: Optional[str] = None
    developer: Optional[str] = None
    qa: Optional[str] = None
    summary: Optional[str] = None


class ProjectResponse(BaseModel):
    project_id: str
    status: ProjectStatus
    outputs: Optional[AgentOutputs] = None
    error: Optional[str] = None
