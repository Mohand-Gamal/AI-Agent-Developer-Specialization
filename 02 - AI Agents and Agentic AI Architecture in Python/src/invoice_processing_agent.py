"""Course 2: Complete Structured Invoice Processing & Horizontal Scaling Through Tools."""

import argparse
import json
import os
from typing import Any, Callable, Dict, List, Optional

from game.core import (
    ActionContext,
    Agent,
    AgentFunctionCallingActionLanguage,
    Goal,
    Memory,
    Prompt,
    PythonEnvironment,
)
from game.llm import call_llm_for_json as prompt_llm_for_json, generate_response
from game.tools import PythonActionRegistry, register_tool

INVOICE_ALPHA = """Subject: Invoice INV-1001 - Cloud Compute Services
From: billing@aurora-cloud.example

Invoice No.: INV-1001
Invoice Date: 2026-05-02
Vendor: Aurora Cloud Services Inc.
Address: 100 Congress Ave, Austin, TX 78701

Line Items:
1. GPU Compute Instances (10 hrs x $12.50) = $125.00
2. Managed PostgreSQL Database (1 x $75.00) = $75.00

Total Amount Due: $200.00
"""

INVOICE_BETA = """SUMMIT LOGISTICS GROUP
550 Peachtree St NE, Atlanta, GA 30308
----------------------------------------
DOCUMENT: INVOICE     REFERENCE: INV-2042
ISSUE DATE: 2026-05-04
----------------------------------------
ITEM                           QTY    UNIT     TOTAL
Freight Pallet Delivery          3   90.00    270.00
Cold-Chain Handling Fee          1   45.00     45.00
----------------------------------------
TOTAL AMOUNT:                                 315.00
"""

INVOICE_ALPHA_REVISED = """Subject: REVISED Invoice INV-1001 (Billing Adjustment)
From: billing@aurora-cloud.example

Invoice No.: INV-1001
Invoice Date: 2026-05-02
Vendor: Aurora Cloud Services Inc.
Address: 100 Congress Ave, Austin, TX 78701

Line Items:
1. GPU Compute Instances (10 hrs x $12.50) = $125.00
2. Managed PostgreSQL Database (1 x $75.00) = $75.00
3. SLA Credit Adjustment (1 x -$25.00) = -$25.00

Updated Total Amount Due: $175.00
"""


@register_tool(tags=["document_processing", "invoices"])
def extract_invoice_data(action_context: ActionContext, document_text: str) -> dict:
    """Extract standardized invoice data from document text.

    This tool ensures consistent extraction of invoice information by using a fixed schema
    and specialized prompting for invoice understanding. It will identify key fields like
    invoice numbers, dates, amounts, and line items from any invoice format.

    Args:
        document_text: The text content of the invoice to process

    Returns:
        A dictionary containing the extracted invoice data in a standardized format
    """
    invoice_schema = {
        "type": "object",
        "required": ["invoice_number", "date", "total_amount"],
        "properties": {
            "invoice_number": {"type": "string"},
            "date": {"type": "string"},
            "total_amount": {"type": "number"},
            "vendor": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "address": {"type": "string"},
                },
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
                },
            },
        },
    }

    extraction_prompt = f"""
            You are an expert invoice analyzer. Extract invoice information accurately and
            thoroughly. Pay special attention to:
            - Invoice numbers (look for 'Invoice #', 'No.', 'Reference', etc.)
            - Dates (focus on invoice date or issue date)
            - Amounts (ensure you capture the total amount correctly)
            - Line items (capture all individual charges)

            Stop and think step by step. Then, extract the invoice data from:

            <invoice>
            {document_text}
            </invoice>
    """

    return prompt_llm_for_json(
        action_context=action_context,
        schema=invoice_schema,
        prompt=extraction_prompt,
    )


@register_tool(tags=["storage", "invoices"])
def store_invoice(action_context: ActionContext, invoice_data: dict) -> dict:
    """Store an invoice in our invoice database.

    If an invoice with the same number already exists, it will be updated.

    Args:
        invoice_data: The processed invoice data to store

    Returns:
        A dictionary containing the storage result and invoice number
    """
    storage = action_context.get("invoice_storage")
    if storage is None:
        storage = {}
        action_context.properties["invoice_storage"] = storage

    invoice_number = invoice_data.get("invoice_number")
    if not invoice_number:
        raise ValueError("Invoice data must contain an invoice number")

    existed = invoice_number in storage
    storage[invoice_number] = invoice_data

    return {
        "status": "success",
        "message": f"Stored invoice {invoice_number}",
        "invoice_number": invoice_number,
        "updated": existed,
    }


@register_tool(tags=["reporting", "invoices"])
def get_stored_invoice(action_context: ActionContext, invoice_number: str) -> dict:
    """Retrieve a previously stored invoice from the invoice database by number."""
    storage = action_context.get("invoice_storage") or {}
    if invoice_number not in storage:
        raise KeyError(f"Invoice {invoice_number} not found in storage")
    return storage[invoice_number]


@register_tool(tags=["reporting", "invoices"])
def summarize_stored_invoices(action_context: ActionContext) -> dict:
    """Summarize all invoices currently persisted in the invoice database."""
    storage = action_context.get("invoice_storage") or {}
    invoice_numbers = sorted(storage.keys())
    combined_total = sum(
        float(storage[num].get("total_amount", 0.0)) for num in invoice_numbers
    )
    return {
        "invoice_count": len(invoice_numbers),
        "invoice_numbers": invoice_numbers,
        "combined_total_amount": round(combined_total, 2),
    }


@register_tool(tags=["system"], terminal=True)
def terminate(message: str = "") -> str:
    """Terminate the agent loop and return a final summary message."""
    return message


def create_invoice_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
    tags: Optional[List[str]] = None,
) -> Agent:
    """Build an Invoice Processing Agent composed from tagged tools."""
    selected_tags = (
        tags if tags is not None else ["document_processing", "storage", "system"]
    )
    action_registry = PythonActionRegistry(tags=selected_tags)
    environment = PythonEnvironment()

    goals = [
        Goal(
            name="Persona",
            description=(
                "You are an Invoice Processing Agent, specialized in handling and "
                "storing invoice data."
            ),
        ),
        Goal(
            name="Process Invoices",
            description="""
            Your goal is to process invoices by extracting their data and storing it properly.
            For each invoice:
            1. Extract all important information including numbers, dates, amounts, and line items
            2. Store the extracted data indexed by invoice number
            3. Provide confirmation of successful processing
            4. Handle any errors appropriately
            """,
        ),
    ]

    return Agent(
        goals=goals,
        agent_language=AgentFunctionCallingActionLanguage(),
        action_registry=action_registry,
        generate_response=generate_response_fn,
        environment=environment,
    )


def _demo_extract_payload(prompt_text: str) -> Dict[str, Any]:
    """Return deterministic structured invoice JSON for offline demo invoices."""
    if "INV-2042" in prompt_text:
        return {
            "invoice_number": "INV-2042",
            "date": "2026-05-04",
            "total_amount": 315.0,
            "vendor": {
                "name": "Summit Logistics Group",
                "address": "550 Peachtree St NE, Atlanta, GA 30308",
            },
            "line_items": [
                {
                    "description": "Freight Pallet Delivery",
                    "quantity": 3,
                    "unit_price": 90.0,
                    "total": 270.0,
                },
                {
                    "description": "Cold-Chain Handling Fee",
                    "quantity": 1,
                    "unit_price": 45.0,
                    "total": 45.0,
                },
            ],
        }

    if "SLA Credit Adjustment" in prompt_text:
        return {
            "invoice_number": "INV-1001",
            "date": "2026-05-02",
            "total_amount": 175.0,
            "vendor": {
                "name": "Aurora Cloud Services Inc.",
                "address": "100 Congress Ave, Austin, TX 78701",
            },
            "line_items": [
                {
                    "description": "GPU Compute Instances",
                    "quantity": 10,
                    "unit_price": 12.5,
                    "total": 125.0,
                },
                {
                    "description": "Managed PostgreSQL Database",
                    "quantity": 1,
                    "unit_price": 75.0,
                    "total": 75.0,
                },
                {
                    "description": "SLA Credit Adjustment",
                    "quantity": 1,
                    "unit_price": -25.0,
                    "total": -25.0,
                },
            ],
        }

    return {
        "invoice_number": "INV-1001",
        "date": "2026-05-02",
        "total_amount": 200.0,
        "vendor": {
            "name": "Aurora Cloud Services Inc.",
            "address": "100 Congress Ave, Austin, TX 78701",
        },
        "line_items": [
            {
                "description": "GPU Compute Instances",
                "quantity": 10,
                "unit_price": 12.5,
                "total": 125.0,
            },
            {
                "description": "Managed PostgreSQL Database",
                "quantity": 1,
                "unit_price": 75.0,
                "total": 75.0,
            },
        ],
    }


def _make_demo_invoice_responder() -> Callable[[Prompt], str]:
    """Create a deterministic responder for single-invoice processing runs."""
    state = {"step": 0}

    def responder(prompt: Prompt) -> str:
        # Handle internal self-prompting calls from extract_invoice_data
        if not prompt.tools:
            payload = _demo_extract_payload(prompt.messages[-1]["content"])
            return f"```json\n{json.dumps(payload, indent=2)}\n```"

        step = state["step"]
        state["step"] += 1

        if step == 0:
            raw_task = prompt.messages[1]["content"]
            return json.dumps(
                {
                    "tool": "extract_invoice_data",
                    "args": {"document_text": raw_task},
                }
            )

        last_obs = json.loads(prompt.messages[-1]["content"])
        if step == 1:
            return json.dumps(
                {
                    "tool": "store_invoice",
                    "args": {"invoice_data": last_obs["result"]},
                }
            )

        store_result = last_obs["result"]
        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": (
                        f"{store_result['message']} (updated={store_result['updated']})."
                    )
                },
            }
        )

    return responder


def _make_demo_reporting_responder() -> Callable[[Prompt], str]:
    """Create a deterministic responder exercising reporting tools added via scaling."""
    state = {"step": 0}

    def responder(prompt: Prompt) -> str:
        if not prompt.tools:
            payload = _demo_extract_payload(prompt.messages[-1]["content"])
            return f"```json\n{json.dumps(payload, indent=2)}\n```"

        step = state["step"]
        state["step"] += 1

        if step == 0:
            return json.dumps({"tool": "summarize_stored_invoices", "args": {}})
        if step == 1:
            return json.dumps(
                {"tool": "get_stored_invoice", "args": {"invoice_number": "INV-1001"}}
            )

        last_obs = json.loads(prompt.messages[-1]["content"])
        inv = last_obs["result"]
        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": (
                        f"Verified stored invoice {inv['invoice_number']} "
                        f"with updated total_amount=${inv['total_amount']:.2f}."
                    )
                },
            }
        )

    return responder


def run_demo() -> Dict[str, Any]:
    """Run offline demonstrations of structured extraction, persistence, and scaling."""
    invoice_storage: Dict[str, Any] = {}
    shared_context = ActionContext({"invoice_storage": invoice_storage})

    print("=== 1. Cross-Run Persistence & Upsert with Core Invoice Agent ===")
    for run_label, invoice_text in [
        ("Run 1 (Store INV-1001)", INVOICE_ALPHA),
        ("Run 2 (Store INV-2042)", INVOICE_BETA),
        ("Run 3 (Update INV-1001)", INVOICE_ALPHA_REVISED),
    ]:
        print(f"\n--- {run_label} ---")
        core_agent = create_invoice_agent(_make_demo_invoice_responder())
        core_agent.run(
            f"Process and store the following invoice:\n{invoice_text}",
            memory=Memory(),
            max_iterations=8,
            action_context=shared_context,
        )

    print("\nPersisted invoice_storage keys:", sorted(invoice_storage.keys()))
    print(
        "INV-1001 updated total_amount:",
        invoice_storage["INV-1001"]["total_amount"],
    )

    print("\n=== 2. Horizontal Scaling via Tool Composition (Unchanged Goals) ===")
    core_agent = create_invoice_agent(_make_demo_invoice_responder())
    extended_agent = create_invoice_agent(
        _make_demo_reporting_responder(),
        tags=["document_processing", "storage", "reporting", "system"],
    )
    print("Core agent tools    :", [a.name for a in core_agent.actions.get_actions()])
    print("Extended agent tools:", [a.name for a in extended_agent.actions.get_actions()])
    print("Goals identical     :", core_agent.goals == extended_agent.goals)

    extended_agent.run(
        "Summarize all stored invoices and verify INV-1001.",
        memory=Memory(),
        max_iterations=8,
        action_context=shared_context,
    )

    print("\n=== Final Persisted Invoice Database ===")
    print(json.dumps(invoice_storage, indent=2))
    return invoice_storage


def main() -> None:
    """Run offline demo or live LiteLLM invoice processing."""
    parser = argparse.ArgumentParser(
        description="Course 2 Task 2: Complete Invoice Processing & Horizontal Scaling"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run offline demonstrations of cross-run storage and horizontal scaling.",
    )
    parser.add_argument(
        "--invoice-file",
        type=str,
        default=None,
        help="Path to an invoice text file to process with create_invoice_agent() (live LLM).",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    invoice_storage: Dict[str, Any] = {}
    context = ActionContext(
        {"llm": generate_response, "invoice_storage": invoice_storage}
    )
    agent = create_invoice_agent(generate_response)

    if args.invoice_file:
        if not os.path.isfile(args.invoice_file):
            raise FileNotFoundError(f"Invoice file not found: {args.invoice_file}")
        with open(args.invoice_file, "r", encoding="utf-8") as f:
            doc_text = f.read()
        agent.run(
            f"Extract and store this invoice:\n{doc_text}",
            max_iterations=10,
            action_context=context,
        )
    else:
        for label, doc_text in [
            ("INVOICE_ALPHA", INVOICE_ALPHA),
            ("INVOICE_BETA", INVOICE_BETA),
        ]:
            print(f"\n=== Processing {label} ===")
            agent.run(
                f"Extract and store this invoice:\n{doc_text}",
                memory=Memory(),
                max_iterations=10,
                action_context=context,
            )

    print("\n=== Persisted Invoice Storage ===")
    print(json.dumps(invoice_storage, indent=2))


if __name__ == "__main__":
    main()
