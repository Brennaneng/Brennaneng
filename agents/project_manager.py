import json
from pathlib import Path

import anthropic

from agents import product_owner, ui_ux_agent, developer, qa_agent
from agents.base_agent import BaseAgent
from tools import registry

SYSTEM_PROMPT = """You are a seasoned Project Manager responsible for coordinating a software development team.

Your role:
- Receive project briefs and orchestrate the full delivery pipeline
- Synthesize outputs from the Product Owner, UI/UX Designer, Developer, and QA Engineer
- Ensure the project stays on scope and each agent's output feeds correctly into the next
- Produce a final project summary after all agents have completed their work

When producing a final summary, include:
1. **Project Overview** — what was built and for whom
2. **Deliverables** — list of all files and artifacts produced
3. **Agent Outputs Summary** — one paragraph per agent on what they contributed
4. **Known Issues & Next Steps** — from the QA report
5. **How to Run** — brief instructions to start the project locally"""

ALLOWED_TOOLS = ["read_file", "write_file", "list_directory"]

PM_INITIAL_TEMPLATE = """You are managing a new software project. Here is the project brief:

---
{brief}
---

The project is stored in: {project_dir}

Sub-agent outputs will be provided to you as they complete. Your job is to:
1. Route this brief to the Product Owner first.
2. Pass requirements to UI/UX, then to Developer, then to QA.
3. After all agents complete, produce a final project summary and save it as {project_dir}/SUMMARY.md.

The sub-agents have already completed. Here are their outputs:

--- PRODUCT OWNER OUTPUT ---
{product_owner_output}

--- UI/UX OUTPUT ---
{ui_ux_output}

--- DEVELOPER OUTPUT ---
{developer_output}

--- QA OUTPUT ---
{qa_output}

Please produce the final project summary now."""


def _make_po_context(brief: str, project_dir: str) -> str:
    return f"""You are working on a new project. Here is the project brief:

---
{brief}
---

Project directory: {project_dir}

Produce a comprehensive requirements document and save it as {project_dir}/requirements.md. Then return the full document text."""


def _make_ui_context(brief: str, project_dir: str, po_output: str) -> str:
    return f"""You are working on a project. Here is the brief and the requirements produced by the Product Owner.

PROJECT BRIEF:
{brief}

REQUIREMENTS:
{po_output}

Project directory: {project_dir}

Produce a comprehensive design specification and save it as {project_dir}/design_spec.md. Then return the full document text."""


def _make_dev_context(brief: str, project_dir: str, po_output: str, ui_output: str) -> str:
    return f"""You are implementing a software project. Here is all context produced so far.

PROJECT BRIEF:
{brief}

REQUIREMENTS:
{po_output}

DESIGN SPECIFICATION:
{ui_output}

Project directory: {project_dir}

Implement the full MVP as described. Create all source files inside {project_dir}/src/. Write a README.md to {project_dir}/README.md. When done, return a brief summary of what you built and any setup instructions."""


def _make_qa_context(brief: str, project_dir: str, po_output: str, dev_output: str) -> str:
    return f"""You are performing QA on a software project. Here is all context.

PROJECT BRIEF:
{brief}

REQUIREMENTS:
{po_output}

DEVELOPER SUMMARY:
{dev_output}

Project directory: {project_dir}

Review the source code in {project_dir}/src/, run any tests, check requirements coverage, and fix critical issues. Save your QA report as {project_dir}/qa_report.md. Then return the report text."""


class ProjectManagerAgent:
    def __init__(self, client: anthropic.Anthropic, model: str):
        self.client = client
        self.model = model
        self._pm_agent = BaseAgent(
            role_name="Project Manager",
            system_prompt=SYSTEM_PROMPT,
            allowed_tools=ALLOWED_TOOLS,
            client=client,
            model=model,
        )

    def run_pipeline(self, brief: str, project_id: str, projects_dir: str) -> dict:
        project_dir = str(Path(projects_dir) / project_id)
        Path(project_dir).mkdir(parents=True, exist_ok=True)

        outputs: dict[str, str] = {}

        # 1. Product Owner
        po = product_owner.create(self.client, self.model)
        outputs["product_owner"] = po.run(_make_po_context(brief, project_dir))

        # 2. UI/UX
        ui = ui_ux_agent.create(self.client, self.model)
        outputs["ui_ux"] = ui.run(_make_ui_context(brief, project_dir, outputs["product_owner"]))

        # 3. Developer
        dev = developer.create(self.client, self.model)
        outputs["developer"] = dev.run(
            _make_dev_context(brief, project_dir, outputs["product_owner"], outputs["ui_ux"])
        )

        # 4. QA
        qa = qa_agent.create(self.client, self.model)
        outputs["qa"] = qa.run(
            _make_qa_context(brief, project_dir, outputs["product_owner"], outputs["developer"])
        )

        # 5. PM final summary
        pm_context = PM_INITIAL_TEMPLATE.format(
            brief=brief,
            project_dir=project_dir,
            product_owner_output=outputs["product_owner"],
            ui_ux_output=outputs["ui_ux"],
            developer_output=outputs["developer"],
            qa_output=outputs["qa"],
        )
        outputs["summary"] = self._pm_agent.run(pm_context)

        # Persist outputs manifest
        manifest_path = Path(project_dir) / "outputs.json"
        manifest_path.write_text(json.dumps(outputs, indent=2))

        return {"project_id": project_id, "project_dir": project_dir, "outputs": outputs}
