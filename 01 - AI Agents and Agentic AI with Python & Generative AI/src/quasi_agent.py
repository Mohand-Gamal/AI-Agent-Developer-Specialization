"""Starter template for Course 1 Practice Exercise: Building a Quasi-Agent."""

import os
from pathlib import Path

from dotenv import find_dotenv, load_dotenv
from litellm import completion
from typing import List, Dict

load_dotenv(find_dotenv())
MODEL = os.getenv("LLM_MODEL", "gemini/gemini-3.5-flash-lite")

def generate_response(messages: List[Dict]) -> str:
    """Call LLM to get response"""
    response = completion(
        model=MODEL,
        messages=messages,
        max_tokens=4096
    )
    return response.choices[0].message.content

def parse_code_and_commentary(response: str) -> tuple[str, str]:
    """Separate Python code from any surrounding LLM commentary."""
    code = ""
    commentary = ""
    in_code = False
    for line in response.split("\n"):
        if line.strip().startswith("```"):
            in_code = not in_code
        elif in_code:
            code += line + "\n"
        else:
            commentary += line + "\n"
    return code.strip(), commentary.strip()

what_function = input("What function do you want to create?")

messages = [
    {"role": "system", "content": "You are an expert Python programmer. You write clean, efficient, and well-documented Python functions."},
    {"role": "user", "content": what_function},
]

response = generate_response(messages)
code, commentary = parse_code_and_commentary(response)
print("\n--- Step 1: Basic Function ---")
print(code or response)

messages.append({"role": "assistant", "content": code or response})
messages.append({"role": "user", "content": "Now, add comprehensive documentation including Function description, Parameter descriptions, Return value description, Example usage and Edge cases"})

response = generate_response(messages)
code, commentary = parse_code_and_commentary(response)
print("\n--- Step 2: Documented Function ---")
print(code or response)

messages.append({"role": "assistant", "content": code or response})
messages.append({"role": "user", "content": "Now, return the documented function together with test cases using Python's unittest framework (including `if __name__ == '__main__': unittest.main()`). Tests should cover: Basic functionality, Edge cases, Error cases and Various input scenarios"})

response = generate_response(messages)
code, commentary = parse_code_and_commentary(response)
print("\n--- Step 3: Function + Unit Tests ---")
print(code or response)

output_path = Path(__file__).parent / "generated_function.py"
output_path.write_text((code or response) + "\n", encoding="utf-8")
print(f"\nSaved final version to: {output_path}")