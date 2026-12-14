# Multi-Agent Coordination with a `call_agent` Tool

Study notes for the Course 2 architecture implemented in `src/game/core.py`, `src/game/tools.py`, and `src/multi_agent_meeting_scheduler.py`.

## Exposing Multi-Agent Collaboration as a Tool

Rather than hardcoding custom orchestration pipelines, one agent can delegate subtasks to another through a standard `@register_tool` interface: `call_agent(action_context, agent_name, task)`.

1. **Discovery via `AgentRegistry` & `ActionContext`**:
   - `AgentRegistry` maps string names (`"scheduler_agent"`) to `agent.run` callables.
   - `ActionContext.get_agent_registry()` supplies that directory to `call_agent` without exposing it to unrelated tools or the LLM schema.
2. **Memory Isolation**:
   - Each invocation creates a fresh `Memory()` instance (`invoked_memory`) so the called specialist starts with a clean slate and never mixes conversation histories with the caller.
3. **Scoped Context Forwarding & Recursion Prevention**:
   - `call_agent` forwards only needed context properties (`auth_token`, `user_config`) via `Agent.run(..., action_context_props=...)`.
   - It explicitly **omits `agent_registry`** from `action_context_props`, preventing circular calls and infinite recursion loops.
4. **Result & Error Handling**:
   - Extracts the final memory item (`result_memory.items[-1]`) and returns `{"success": True, "agent": agent_name, "result": ...}`, or `{"success": False, "error": ...}` if execution fails or produces empty memory.

## Secret & Config Injection via `_`-Prefixed Parameters

Tools requiring credentials (`_calendar_api_key`, `_project_api_token`) prefix those parameter names with `_`:

- `get_tool_metadata` skips `_`-prefixed parameters alongside `action_context` so API secrets never appear in LLM tool schemas.
- `Environment.execute_action` injects `_`-prefixed arguments automatically at runtime from `action_context.properties` or `action_context.get("user_config")`.

## Separation of Concerns: Project Manager + Scheduler Specialist

| Agent | Tags / Tools | Responsibility |
| ----- | ------------ | -------------- |
| `project_manager` | `project_management`, `multi_agent`, `system` (`get_project_status`, `call_agent`, `update_project_log`, `terminate`) | Monitors project blockers, decides when a meeting is needed, delegates scheduling, and logs decisions. |
| `scheduler_agent` | `scheduling`, `system` (`check_availability`, `create_calendar_invite`, `terminate`) | Finds non-conflicting slots across attendees and sends calendar invitations. |

## Memory Interaction Patterns in Multi-Agent Systems

How collaborating agents share and manage `Memory` determines how much context and reasoning flows across agent boundaries:

| Pattern | Tool / Function | Memory Passed In | Memory Returned to Caller | Analogy | Best Used When |
| ------- | --------------- | ---------------- | ------------------------- | ------- | -------------- |
| **Message Passing** | `call_agent` | Fresh `Memory()` | Final item only (`result_memory.items[-1]`) | Sending an email & receiving the final answer | Caller only needs the outcome (e.g., PM -> scheduler). |
| **Memory Reflection** | `call_agent_with_reflection` | Fresh `Memory()` | Copies all invoked items back into `caller_memory` as `f"{agent_name}_thought"` | Asking a colleague to explain their thought process | Caller needs visibility into intermediate reasoning (e.g., research coordinator -> data analyst). |
| **Memory Handoff** | `hand_off_to_agent` | Existing `action_context.get_memory()` | Shared `Memory` object mutated in place | Transferring a case with full case notes | Next agent must continue the conversation with full history (e.g., customer service -> tech support). |

### 1. Message Passing (`call_agent`)

Starts the target agent with a clean `Memory()` and returns only its concluding item:

```python
@register_tool()
def call_agent(action_context: ActionContext, agent_name: str, task: str) -> dict:
    agent_registry = action_context.get_agent_registry()
    agent_run = agent_registry.get_agent(agent_name)

    invoked_memory = Memory()
    result_memory = agent_run(user_input=task, memory=invoked_memory)

    return {"result": result_memory.items[-1].get("content", "No result")}
```

### 2. Memory Reflection (`call_agent_with_reflection`)

Runs the specialist in a fresh `Memory()`, then appends each step of its reasoning into `caller_memory` tagged with `f"{agent_name}_thought"` (optionally omitting the final item to avoid duplication):

```python
@register_tool()
def call_agent_with_reflection(
    action_context: ActionContext, agent_name: str, task: str
) -> dict:
    agent_registry = action_context.get_agent_registry()
    agent_run = agent_registry.get_agent(agent_name)

    result_memory = agent_run(user_input=task, memory=Memory())
    caller_memory = action_context.get_memory()

    for memory_item in result_memory.items:
        caller_memory.add_memory({
            "type": f"{agent_name}_thought",
            "content": memory_item["content"],
        })

    return {
        "result": result_memory.items[-1].get("content", "No result"),
        "memories_added": len(result_memory.items),
    }
```

### 3. Memory Handoff (`hand_off_to_agent`)

Passes the caller's existing `Memory` directly into the target agent so control transfers seamlessly with full conversation history:

```python
@register_tool()
def hand_off_to_agent(
    action_context: ActionContext, agent_name: str, task: str
) -> dict:
    agent_registry = action_context.get_agent_registry()
    agent_run = agent_registry.get_agent(agent_name)

    current_memory = action_context.get_memory()
    result_memory = agent_run(user_input=task, memory=current_memory)

    return {
        "result": result_memory.items[-1].get("content", "No result"),
        "memory_id": id(result_memory),
    }
```
