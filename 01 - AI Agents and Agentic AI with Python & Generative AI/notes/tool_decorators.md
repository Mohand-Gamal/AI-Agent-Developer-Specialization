# Tool Decorators — Keeping Code and Documentation in Sync

Study notes for the Course 1 exercise implemented in `src/game/tools.py` and `src/tool_decorators_agent.py`.

## The Documentation & Schema Drift Problem

Manually registering `Action(...)` objects separates the Python implementation from its JSON Schema and description. Whenever a developer adds a parameter, changes a default, or updates behavior, the registration schema can silently fall out of sync—causing invalid LLM tool calls.

## How `@register_tool`, `get_tool_metadata`, and `get_json_type` Work

1. **`@register_tool(...)`** wraps a standard Python function without altering how it is called directly:
   - Calls `get_tool_metadata(func, ...)` to inspect the function.
   - Stores the extracted `description`, `parameters`, `function`, `terminal`, and `tags` inside the global `tools` dictionary.
   - Indexes the tool name in `tools_by_tag` for tag-based discovery (deduplicating per tag).
   - Returns the original `func` unchanged.
2. **`get_tool_metadata(...)`** derives metadata automatically (unless overridden via keyword arguments):
   - Defaults `tool_name` to `func.__name__` and `description` to `func.__doc__.strip()`.
   - Uses `inspect.signature(func)` and `typing.get_type_hints(func)` to inspect every parameter.
   - Skips injected context parameters (`action_context`, `action_agent`) and variadic `*args`/`**kwargs`.
   - Marks parameters without defaults (`inspect.Parameter.empty`) as `"required"`, and leaves parameters with defaults optional.
3. **`get_json_type(param_type)`** maps Python types to JSON Schema primitives (`str` -> `"string"`, `int` -> `"integer"`, `float` -> `"number"`, `bool` -> `"boolean"`, `list` -> `"array"`, `dict` -> `"object"`), keeping `bool` distinct from `int` and unwrapping `Optional[T]` / `Union[T, None]` / `T | None` and generic collections (`List[...]`, `Dict[...]`).

## Tag-Based Discovery & `PythonActionRegistry`

`PythonActionRegistry(tags=..., tool_names=...)` subclasses `ActionRegistry` to load matching entries from `tools` / `tools_by_tag` directly into an `Agent`, eliminating repetitive `Action(...)` registration boilerplate.

## Key Benefits

- **Single Source of Truth** — The Python function signature, type hints, and docstring drive both execution and LLM tool schemas.
- **Automatic Updates** — Adding an optional parameter (e.g., `encoding: str = "utf-8"` on `read_file`) updates the JSON Schema automatically.
- **Tag-Based Organization** — Group tools into reusable toolkits (e.g., `file_operations`, `read`, `search`, `system`) via `tools_by_tag`.
- **Cleaner Developer Experience** — Write normal documented Python functions while keeping GAME agent assembly declarative.
