"""Tool decorator and introspection utilities for GAME framework agents."""

import inspect
import types
from typing import Any, Callable, Dict, List, Optional, Union, get_args, get_origin, get_type_hints

from .core import Action, ActionRegistry

tools: Dict[str, Dict[str, Any]] = {}
tools_by_tag: Dict[str, List[str]] = {}

_PRIMITIVE_JSON_TYPES: Dict[Any, str] = {
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean",
    list: "array",
    dict: "object",
}

_ARRAY_ORIGINS = (list, tuple, set, frozenset)
_SKIPPED_PARAMS = {"action_context", "action_agent"}


def get_json_type(param_type: Any) -> str:
    """Convert a Python type annotation into its JSON Schema type name."""
    if param_type in _PRIMITIVE_JSON_TYPES:
        return _PRIMITIVE_JSON_TYPES[param_type]

    origin = get_origin(param_type)
    if origin is Union or origin is types.UnionType:
        non_none_args = [arg for arg in get_args(param_type) if arg is not type(None)]
        if non_none_args:
            return get_json_type(non_none_args[0])
        return "string"

    if origin in _ARRAY_ORIGINS:
        return "array"
    if origin is dict:
        return "object"

    return "string"


def _get_array_item_schema(param_type: Any) -> Dict[str, str]:
    """Build a JSON Schema items definition for array-typed parameters."""
    origin = get_origin(param_type)
    if origin is Union or origin is types.UnionType:
        non_none_args = [arg for arg in get_args(param_type) if arg is not type(None)]
        if non_none_args:
            return _get_array_item_schema(non_none_args[0])
        return {"type": "string"}

    if origin in _ARRAY_ORIGINS:
        type_args = get_args(param_type)
        if type_args and type_args[0] is not Ellipsis:
            return {"type": get_json_type(type_args[0])}

    return {"type": "string"}


def get_tool_metadata(
    func: Callable[..., Any],
    tool_name: Optional[str] = None,
    description: Optional[str] = None,
    parameters_override: Optional[Dict[str, Any]] = None,
    terminal: bool = False,
    tags: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Extract metadata and JSON Schema parameters for a decorated tool function."""
    resolved_name = tool_name or func.__name__
    resolved_description = description or (
        func.__doc__.strip() if func.__doc__ else "No description provided."
    )

    if parameters_override is None:
        signature = inspect.signature(func)
        try:
            type_hints = get_type_hints(func)
        except Exception:
            type_hints = {}

        args_schema: Dict[str, Any] = {
            "type": "object",
            "properties": {},
            "required": [],
        }

        for param_name, param in signature.parameters.items():
            if param_name in _SKIPPED_PARAMS or param_name.startswith("_"):
                continue
            if param.kind in (
                inspect.Parameter.VAR_POSITIONAL,
                inspect.Parameter.VAR_KEYWORD,
            ):
                continue

            param_type = type_hints.get(param_name, str)
            json_type = get_json_type(param_type)
            prop_schema: Dict[str, Any] = {"type": json_type}
            if json_type == "array":
                prop_schema["items"] = _get_array_item_schema(param_type)
            args_schema["properties"][param_name] = prop_schema

            if param.default == inspect.Parameter.empty:
                args_schema["required"].append(param_name)
    else:
        args_schema = parameters_override

    return {
        "tool_name": resolved_name,
        "description": resolved_description,
        "parameters": args_schema,
        "function": func,
        "terminal": terminal,
        "tags": list(tags) if tags else [],
    }


def register_tool(
    tool_name: Optional[str] = None,
    description: Optional[str] = None,
    parameters_override: Optional[Dict[str, Any]] = None,
    terminal: bool = False,
    tags: Optional[List[str]] = None,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Register a Python function as an agent tool and index it by tag."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        metadata = get_tool_metadata(
            func=func,
            tool_name=tool_name,
            description=description,
            parameters_override=parameters_override,
            terminal=terminal,
            tags=tags,
        )

        registered_name = metadata["tool_name"]
        tools[registered_name] = {
            "description": metadata["description"],
            "parameters": metadata["parameters"],
            "function": metadata["function"],
            "terminal": metadata["terminal"],
            "tags": metadata["tags"],
        }

        for tag in metadata["tags"]:
            if tag not in tools_by_tag:
                tools_by_tag[tag] = []
            if registered_name not in tools_by_tag[tag]:
                tools_by_tag[tag].append(registered_name)

        return func

    return decorator


class PythonActionRegistry(ActionRegistry):
    """ActionRegistry populated automatically from @register_tool registrations."""

    def __init__(
        self,
        tags: Optional[List[str]] = None,
        tool_names: Optional[List[str]] = None,
    ) -> None:
        """Load matching registered tools filtered by tags and/or tool names."""
        super().__init__()

        if tags is None and tool_names is None:
            selected_names = list(tools.keys())
        else:
            selected_names = []
            if tags:
                for tag in tags:
                    for name in tools_by_tag.get(tag, []):
                        if name not in selected_names:
                            selected_names.append(name)
            if tool_names:
                for name in tool_names:
                    if name in tools and name not in selected_names:
                        selected_names.append(name)

        for name in selected_names:
            tool_data = tools[name]
            self.register(
                Action(
                    name=name,
                    function=tool_data["function"],
                    description=tool_data["description"],
                    parameters=tool_data["parameters"],
                    terminal=tool_data["terminal"],
                )
            )


def clear_registered_tools() -> None:
    """Clear global tool and tag registries in place."""
    tools.clear()
    tools_by_tag.clear()
