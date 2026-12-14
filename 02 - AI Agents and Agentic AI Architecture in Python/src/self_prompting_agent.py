"""Course 2: Self-Prompting & Balancing Flexibility and Reliability in Data Extraction."""

import argparse
import json
import os
from typing import Any, Callable, Dict, List, Optional

import jsonschema

from game.core import (
    ActionContext,
    Agent,
    AgentFunctionCallingActionLanguage,
    Environment,
    Goal,
    Memory,
    Prompt,
)
from game.llm import generate_response
from game.tools import PythonActionRegistry, register_tool

SAMPLE_INVOICES: Dict[str, str] = {
    "vendor_email_invoice.txt": """Subject: Invoice INV-2026-0419 from Northstar Cloud Hosting
From: billing@northstarcloud.example
Date: April 19, 2026

Hi Accounts Payable Team,

Please find our monthly infrastructure invoice below:
Invoice #: INV-2026-0419
Issue Date: 2026-04-19
Vendor: Northstar Cloud Hosting LLC (Tax ID: 84-2910442)
Address: 420 Terry Ave N, Seattle, WA 98109

Charges:
- Managed Kubernetes Cluster (2 nodes x $450.00) = $900.00
- Object Storage 5TB (5 x $25.00) = $125.00
- Dedicated Support Plan = $175.00

Total Amount Due: $1,200.00 USD
Payment Terms: Net 30
""",
    "ocr_scanned_invoice.txt": """ACME OFFICE SUPPLIES INC.
770 Market St, San Francisco CA 94102 | VAT/TAX ID: 91-5520193
----------------------------------------------------------
DOCUMENT: INVOICE        REF: ACME-8831
INVOICE DATE: 2026-04-21
----------------------------------------------------------
DESCRIPTION                  QTY    UNIT PRICE      TOTAL
Ergonomic Desk Chair           4        220.00     880.00
Standing Desk Converter        2        160.00     320.00
Shipping & Handling            1         45.00      45.00
----------------------------------------------------------
TOTAL DUE (USD):                                 1,245.00
""",
}

SAMPLE_MEETING_EMAIL = """Hi team,
Let's sync on Q2 vendor onboarding next Wednesday, April 29, 2026 from 10:00 AM to 10:45 AM CT
in Conference Room B (or Zoom link: https://example.zoom.us/j/5551234).
Attendees: Maya Patel, Jordan Lee, Alex Rivera.
Agenda: Review AP automation rollout and approval thresholds.
"""

_DEFAULT_ACCOUNTING_DB: List[Dict[str, Any]] = []


def _extract_json_text(raw_response: str) -> str:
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


@register_tool(tags=["extraction", "general"])
def prompt_llm_for_json(
    action_context: ActionContext, schema: dict, prompt: str
) -> dict:
    """Have the LLM generate JSON in response to a prompt.

    Always use this tool when you need structured data out of the LLM.
    This function takes a JSON schema that specifies the structure of the
    expected JSON response.

    Args:
        schema: JSON schema defining the expected structure
        prompt: The prompt to send to the LLM

    Returns:
        A dictionary matching the provided schema with extracted information
    """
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
            cleaned = _extract_json_text(response)
            parsed = json.loads(cleaned)
            jsonschema.validate(instance=parsed, schema=schema)
            return parsed
        except Exception as e:
            if attempt == 2:
                raise e
            print(f"Error generating response: {e}")
            print("Retrying...")

    raise RuntimeError("Unreachable retry loop exit.")


@register_tool(tags=["document_processing", "invoices"])
def extract_invoice_data(action_context: ActionContext, document_text: str) -> dict:
    """Extract standardized invoice data from document text.

    This tool enforces a consistent schema for invoice data extraction across
    all documents.

    Args:
        document_text: The text content of the invoice to process

    Returns:
        A dictionary containing extracted invoice data in a standardized format
    """
    invoice_schema = {
        "type": "object",
        "required": ["invoice_number", "date", "amount"],
        "properties": {
            "invoice_number": {"type": "string"},
            "date": {"type": "string", "format": "date"},
            "amount": {
                "type": "object",
                "properties": {
                    "value": {"type": "number"},
                    "currency": {"type": "string"},
                },
                "required": ["value", "currency"],
            },
            "vendor": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "tax_id": {"type": "string"},
                    "address": {"type": "string"},
                },
                "required": ["name"],
            },
            "line_items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "description": {"type": "string"},
                        "quantity": {"type": "number"},
                        "unit_price": {"type": "number"},
                        "total": {"type": "number"},
                    },
                    "required": ["description", "total"],
                },
            },
        },
    }

    extraction_prompt = f"""
    Extract invoice information from the following document text.
    Focus on identifying:
    - Invoice number (usually labeled as 'Invoice #', 'Reference', etc.)
    - Date (any dates labeled as 'Invoice Date', 'Issue Date', etc.)
    - Amount (total amount due, including currency)
    - Vendor information (company name, tax ID if present, address)
    - Line items (individual charges and their details)

    Document text:
    {document_text}
    """

    return prompt_llm_for_json(
        action_context=action_context,
        schema=invoice_schema,
        prompt=extraction_prompt,
    )


@register_tool(tags=["document_processing", "invoices"])
def list_pending_invoices() -> List[str]:
    """List pending invoice document IDs awaiting accounts payable processing."""
    return sorted(SAMPLE_INVOICES.keys())


@register_tool(tags=["document_processing", "invoices"])
def read_invoice_document(document_id: str) -> str:
    """Read the raw text content of a pending invoice document by ID."""
    if document_id in SAMPLE_INVOICES:
        return SAMPLE_INVOICES[document_id]
    raise FileNotFoundError(f"Unknown invoice document: {document_id}")


@register_tool(tags=["document_processing", "invoices"])
def save_invoice_record(action_context: ActionContext, invoice_data: dict) -> dict:
    """Insert a structured invoice record into the accounting database ledger."""
    ledger = action_context.get("accounting_db")
    if ledger is None:
        ledger = _DEFAULT_ACCOUNTING_DB

    record = {
        "record_id": len(ledger) + 1,
        "invoice_number": invoice_data.get("invoice_number"),
        "date": invoice_data.get("date"),
        "amount": invoice_data.get("amount"),
        "vendor": invoice_data.get("vendor", {}).get("name"),
        "line_item_count": len(invoice_data.get("line_items", [])),
    }
    ledger.append(invoice_data)
    return {"status": "inserted", "record": record}


@register_tool(tags=["system"], terminal=True)
def terminate(message: str = "") -> str:
    """Terminate the agent loop and return a final summary message."""
    return message


def build_accounts_payable_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
    include_general_extractor: bool = True,
) -> Agent:
    """Build a hybrid Accounts Payable GAME Agent with specialized and optional general tools."""
    tags = ["document_processing", "system"]
    if include_general_extractor:
        tags.append("general")

    goals = [
        Goal(
            priority=1,
            name="Accounts Payable Automation",
            description=(
                "Process all pending invoices: list documents, read each document, "
                "extract standardized invoice data with extract_invoice_data, save each "
                "record with save_invoice_record, and call terminate with a summary. "
                "Use prompt_llm_for_json only for non-invoice ad-hoc extraction."
            ),
        )
    ]

    registry = PythonActionRegistry(tags=tags)
    return Agent(
        goals=goals,
        agent_language=AgentFunctionCallingActionLanguage(),
        action_registry=registry,
        generate_response=generate_response_fn,
        environment=Environment(),
    )


def _make_demo_general_responder() -> Callable[[Prompt], str]:
    """Return a responder that fails once on malformed JSON, then succeeds."""
    state = {"calls": 0}

    def responder(prompt: Prompt) -> str:
        state["calls"] += 1
        user_text = prompt.messages[-1]["content"]

        if "sync on Q2 vendor onboarding" in user_text:
            payload = {
                "title": "Q2 Vendor Onboarding Sync",
                "date": "2026-04-29",
                "start_time": "10:00 AM CT",
                "end_time": "10:45 AM CT",
                "location": "Conference Room B / Zoom",
                "attendees": ["Maya Patel", "Jordan Lee", "Alex Rivera"],
            }
            return f"```json\n{json.dumps(payload, indent=2)}\n```"

        if state["calls"] == 1:
            return "```json\n{invalid_json_missing_quotes: 123\n```"

        payload = {
            "invoice_number": "INV-2026-0419",
            "date": "2026-04-19",
            "amount": 1200.00,
            "line_items": [
                {
                    "description": "Managed Kubernetes Cluster",
                    "quantity": 2,
                    "unit_price": 450.0,
                },
                {
                    "description": "Object Storage 5TB",
                    "quantity": 5,
                    "unit_price": 25.0,
                },
                {
                    "description": "Dedicated Support Plan",
                    "quantity": 1,
                    "unit_price": 175.0,
                },
            ],
        }
        return f"```json\n{json.dumps(payload, indent=2)}\n```"

    return responder


def _extract_demo_invoice_payload(prompt_text: str) -> Dict[str, Any]:
    """Produce deterministic structured invoice data for demo documents."""
    if "INV-2026-0419" in prompt_text:
        return {
            "invoice_number": "INV-2026-0419",
            "date": "2026-04-19",
            "amount": {"value": 1200.0, "currency": "USD"},
            "vendor": {
                "name": "Northstar Cloud Hosting LLC",
                "tax_id": "84-2910442",
                "address": "420 Terry Ave N, Seattle, WA 98109",
            },
            "line_items": [
                {
                    "description": "Managed Kubernetes Cluster",
                    "quantity": 2,
                    "unit_price": 450.0,
                    "total": 900.0,
                },
                {
                    "description": "Object Storage 5TB",
                    "quantity": 5,
                    "unit_price": 25.0,
                    "total": 125.0,
                },
                {
                    "description": "Dedicated Support Plan",
                    "quantity": 1,
                    "unit_price": 175.0,
                    "total": 175.0,
                },
            ],
        }

    return {
        "invoice_number": "ACME-8831",
        "date": "2026-04-21",
        "amount": {"value": 1245.0, "currency": "USD"},
        "vendor": {
            "name": "ACME Office Supplies Inc.",
            "tax_id": "91-5520193",
            "address": "770 Market St, San Francisco CA 94102",
        },
        "line_items": [
            {
                "description": "Ergonomic Desk Chair",
                "quantity": 4,
                "unit_price": 220.0,
                "total": 880.0,
            },
            {
                "description": "Standing Desk Converter",
                "quantity": 2,
                "unit_price": 160.0,
                "total": 320.0,
            },
            {
                "description": "Shipping & Handling",
                "quantity": 1,
                "unit_price": 45.0,
                "total": 45.0,
            },
        ],
    }


def _make_demo_ap_agent_responder() -> Callable[[Prompt], str]:
    """Return a responder handling both tool calls (prompt.tools) and self-prompting."""
    state = {"step": 0, "pending": [], "last_extracted": None}

    def responder(prompt: Prompt) -> str:
        # Self-prompting calls from prompt_llm_for_json pass Prompt(messages=[...]) with no tools.
        if not prompt.tools:
            payload = _extract_demo_invoice_payload(prompt.messages[-1]["content"])
            return f"```json\n{json.dumps(payload, indent=2)}\n```"

        step = state["step"]
        state["step"] += 1

        if step == 0:
            return json.dumps({"tool": "list_pending_invoices", "args": {}})

        last_obs = json.loads(prompt.messages[-1]["content"])
        if step == 1:
            state["pending"] = list(last_obs.get("result", []))
            return json.dumps(
                {
                    "tool": "read_invoice_document",
                    "args": {"document_id": state["pending"][0]},
                }
            )
        if step == 2:
            return json.dumps(
                {
                    "tool": "extract_invoice_data",
                    "args": {"document_text": last_obs["result"]},
                }
            )
        if step == 3:
            state["last_extracted"] = last_obs["result"]
            return json.dumps(
                {
                    "tool": "save_invoice_record",
                    "args": {"invoice_data": state["last_extracted"]},
                }
            )
        if step == 4:
            return json.dumps(
                {
                    "tool": "read_invoice_document",
                    "args": {"document_id": state["pending"][1]},
                }
            )
        if step == 5:
            return json.dumps(
                {
                    "tool": "extract_invoice_data",
                    "args": {"document_text": last_obs["result"]},
                }
            )
        if step == 6:
            state["last_extracted"] = last_obs["result"]
            return json.dumps(
                {
                    "tool": "save_invoice_record",
                    "args": {"invoice_data": state["last_extracted"]},
                }
            )

        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": (
                        f"Processed and saved {len(state['pending'])} vendor invoices."
                    )
                },
            }
        )

    return responder


def run_demo() -> List[Dict[str, Any]]:
    """Run all offline Course 2 Task 1 demonstrations."""
    print("=== 1. General-Purpose Self-Prompting + Retry Resilience ===")
    general_context = ActionContext({"llm": _make_demo_general_responder()})

    simple_invoice_schema = {
        "type": "object",
        "required": ["invoice_number", "date", "amount"],
        "properties": {
            "invoice_number": {"type": "string"},
            "date": {"type": "string"},
            "amount": {"type": "number"},
            "line_items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "description": {"type": "string"},
                        "quantity": {"type": "number"},
                        "unit_price": {"type": "number"},
                    },
                },
            },
        },
    }
    extracted_simple = prompt_llm_for_json(
        action_context=general_context,
        schema=simple_invoice_schema,
        prompt=f"Extract invoice details from:\n{SAMPLE_INVOICES['vendor_email_invoice.txt']}",
    )
    print("Extracted invoice (after retry):")
    print(json.dumps(extracted_simple, indent=2))

    meeting_schema = {
        "type": "object",
        "required": ["title", "date", "attendees"],
        "properties": {
            "title": {"type": "string"},
            "date": {"type": "string"},
            "start_time": {"type": "string"},
            "end_time": {"type": "string"},
            "location": {"type": "string"},
            "attendees": {"type": "array", "items": {"type": "string"}},
        },
    }
    extracted_meeting = prompt_llm_for_json(
        action_context=general_context,
        schema=meeting_schema,
        prompt=f"Extract meeting details:\n{SAMPLE_MEETING_EMAIL}",
    )
    print("\nExtracted meeting details (flexible schema reuse):")
    print(json.dumps(extracted_meeting, indent=2))

    print("\n=== 2. Specialized Invoice Extraction (Fixed Schema) ===")
    specialized_context = ActionContext(
        {
            "llm": lambda prompt: (
                f"```json\n{json.dumps(_extract_demo_invoice_payload(prompt.messages[-1]['content']))}\n```"
            )
        }
    )
    for doc_id, doc_text in SAMPLE_INVOICES.items():
        standardized = extract_invoice_data(
            action_context=specialized_context,
            document_text=doc_text,
        )
        print(f"- {doc_id}:")
        print(json.dumps(standardized, indent=2))

    print("\n=== 3. Hybrid Accounts Payable GAME Agent Loop ===")
    accounting_db: List[Dict[str, Any]] = []
    agent = build_accounts_payable_agent(_make_demo_ap_agent_responder())

    print("Exposed tool schemas (action_context hidden from LLM):")
    for action in agent.actions.get_actions():
        param_names = list(action.parameters.get("properties", {}).keys())
        print(f"- {action.name}: params={param_names}")

    ap_context = ActionContext({"accounting_db": accounting_db})
    memory = agent.run(
        "Process all pending vendor invoices and insert them into the accounting database.",
        max_iterations=15,
        action_context=ap_context,
    )
    print(f"\nAccounting DB records stored: {len(accounting_db)}")
    print(f"Memory items recorded: {len(memory.get_memories())}")
    return accounting_db


def main() -> None:
    """Run offline demo or live LiteLLM self-prompting extraction."""
    parser = argparse.ArgumentParser(
        description="Course 2 Task 1: Self-Prompting & Structured Extraction"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run offline demonstrations of general, specialized, and agent extraction.",
    )
    parser.add_argument(
        "--invoice-file",
        type=str,
        default=None,
        help="Path to an invoice text file to extract using extract_invoice_data (live LLM).",
    )
    parser.add_argument(
        "--general",
        action="store_true",
        help="Use prompt_llm_for_json to extract meeting details from sample email (live LLM).",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    context = ActionContext({"llm": generate_response})

    if args.invoice_file:
        if not os.path.isfile(args.invoice_file):
            raise FileNotFoundError(f"Invoice file not found: {args.invoice_file}")
        with open(args.invoice_file, "r", encoding="utf-8") as f:
            text = f.read()
        result = extract_invoice_data(action_context=context, document_text=text)
        print(json.dumps(result, indent=2))
        return

    if args.general:
        meeting_schema = {
            "type": "object",
            "required": ["title", "date", "attendees"],
            "properties": {
                "title": {"type": "string"},
                "date": {"type": "string"},
                "start_time": {"type": "string"},
                "end_time": {"type": "string"},
                "location": {"type": "string"},
                "attendees": {"type": "array", "items": {"type": "string"}},
            },
        }
        result = prompt_llm_for_json(
            action_context=context,
            schema=meeting_schema,
            prompt=f"Extract meeting details from this email:\n{SAMPLE_MEETING_EMAIL}",
        )
        print(json.dumps(result, indent=2))
        return

    accounting_db: List[Dict[str, Any]] = []
    agent = build_accounts_payable_agent(generate_response)
    ap_context = ActionContext({"llm": generate_response, "accounting_db": accounting_db})
    memory = agent.run(
        "List pending invoices, read each one, extract standardized invoice data, "
        "save each record to the accounting database, and terminate with a summary.",
        max_iterations=20,
        action_context=ap_context,
    )
    print("\n=== Saved Accounting Records ===")
    print(json.dumps(accounting_db, indent=2))
    print(f"\nCompleted in {len(memory.get_memories())} memory entries.")


if __name__ == "__main__":
    main()
