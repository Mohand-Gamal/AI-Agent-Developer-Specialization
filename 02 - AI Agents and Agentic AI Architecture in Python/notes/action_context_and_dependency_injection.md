# Decoupling Tools via `ActionContext` and Dependency Injection

Study notes for the Course 2 dependency injection architecture implemented in `src/game/core.py` and `src/game/tools.py`.

## Why Decouple Tools from Agents?

A tool such as `analyze_code_quality` often needs context from the agent's conversation history (`Memory`—requirements, constraints, and prior design decisions), or request-specific credentials like an `auth_token`. Importing the `Agent` instance directly creates tight coupling, hurts reusability, and makes unit testing brittle.

## The `ActionContext` Container

`ActionContext` serves as an explicit dependency container passed into tools that request it:

```python
class ActionContext:
    def __init__(self, properties: Optional[Dict[str, Any]] = None) -> None:
        self.context_id = str(uuid.uuid4())
        self.properties: Dict[str, Any] = dict(properties) if properties else {}

    def get(self, key: str, default: Any = None) -> Any:
        return self.properties.get(key, default)

    def get_memory(self) -> Optional[Memory]:
        return self.properties.get("memory", None)
```

### Accessing Memory & Session-Specific Dependencies

- **Conversation History**: `analyze_code_quality(action_context, code)` calls `action_context.get_memory()` to extract prior user requirements and implementation decisions into a grounded code-review prompt.
- **Per-Request Credentials**: `update_review_status(action_context, review_id, status)` reads `action_context.get("auth_token")` rather than hardcoding tokens.
- **Environment Flexibility**: `Agent.run(..., action_context_props={"auth_token": ...})` lets callers swap contexts across development, testing, and production without modifying tool code.

## Selective Dependency Injection in `PythonEnvironment`

Simple tools like `to_uppercase(text: str) -> str` should never receive `Memory` or authentication tokens they do not use. Putting `if needs_auth_token(...)` checks inside `Agent.handle_agent_response` would bloat the agent loop with dependency plumbing and weaken security isolation.

Instead, `PythonEnvironment.execute_action` inspects each tool's Python signature and injects only what the tool declares:

1. **`action_context`**: Injected automatically if `"action_context"` is in `inspect.signature(action.function).parameters`.
2. **`_`-Prefixed Parameters**: Any parameter starting with `_` (e.g., `_auth_token`, `_db_connection`, `_user_config`) is automatically populated from matching keys in `action_context.properties` (or `user_config`).

## Hiding Injected Dependencies in `@register_tool`

`get_tool_metadata` skips `action_context`, `action_agent`, and any parameter where `param_name.startswith("_")` when generating the tool's JSON Schema:

- A tool defined as `update_settings(action_context, setting_name, new_value, _auth_token, _user_config)` only exposes `setting_name` and `new_value` to the LLM.
- The agent supplies domain arguments (`{"setting_name": "theme", "new_value": "dark"}`), while `PythonEnvironment` injects `action_context`, `_auth_token`, and `_user_config` at execution time.

## Separation of Concerns

| Component | Responsibility |
| --------- | -------------- |
| **Agent** | Decides which action to invoke next based on goals, memory, and public tool schemas. |
| **Tool** | Declares required domain inputs and hidden runtime dependencies (`action_context`, `_...`). |
| **Environment (`PythonEnvironment`)** | Inspects tool signatures, injects requested dependencies selectively, and formats execution results. |
| **`ActionContext`** | Holds request-scoped resources (`llm`, `memory`, `agent_registry`, auth tokens, DB connections, configs). |
