# Quasi-Agent Documentation

This module provides a multi-step interactive script (`quasi_agent.py`) for generating, documenting, and testing Python functions via an LLM using LiteLLM.

## Overview

The script guides the user through three distinct refinement steps:
1. **Basic Function Generation**: Generates the requested function implementation.
2. **Comprehensive Documentation**: Adds detailed descriptions, parameters, return values, examples, and edge cases.
3. **Unit Testing**: Combines the documented function with a `unittest` test suite and saves it to `src/generated_function.py`.

## Functions

### `generate_response(messages: List[Dict]) -> str`
Calls the LLM completion API using LiteLLM and returns the response content.

### `parse_code_and_commentary(response: str) -> tuple[str, str]`
Separates fenced Python code blocks from surrounding LLM text/commentary.

## Output
The final generated script is automatically written to `src/generated_function.py`.
