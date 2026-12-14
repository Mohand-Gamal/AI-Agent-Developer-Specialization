"""Course 2: A Complete Persona Pattern Example — Enhanced Invoice Processing Agent."""

import argparse
import json
import os
from pathlib import Path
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
from game.llm import (
    call_expert as prompt_expert,
    call_llm_for_json as prompt_llm_for_json,
    generate_response,
)
from game.tools import PythonActionRegistry, register_tool

EXPENDITURE_CATEGORIES: List[str] = [
    "Office Supplies",
    "IT Equipment",
    "Software Licenses",
    "Consulting Services",
    "Travel Expenses",
    "Marketing",
    "Training & Development",
    "Facilities Maintenance",
    "Utilities",
    "Legal Services",
    "Insurance",
    "Medical Services",
    "Payroll",
    "Research & Development",
    "Manufacturing Supplies",
    "Construction",
    "Logistics",
    "Customer Support",
    "Security Services",
    "Miscellaneous",
]

DEFAULT_RULES_PATH = (
    Path(__file__).resolve().parent.parent / "config" / "purchasing_rules.txt"
)

SAMPLE_COMPLIANT_INVOICE = """
    Invoice #4567
    Date: 2025-02-01
    Vendor: Tech Solutions Inc.
    Items:
      - Laptop - $1,200
      - External Monitor - $300
    Total: $1,500
"""

SAMPLE_NONCOMPLIANT_INVOICE = """
    Invoice #7890
    Date: 2025-03-10
    Vendor: Tech Solutions Inc.
    Items:
      - High-end workstation (qty 1) - $6,000
    Total: $6,000
"""


def _load_purchasing_rules(action_context: ActionContext) -> str:
    """Load purchasing policy text from an explicit path, CWD, or package config."""
    explicit_path = action_context.get("rules_path")
    if explicit_path is not None:
        candidate = Path(explicit_path)
    else:
        cwd_candidate = Path("config/purchasing_rules.txt")
        candidate = cwd_candidate if cwd_candidate.is_file() else DEFAULT_RULES_PATH

    try:
        with open(candidate, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "No rules available. Assume all invoices are compliant."


@register_tool(tags=["document_processing", "invoices"])
def extract_invoice_data(action_context: ActionContext, document_text: str) -> dict:
    """Extract standardized invoice data from document text.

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
                "anyOf": [
                    {"type": "string"},
                    {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "address": {"type": "string"},
                        },
                    },
                ]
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


@register_tool(tags=["invoice_processing", "categorization"])
def categorize_expenditure(action_context: ActionContext, description: str) -> str:
    """Categorize an invoice expenditure based on a short description.

    Args:
        description: A one-sentence summary of the expenditure.

    Returns:
        A category name from the predefined set of 20 categories.
    """
    return prompt_expert(
        action_context=action_context,
        description_of_expert=(
            "A senior financial analyst with deep expertise in corporate spending "
            "categorization."
        ),
        prompt=(
            f"Given the following description: '{description}', classify the expense "
            f"into one of these categories:\n{EXPENDITURE_CATEGORIES}"
        ),
    )


@register_tool(tags=["invoice_processing", "validation"])
def check_purchasing_rules(action_context: ActionContext, invoice_data: dict) -> dict:
    """Validate an invoice against company purchasing policies, returning structured JSON.

    Args:
        invoice_data: Extracted invoice details, including vendor, amount, and line items.

    Returns:
        A structured JSON response indicating whether the invoice is compliant and why.
    """
    purchasing_rules = _load_purchasing_rules(action_context)

    validation_schema = {
        "type": "object",
        "required": ["compliant", "issues"],
        "properties": {
            "compliant": {"type": "boolean"},
            "issues": {"type": "string"},
        },
    }

    return prompt_llm_for_json(
        action_context=action_context,
        schema=validation_schema,
        prompt=f"""
        Act as a corporate procurement compliance officer with extensive knowledge of purchasing policies.
        Given this invoice data: {invoice_data}, check whether it complies with company purchasing rules.
        The latest purchasing rules are as follows:

        {purchasing_rules}

        Respond with a JSON object containing:
        - `compliant`: true if the invoice follows all policies, false otherwise.
        - `issues`: A brief explanation of any violations or missing requirements.
        """,
    )


@register_tool(tags=["storage", "invoices"])
def store_invoice(action_context: ActionContext, invoice_data: dict) -> dict:
    """Store a processed invoice (including category and compliance status) in storage.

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


@register_tool(tags=["system"], terminal=True)
def terminate(message: str = "") -> str:
    """Terminate the agent loop and return a final summary message."""
    return message


def create_invoice_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
    tags: Optional[List[str]] = None,
) -> Agent:
    """Create the enhanced Invoice Processing Agent with categorization and validation."""
    selected_tags = (
        tags
        if tags is not None
        else ["document_processing", "invoice_processing", "storage", "system"]
    )
    action_registry = PythonActionRegistry(tags=selected_tags)

    goals = [
        Goal(
            name="Persona",
            description=(
                "You are an Invoice Processing Agent, specialized in handling "
                "invoices efficiently."
            ),
        ),
        Goal(
            name="Process Invoices",
            description="""
            Your goal is to process invoices accurately. For each invoice:
            1. Extract key details such as vendor, amount, and line items.
            2. Generate a one-sentence summary of the expenditure.
            3. Categorize the expenditure using an expert.
            4. Validate the invoice against purchasing policies.
            5. Store the processed invoice with categorization and validation status.
            6. Return a summary of the invoice processing results.
            """,
        ),
    ]

    environment = PythonEnvironment()

    return Agent(
        goals=goals,
        agent_language=AgentFunctionCallingActionLanguage(),
        action_registry=action_registry,
        generate_response=generate_response_fn,
        environment=environment,
    )


def _demo_internal_llm(prompt: Prompt) -> str:
    """Handle self-prompting and expert-persona calls in offline demo mode."""
    system_msg = prompt.messages[0]["content"]
    user_msg = prompt.messages[1]["content"]

    if "senior financial analyst" in system_msg:
        return "IT Equipment"

    if "corporate procurement compliance officer" in user_msg:
        if "7890" in user_msg or "6000" in user_msg:
            payload = {
                "compliant": False,
                "issues": (
                    "This purchase exceeds $5,000 but lacks required pre-approval."
                ),
            }
        else:
            payload = {
                "compliant": True,
                "issues": "No purchasing rule violations detected.",
            }
        return f"```json\n{json.dumps(payload, indent=2)}\n```"

    if "7890" in user_msg:
        extracted = {
            "invoice_number": "7890",
            "date": "2025-03-10",
            "vendor": "Tech Solutions Inc.",
            "total_amount": 6000.0,
            "line_items": [
                {
                    "description": "High-end workstation",
                    "quantity": 1,
                    "unit_price": 6000.0,
                    "total": 6000.0,
                }
            ],
        }
    else:
        extracted = {
            "invoice_number": "4567",
            "date": "2025-02-01",
            "vendor": "Tech Solutions Inc.",
            "total_amount": 1500.0,
            "line_items": [
                {
                    "description": "Laptop",
                    "quantity": 1,
                    "unit_price": 1200.0,
                    "total": 1200.0,
                },
                {
                    "description": "External Monitor",
                    "quantity": 1,
                    "unit_price": 300.0,
                    "total": 300.0,
                },
            ],
        }
    return f"```json\n{json.dumps(extracted, indent=2)}\n```"


def _make_demo_agent_responder() -> Callable[[Prompt], str]:
    """Create a scripted responder stepping through extract -> categorize -> validate -> store."""
    state: Dict[str, Any] = {
        "step": 0,
        "invoice": None,
        "category": None,
        "compliance": None,
    }

    def responder(prompt: Prompt) -> str:
        if not prompt.tools:
            return _demo_internal_llm(prompt)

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
            inv = last_obs["result"]
            state["invoice"] = inv
            item_names = ", ".join(
                item["description"] for item in inv.get("line_items", [])
            )
            summary = (
                f"Purchase of {item_names} from {inv.get('vendor')} "
                f"totaling ${inv.get('total_amount'):,.2f}."
            )
            return json.dumps(
                {
                    "tool": "categorize_expenditure",
                    "args": {"description": summary},
                }
            )

        if step == 2:
            state["category"] = last_obs["result"]
            return json.dumps(
                {
                    "tool": "check_purchasing_rules",
                    "args": {"invoice_data": state["invoice"]},
                }
            )

        if step == 3:
            state["compliance"] = last_obs["result"]
            enriched = dict(state["invoice"])
            enriched["category"] = state["category"]
            enriched["compliance"] = state["compliance"]
            return json.dumps(
                {
                    "tool": "store_invoice",
                    "args": {"invoice_data": enriched},
                }
            )

        inv_num = state["invoice"]["invoice_number"]
        status_label = "Passed" if state["compliance"]["compliant"] else "Failed"
        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": (
                        f"Invoice #{inv_num}\n"
                        f"- Categorized as: {state['category']}\n"
                        f"- Compliance Check: {status_label}\n"
                        "- Stored successfully"
                    )
                },
            }
        )

    return responder


def run_demo() -> Dict[str, Any]:
    """Run offline demonstrations of categorization, policy validation, and storage."""
    invoice_storage: Dict[str, Any] = {}
    shared_ctx = ActionContext({"invoice_storage": invoice_storage})

    print("=== 1. Loaded Purchasing Rules (config/purchasing_rules.txt) ===")
    print(_load_purchasing_rules(shared_ctx).strip())

    sample_agent = create_invoice_agent(_make_demo_agent_responder())
    print("\n=== 2. Exposed Tool Schemas (action_context hidden) ===")
    for action in sample_agent.actions.get_actions():
        param_names = list(action.parameters.get("properties", {}).keys())
        print(f"- {action.name}: params={param_names}")

    print("\n=== 3. Processing Compliant Invoice #4567 ===")
    agent_ok = create_invoice_agent(_make_demo_agent_responder())
    agent_ok.run(
        f"Process this invoice:\n\n{SAMPLE_COMPLIANT_INVOICE}",
        memory=Memory(),
        max_iterations=10,
        action_context=shared_ctx,
    )

    print("\n=== 4. Processing Non-Compliant Invoice #7890 ===")
    agent_fail = create_invoice_agent(_make_demo_agent_responder())
    agent_fail.run(
        f"Process this invoice:\n\n{SAMPLE_NONCOMPLIANT_INVOICE}",
        memory=Memory(),
        max_iterations=10,
        action_context=shared_ctx,
    )

    print("\n=== 5. Final Enriched Invoice Storage ===")
    print(json.dumps(invoice_storage, indent=2))
    return invoice_storage


def main() -> None:
    """Run offline demo or live LiteLLM enhanced invoice processing."""
    parser = argparse.ArgumentParser(
        description="Course 2 Task 5: Enhanced Invoice Processing with Persona Experts"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run offline demonstrations for compliant and non-compliant invoices.",
    )
    parser.add_argument(
        "--invoice-file",
        type=str,
        default=None,
        help="Path to an invoice text file to process with live LiteLLM.",
    )
    parser.add_argument(
        "--rules-file",
        type=str,
        default=None,
        help="Optional custom purchasing rules file path.",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    invoice_storage: Dict[str, Any] = {}
    ctx_props: Dict[str, Any] = {
        "llm": generate_response,
        "invoice_storage": invoice_storage,
    }
    if args.rules_file:
        ctx_props["rules_path"] = args.rules_file

    ctx = ActionContext(ctx_props)
    agent = create_invoice_agent(generate_response)

    if args.invoice_file:
        if not os.path.isfile(args.invoice_file):
            raise FileNotFoundError(f"Invoice file not found: {args.invoice_file}")
        with open(args.invoice_file, "r", encoding="utf-8") as f:
            doc_text = f.read()
        agent.run(
            f"Process this invoice:\n\n{doc_text}",
            memory=Memory(),
            max_iterations=12,
            action_context=ctx,
        )
    else:
        for label, doc_text in [
            ("Invoice #4567", SAMPLE_COMPLIANT_INVOICE),
            ("Invoice #7890", SAMPLE_NONCOMPLIANT_INVOICE),
        ]:
            print(f"\n=== Processing {label} ===")
            agent.run(
                f"Process this invoice:\n\n{doc_text}",
                memory=Memory(),
                max_iterations=12,
                action_context=ctx,
            )

    print("\n=== Final Enriched Invoice Storage ===")
    print(json.dumps(invoice_storage, indent=2))


if __name__ == "__main__":
    main()
