"""LiteLLM backend adapter for Course 2 GAME agents."""

import json
import os
from typing import Any, Dict

import jsonschema

from .core import ActionContext, Prompt


def generate_response(prompt: Prompt) -> str:
    """Send a structured Prompt to LiteLLM and return tool JSON or text content."""
    from dotenv import find_dotenv, load_dotenv
    from litellm import completion

    load_dotenv(find_dotenv())
    model = os.getenv("LLM_MODEL", "gemini/gemini-3.5-flash-lite")

    kwargs: Dict[str, Any] = {
        "model": model,
        "messages": prompt.messages,
        "max_tokens": 2048,
    }
    if prompt.tools:
        kwargs["tools"] = prompt.tools

    response = completion(**kwargs)
    message = response.choices[0].message
    tool_calls = getattr(message, "tool_calls", None)
    if tool_calls:
        first_call = tool_calls[0]
        raw_args = first_call.function.arguments or "{}"
        try:
            parsed_args = json.loads(raw_args)
        except json.JSONDecodeError:
            parsed_args = {}
        return json.dumps(
            {
                "tool": first_call.function.name,
                "args": parsed_args if isinstance(parsed_args, dict) else {},
            }
        )

    return getattr(message, "content", "") or ""


def extract_json_text(raw_response: str) -> str:
    """Extract JSON content from a ```json block, generic ``` fence, or raw text."""
    stripped = raw_response.strip()

    if "```json" in stripped:
        start = stripped.find("```json")
        content_start = start + len("```json")
        end = stripped.rfind("```")
        if end <= content_start:
            raise ValueError("Missing closing ``` fence after ```json block.")
        return stripped[content_start:end].strip()

    if stripped.startswith("```"):
        first_newline = stripped.find("\n")
        end = stripped.rfind("```")
        if first_newline != -1 and end > first_newline:
            return stripped[first_newline + 1 : end].strip()

    return stripped


def call_llm_for_json(
    action_context: ActionContext, schema: dict, prompt: str
) -> dict:
    """Prompt the LLM to produce JSON adhering to schema with 3-attempt retry and validation."""
    generate_response_fn = action_context.get("llm")
    if generate_response_fn is None:
        raise ValueError("ActionContext must provide an 'llm' callable.")

    system_instruction = (
        "You MUST produce output that adheres to the following JSON schema:\n\n"
        f"{json.dumps(schema, indent=4)}. Output your JSON in a ```json markdown block."
    )

    for attempt in range(3):
        try:
            response = generate_response_fn(
                Prompt(
                    messages=[
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": prompt},
                    ]
                )
            )
            cleaned = extract_json_text(response)
            parsed = json.loads(cleaned)
            jsonschema.validate(instance=parsed, schema=schema)
            return parsed
        except Exception as e:
            if attempt == 2:
                raise e
            print(f"Error generating response: {e}")
            print("Retrying...")

    raise RuntimeError("Unreachable retry loop exit.")


def call_expert(
    action_context: ActionContext, description_of_expert: str, prompt: str
) -> str:
    """Consult an LLM persona described by description_of_expert with a focused prompt."""
    generate_response_fn = action_context.get("llm")
    if generate_response_fn is None:
        raise ValueError("ActionContext must provide an 'llm' callable.")

    return generate_response_fn(
        Prompt(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Act as the following expert and respond accordingly: "
                        f"{description_of_expert}"
                    ),
                },
                {"role": "user", "content": prompt},
            ]
        )
    )
