"""Course 2: Multi-Agent Coordination with a call_agent Tool."""

import argparse
import json
from typing import Any, Callable, Dict, List, Optional, Tuple

from game.core import (
    ActionContext,
    Agent,
    AgentFunctionCallingActionLanguage,
    AgentRegistry,
    Goal,
    Memory,
    Prompt,
    PythonEnvironment,
)
from game.llm import generate_response
from game.tools import PythonActionRegistry, register_tool


class CalendarService:
    """In-memory calendar backend protected by an injected API key."""

    def __init__(self) -> None:
        """Initialize empty scheduled events."""
        self.events: List[Dict[str, Any]] = []

    def _verify_key(self, api_key: str) -> None:
        if not api_key:
            raise PermissionError("Missing calendar API key.")

    def find_available_slots(
        self,
        attendees: List[str],
        start_date: str,
        end_date: str,
        duration_minutes: int,
        api_key: str,
    ) -> List[Dict[str, Any]]:
        """Return non-conflicting meeting windows for all requested attendees."""
        self._verify_key(api_key)
        candidate_slots = [
            f"{start_date}T10:00:00Z",
            f"{start_date}T14:00:00Z",
            f"{end_date}T11:00:00Z",
        ]
        busy_times = {event["start_time"] for event in self.events}
        # Simulate an existing 10:00 conflict on start_date so the scheduler picks 14:00
        busy_times.add(f"{start_date}T10:00:00Z")

        available: List[Dict[str, Any]] = []
        for slot in candidate_slots:
            if slot not in busy_times:
                available.append(
                    {
                        "start_time": slot,
                        "duration_minutes": duration_minutes,
                        "attendees": attendees,
                    }
                )
        return available

    def create_event(
        self,
        title: str,
        description: str,
        start_time: str,
        duration_minutes: int,
        attendees: List[str],
        api_key: str,
    ) -> Dict[str, Any]:
        """Create and persist a calendar invitation."""
        self._verify_key(api_key)
        event = {
            "event_id": f"EVT-{len(self.events) + 1:03d}",
            "title": title,
            "description": description,
            "start_time": start_time,
            "duration_minutes": duration_minutes,
            "attendees": list(attendees),
            "status": "sent",
        }
        self.events.append(event)
        return event


class ProjectService:
    """In-memory project tracking service protected by an injected API token."""

    def __init__(self) -> None:
        """Seed sample project status data and empty update log."""
        self.projects: Dict[str, Dict[str, Any]] = {
            "PROJ-ALPHA": {
                "project_id": "PROJ-ALPHA",
                "name": "Payment Gateway v2 Migration",
                "status": "at_risk",
                "open_issues": [
                    "P99 checkout API latency spiked to 1,450ms in staging.",
                    "Database connection pool exhaustion requires cross-team triage.",
                ],
                "stakeholders": [
                    "maya@company.example",
                    "jordan@company.example",
                    "alex@company.example",
                ],
            }
        }
        self.logs: List[Dict[str, Any]] = []

    def _verify_token(self, api_token: str) -> None:
        if not api_token:
            raise PermissionError("Missing project API token.")

    def get_status(self, project_id: str, api_token: str) -> Dict[str, Any]:
        """Fetch current status and blockers for a project."""
        self._verify_token(api_token)
        if project_id not in self.projects:
            raise KeyError(f"Unknown project_id: {project_id}")
        return dict(self.projects[project_id])

    def log_update(
        self, entry_type: str, description: str, api_token: str
    ) -> Dict[str, Any]:
        """Append a status or decision update to the project log."""
        self._verify_token(api_token)
        entry = {
            "log_id": f"LOG-{len(self.logs) + 1:03d}",
            "entry_type": entry_type,
            "description": description,
        }
        self.logs.append(entry)
        return entry


calendar_service = CalendarService()
project_service = ProjectService()


@register_tool(tags=["multi_agent"])
def call_agent(action_context: ActionContext, agent_name: str, task: str) -> dict:
    """Invoke another agent to perform a specific task.

    Args:
        action_context: Contains registry of available agents
        agent_name: Name of the agent to call
        task: The task to ask the agent to perform

    Returns:
        The result from the invoked agent's final memory
    """
    agent_registry = action_context.get_agent_registry()
    if not agent_registry:
        raise ValueError("No agent registry found in context")

    agent_run = agent_registry.get_agent(agent_name)
    if not agent_run:
        raise ValueError(f"Agent '{agent_name}' not found in registry")

    invoked_memory = Memory()
    forwarded_props: Dict[str, Any] = {
        "auth_token": action_context.get("auth_token"),
        "user_config": action_context.get("user_config"),
        # Deliberately omit 'agent_registry' to prevent infinite recursion
    }
    for service_key in ("calendar_service", "project_service"):
        if service_key in action_context.properties:
            forwarded_props[service_key] = action_context.properties[service_key]

    try:
        result_memory = agent_run(
            user_input=task,
            memory=invoked_memory,
            action_context_props=forwarded_props,
        )
        if result_memory.items:
            last_memory = result_memory.items[-1]
            return {
                "success": True,
                "agent": agent_name,
                "result": last_memory.get("content", "No result content"),
            }
        return {
            "success": False,
            "error": "Agent failed to run.",
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@register_tool(tags=["scheduling"])
def check_availability(
    action_context: ActionContext,
    attendees: List[str],
    start_date: str,
    end_date: str,
    duration_minutes: int,
    _calendar_api_key: str,
) -> List[Dict[str, Any]]:
    """Find available time slots for all attendees."""
    svc = action_context.get("calendar_service") or calendar_service
    return svc.find_available_slots(
        attendees=attendees,
        start_date=start_date,
        end_date=end_date,
        duration_minutes=duration_minutes,
        api_key=_calendar_api_key,
    )


@register_tool(tags=["scheduling"])
def create_calendar_invite(
    action_context: ActionContext,
    title: str,
    description: str,
    start_time: str,
    duration_minutes: int,
    attendees: List[str],
    _calendar_api_key: str,
) -> Dict[str, Any]:
    """Create and send a calendar invitation."""
    svc = action_context.get("calendar_service") or calendar_service
    return svc.create_event(
        title=title,
        description=description,
        start_time=start_time,
        duration_minutes=duration_minutes,
        attendees=attendees,
        api_key=_calendar_api_key,
    )


@register_tool(tags=["project_management"])
def get_project_status(
    action_context: ActionContext,
    project_id: str,
    _project_api_token: str,
) -> Dict[str, Any]:
    """Retrieve current project status information."""
    svc = action_context.get("project_service") or project_service
    return svc.get_status(project_id=project_id, api_token=_project_api_token)


@register_tool(tags=["project_management"])
def update_project_log(
    action_context: ActionContext,
    entry_type: str,
    description: str,
    _project_api_token: str,
) -> Dict[str, Any]:
    """Record an update in the project log."""
    svc = action_context.get("project_service") or project_service
    return svc.log_update(
        entry_type=entry_type,
        description=description,
        api_token=_project_api_token,
    )


@register_tool(tags=["system"], terminal=True)
def terminate(message: str = "") -> str:
    """Terminate the agent loop and return a final summary message."""
    return message


def create_scheduler_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
) -> Agent:
    """Create the specialist scheduling agent."""
    return Agent(
        goals=[
            Goal(
                name="schedule_meetings",
                description="""Schedule meetings efficiently by:
                1. Finding times that work for all attendees
                2. Creating and sending calendar invites
                3. Handling any scheduling conflicts
                4. Calling terminate with the confirmed invite details""",
            )
        ],
        agent_language=AgentFunctionCallingActionLanguage(),
        action_registry=PythonActionRegistry(tags=["scheduling", "system"]),
        generate_response=generate_response_fn,
        environment=PythonEnvironment(),
    )


def create_project_manager_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
) -> Agent:
    """Create the coordinating project manager agent."""
    return Agent(
        goals=[
            Goal(
                name="project_oversight",
                description="""Manage project progress by:
                1. Getting the current project status
                2. Identifying when meetings are needed if there are issues in the project status log
                3. Delegating meeting scheduling to the "scheduler_agent" via call_agent
                4. Recording project updates and decisions with update_project_log
                5. Calling terminate with a clear final report""",
            )
        ],
        agent_language=AgentFunctionCallingActionLanguage(),
        action_registry=PythonActionRegistry(
            tags=["project_management", "multi_agent", "system"]
        ),
        generate_response=generate_response_fn,
        environment=PythonEnvironment(),
    )


def setup_meeting_system(
    pm_llm: Callable[[Prompt], str] = generate_response,
    scheduler_llm: Callable[[Prompt], str] = generate_response,
) -> Tuple[Agent, ActionContext, CalendarService, ProjectService]:
    """Wire Project Manager and Scheduler agents together via AgentRegistry and ActionContext."""
    cal_svc = CalendarService()
    proj_svc = ProjectService()

    scheduler_agent = create_scheduler_agent(generate_response_fn=scheduler_llm)
    project_manager = create_project_manager_agent(generate_response_fn=pm_llm)

    registry = AgentRegistry()
    registry.register_agent("scheduler_agent", scheduler_agent.run)

    action_context = ActionContext(
        {
            "agent_registry": registry,
            "auth_token": "demo-auth-token",
            "user_config": {"calendar_api_key": "cal-secret-key-001"},
            "_project_api_token": "proj-secret-token-001",
            "calendar_service": cal_svc,
            "project_service": proj_svc,
        }
    )

    return project_manager, action_context, cal_svc, proj_svc


def _make_demo_scheduler_responder() -> Callable[[Prompt], str]:
    """Scripted responder for the scheduling specialist agent."""
    state: Dict[str, Any] = {"step": 0}

    def responder(prompt: Prompt) -> str:
        step = state["step"]
        state["step"] += 1

        if step == 0:
            return json.dumps(
                {
                    "tool": "check_availability",
                    "args": {
                        "attendees": [
                            "maya@company.example",
                            "jordan@company.example",
                            "alex@company.example",
                        ],
                        "start_date": "2026-05-18",
                        "end_date": "2026-05-19",
                        "duration_minutes": 45,
                    },
                }
            )

        last_obs = json.loads(prompt.messages[-1]["content"])
        if step == 1:
            first_slot = last_obs["result"][0]
            return json.dumps(
                {
                    "tool": "create_calendar_invite",
                    "args": {
                        "title": "PROJ-ALPHA Latency & Pool Triage",
                        "description": (
                            "Address P99 checkout latency (1,450ms) and DB connection "
                            "pool exhaustion."
                        ),
                        "start_time": first_slot["start_time"],
                        "duration_minutes": first_slot["duration_minutes"],
                        "attendees": first_slot["attendees"],
                    },
                }
            )

        event = last_obs["result"]
        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": (
                        f"Scheduled '{event['title']}' ({event['event_id']}) at "
                        f"{event['start_time']} for {len(event['attendees'])} attendees."
                    )
                },
            }
        )

    return responder


def _make_demo_pm_responder() -> Callable[[Prompt], str]:
    """Scripted responder for the coordinating project manager agent."""
    state: Dict[str, Any] = {"step": 0, "status": None}

    def responder(prompt: Prompt) -> str:
        step = state["step"]
        state["step"] += 1

        if step == 0:
            return json.dumps(
                {"tool": "get_project_status", "args": {"project_id": "PROJ-ALPHA"}}
            )

        last_obs = json.loads(prompt.messages[-1]["content"])
        if step == 1:
            status = last_obs["result"]
            state["status"] = status
            stakeholders = ", ".join(status["stakeholders"])
            issues = "; ".join(status["open_issues"])
            return json.dumps(
                {
                    "tool": "call_agent",
                    "args": {
                        "agent_name": "scheduler_agent",
                        "task": (
                            f"Schedule a 45-minute triage meeting between 2026-05-18 and "
                            f"2026-05-19 for stakeholders ({stakeholders}) to resolve: {issues}"
                        ),
                    },
                }
            )

        if step == 2:
            delegation = last_obs["result"]
            return json.dumps(
                {
                    "tool": "update_project_log",
                    "args": {
                        "entry_type": "meeting_scheduled",
                        "description": (
                            f"Delegated triage scheduling for PROJ-ALPHA -> {delegation['result']}"
                        ),
                    },
                }
            )

        log_entry = last_obs["result"]
        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": (
                        f"Project PROJ-ALPHA reviewed; triage meeting scheduled and "
                        f"logged ({log_entry['log_id']})."
                    )
                },
            }
        )

    return responder


def run_demo() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Run offline multi-agent meeting scheduling demonstration."""
    project_manager, action_context, cal_svc, proj_svc = setup_meeting_system(
        pm_llm=_make_demo_pm_responder(),
        scheduler_llm=_make_demo_scheduler_responder(),
    )

    scheduler_agent = create_scheduler_agent(_make_demo_scheduler_responder())

    print("=== 1. Exposed Tool Schemas (Secrets & Context Hidden from LLM) ===")
    print("Project Manager tools:")
    for action in project_manager.actions.get_actions():
        print(f"- {action.name}: params={list(action.parameters.get('properties', {}).keys())}")
    print("Scheduler Specialist tools:")
    for action in scheduler_agent.actions.get_actions():
        print(f"- {action.name}: params={list(action.parameters.get('properties', {}).keys())}")

    print("\n=== 2. Running Multi-Agent Coordination Loop ===")
    memory = project_manager.run(
        "Review PROJ-ALPHA status, arrange any needed triage meeting via scheduler_agent, "
        "and log the decision.",
        max_iterations=10,
        action_context=action_context,
    )

    print(f"\nProject Manager memory items: {len(memory.get_memories())}")
    print("\n=== 3. Calendar Events Created ===")
    print(json.dumps(cal_svc.events, indent=2))
    print("\n=== 4. Project Log Entries ===")
    print(json.dumps(proj_svc.logs, indent=2))
    return cal_svc.events, proj_svc.logs


def main() -> None:
    """Run offline demo or live LiteLLM multi-agent coordination."""
    parser = argparse.ArgumentParser(
        description="Course 2 Task 7: Multi-Agent Coordination with call_agent"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run offline demonstration of Project Manager -> Scheduler delegation.",
    )
    parser.add_argument(
        "--project-id",
        type=str,
        default="PROJ-ALPHA",
        help="Project ID to review in live LiteLLM mode (default: PROJ-ALPHA).",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    project_manager, action_context, cal_svc, proj_svc = setup_meeting_system()
    memory = project_manager.run(
        f"Check status for project '{args.project_id}'. If there are open issues, "
        "delegate scheduling a triage meeting to 'scheduler_agent', log the update, "
        "and terminate with a summary.",
        max_iterations=12,
        action_context=action_context,
    )
    print("\n=== Calendar Events Created ===")
    print(json.dumps(cal_svc.events, indent=2))
    print("\n=== Project Log Entries ===")
    print(json.dumps(proj_svc.logs, indent=2))
    print(f"\nCompleted live workflow in {len(memory.get_memories())} memory items.")


if __name__ == "__main__":
    main()
