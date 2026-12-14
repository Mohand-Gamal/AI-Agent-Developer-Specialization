"""Course 2: The Document-as-Implementation Pattern."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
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
from game.llm import call_llm_for_json, generate_response
from game.tools import PythonActionRegistry, register_tool

DEFAULT_CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"

SAMPLE_TECH_SOLUTIONS_INVOICE: Dict[str, Any] = {
    "invoice_number": "INV-8801",
    "date": "2026-05-10",
    "vendor": "Tech Solutions Inc.",
    "category": "IT Equipment",
    "total_amount": 6000.0,
    "pre_approved": False,
    "line_items": [{"description": "Enterprise Rack Server", "quantity": 1, "total": 6000.0}],
}

SAMPLE_MULTI_VIOLATION_INVOICE: Dict[str, Any] = {
    "invoice_number": "INV-9042",
    "date": "2026-05-12",
    "vendor": "ShadowTech Gadgets",
    "category": "IT Equipment",
    "total_amount": 6000.0,
    "pre_approved": False,
    "line_items": [
        {"description": "Custom GPU Workstation", "quantity": 1, "total": 6000.0}
    ],
}


def _resolve_config_dir(action_context: Optional[ActionContext] = None) -> Path:
    """Resolve the policy config directory from ActionContext, CWD, or package config."""
    if action_context is not None:
        explicit_dir = action_context.get("config_dir")
        if explicit_dir is not None:
            return Path(explicit_dir)

    cwd_config = Path("config")
    if (cwd_config / "purchasing_rules.txt").is_file():
        return cwd_config
    return DEFAULT_CONFIG_DIR


def load_policy_document(
    name: str, config_dir: Optional[Path] = None
) -> Dict[str, Any]:
    """Load a human-readable policy document along with its version and SHA-256 digest."""
    base_dir = config_dir if config_dir is not None else DEFAULT_CONFIG_DIR
    doc_path = base_dir / name

    try:
        content = doc_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {
            "name": name,
            "path": str(doc_path),
            "version": "missing",
            "sha256": None,
            "content": "No policy document available.",
            "found": False,
        }

    version = "unversioned"
    first_line = content.splitlines()[0].strip() if content.splitlines() else ""
    if first_line.lower().startswith("version:"):
        parsed_version = first_line.split(":", 1)[1].strip()
        if parsed_version:
            version = parsed_version

    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()[:12]
    return {
        "name": name,
        "path": str(doc_path),
        "version": version,
        "sha256": digest,
        "content": content,
        "found": True,
    }


def load_policy_bundle(
    policy_names: List[str], config_dir: Optional[Path] = None
) -> List[Dict[str, Any]]:
    """Load multiple policy documents for multi-document reasoning."""
    return [load_policy_document(name, config_dir=config_dir) for name in policy_names]


@register_tool(tags=["document_policy", "governance"])
def list_policy_documents(action_context: ActionContext) -> List[Dict[str, Any]]:
    """Discover available policy and SOP documents with their versions and SHA-256 hashes."""
    config_dir = _resolve_config_dir(action_context)
    if not config_dir.is_dir():
        return []

    records: List[Dict[str, Any]] = []
    for path in sorted(config_dir.glob("*.txt")):
        meta = load_policy_document(path.name, config_dir=config_dir)
        records.append(
            {
                "name": meta["name"],
                "version": meta["version"],
                "sha256": meta["sha256"],
            }
        )
    return records


@register_tool(tags=["document_policy", "compliance"])
def evaluate_against_policies(
    action_context: ActionContext,
    request_data: dict,
    policy_names: Optional[List[str]] = None,
) -> dict:
    """Evaluate a business request against one or more live human-readable policies.

    Args:
        request_data: Structured invoice or expense request payload
        policy_names: Optional list of policy filenames to reconcile

    Returns:
        Structured compliance evaluation with an auditable document trail
    """
    selected_policies = (
        policy_names
        if policy_names
        else ["purchasing_rules.txt", "approved_vendors.txt"]
    )
    config_dir = _resolve_config_dir(action_context)
    docs = load_policy_bundle(selected_policies, config_dir=config_dir)

    formatted_policies = "\n\n".join(
        f"--- Document: {doc['name']} (version={doc['version']}, sha256={doc['sha256']}) ---\n"
        f"{doc['content']}"
        for doc in docs
    )

    evaluation_schema = {
        "type": "object",
        "required": [
            "compliant",
            "violations",
            "reconciled_reasoning",
            "recommended_action",
        ],
        "properties": {
            "compliant": {"type": "boolean"},
            "violations": {"type": "array", "items": {"type": "string"}},
            "reconciled_reasoning": {"type": "string"},
            "recommended_action": {"type": "string"},
        },
    }

    prompt = f"""
    Act as a corporate governance and compliance analyst.
    Reconcile ALL of the following human-readable policy documents to evaluate this request:

    Request Payload:
    {json.dumps(request_data, indent=2)}

    Policy Documents:
    {formatted_policies}

    Evaluate every applicable rule across all documents, identify all violations, explain
    your reconciled reasoning, and recommend the next action.
    """

    result = call_llm_for_json(
        action_context=action_context,
        schema=evaluation_schema,
        prompt=prompt,
    )
    result["audit_trail"] = [
        {
            "name": doc["name"],
            "version": doc["version"],
            "sha256": doc["sha256"],
            "found": doc["found"],
        }
        for doc in docs
    ]
    return result


@register_tool(tags=["document_policy", "workflow"])
def determine_workflow_next_step(
    action_context: ActionContext, evaluation_result: dict
) -> dict:
    """Determine the next workflow step by interpreting the live Expense Workflow SOP.

    Args:
        evaluation_result: Structured output produced by evaluate_against_policies

    Returns:
        Structured routing decision with SOP version and hash audit metadata
    """
    config_dir = _resolve_config_dir(action_context)
    sop = load_policy_document("expense_workflow_sop.txt", config_dir=config_dir)

    workflow_schema = {
        "type": "object",
        "required": ["next_step", "owner", "requires_escalation", "rationale"],
        "properties": {
            "next_step": {"type": "string"},
            "owner": {"type": "string"},
            "requires_escalation": {"type": "boolean"},
            "rationale": {"type": "string"},
        },
    }

    prompt = f"""
    Act as an operations workflow coordinator following Standard Operating Procedures.
    Using the SOP document below, determine the exact workflow routing for this evaluation result:

    SOP Document ({sop['name']}, version={sop['version']}, sha256={sop['sha256']}):
    {sop['content']}

    Compliance Evaluation Result:
    {json.dumps(evaluation_result, indent=2)}

    Return the next_step, responsible owner, requires_escalation boolean, and rationale.
    """

    decision = call_llm_for_json(
        action_context=action_context,
        schema=workflow_schema,
        prompt=prompt,
    )
    decision["sop_audit"] = {
        "name": sop["name"],
        "version": sop["version"],
        "sha256": sop["sha256"],
        "found": sop["found"],
    }
    return decision


@register_tool(tags=["system"], terminal=True)
def terminate(message: str = "") -> str:
    """Terminate the agent loop and return a final summary message."""
    return message


def create_policy_guided_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
    tags: Optional[List[str]] = None,
) -> Agent:
    """Build a Document-as-Implementation governance agent guided by live disk policies."""
    selected_tags = tags if tags is not None else ["document_policy", "system"]
    action_registry = PythonActionRegistry(tags=selected_tags)

    goals = [
        Goal(
            name="Persona",
            description=(
                "You are a Policy-Guided Governance Agent that treats human-readable "
                "policy documents and SOPs on disk as the live source of business logic."
            ),
        ),
        Goal(
            name="Apply Document-as-Implementation",
            description=(
                "Discover policy documents, evaluate requests by reconciling all "
                "applicable policy documents, determine the SOP-guided workflow next step, "
                "and call terminate with an auditable summary including document versions "
                "and SHA-256 hashes."
            ),
        ),
    ]

    return Agent(
        goals=goals,
        agent_language=AgentFunctionCallingActionLanguage(),
        action_registry=action_registry,
        generate_response=generate_response_fn,
        environment=PythonEnvironment(),
    )


def _demo_policy_llm(prompt: Prompt) -> str:
    """Deterministic offline responder inspecting live loaded policy text in the prompt."""
    user_msg = prompt.messages[1]["content"]

    if "SOP Document" in user_msg:
        has_preapproval_violation = "pre-approval" in user_msg.lower()
        has_vendor_violation = "unapproved" in user_msg.lower() or "ShadowTech" in user_msg
        if has_preapproval_violation and has_vendor_violation:
            payload = {
                "next_step": "Joint Finance & Procurement Exception Committee",
                "owner": "Compliance Officer",
                "requires_escalation": True,
                "rationale": (
                    "Multiple policy violations detected across purchasing_rules.txt "
                    "and approved_vendors.txt; SOP rule 4 requires joint committee escalation."
                ),
            }
        elif has_preapproval_violation:
            payload = {
                "next_step": "VP Finance Pre-Approval Review",
                "owner": "Finance Leadership",
                "requires_escalation": True,
                "rationale": "Purchase exceeds $5,000 threshold without pre-approval (SOP rule 2).",
            }
        else:
            payload = {
                "next_step": "Auto-Approve & Schedule Payment",
                "owner": "Accounts Payable System",
                "requires_escalation": False,
                "rationale": "All policy checks passed (SOP rule 1).",
            }
        return f"```json\n{json.dumps(payload, indent=2)}\n```"

    # Multi-document compliance evaluation: dynamically inspect the loaded threshold & vendors
    violations: List[str] = []
    if "All purchases over $10,000 require pre-approval." in user_msg:
        threshold = 10000.0
    else:
        threshold = 5000.0

    if '"total_amount": 6000.0' in user_msg and threshold == 5000.0 and '"pre_approved": false' in user_msg:
        violations.append(
            "Purchase of $6,000 exceeds the $5,000 pre-approval threshold without pre-approval."
        )

    if "ShadowTech Gadgets" in user_msg and "ShadowTech Gadgets" not in user_msg.split("Approved IT Equipment Vendors:")[-1]:
        violations.append(
            "Vendor 'ShadowTech Gadgets' is not on the Approved IT Equipment Vendors list."
        )

    if violations:
        payload = {
            "compliant": False,
            "violations": violations,
            "reconciled_reasoning": (
                f"Evaluated request against live purchasing threshold (${threshold:,.0f}) "
                "and approved_vendors.txt."
            ),
            "recommended_action": "Route via expense_workflow_sop.txt for exception handling.",
        }
    else:
        payload = {
            "compliant": True,
            "violations": [],
            "reconciled_reasoning": (
                f"Amount ($6,000) is within the updated ${threshold:,.0f} self-approval "
                "threshold and vendor 'Tech Solutions Inc.' is approved."
            ),
            "recommended_action": "Proceed with standard payment scheduling.",
        }
    return f"```json\n{json.dumps(payload, indent=2)}\n```"


def _make_demo_agent_responder() -> Callable[[Prompt], str]:
    """Scripted agent responder demonstrating discovery -> evaluation -> SOP workflow -> terminate."""
    state: Dict[str, Any] = {"step": 0, "eval_result": None}

    def responder(prompt: Prompt) -> str:
        if not prompt.tools:
            return _demo_policy_llm(prompt)

        step = state["step"]
        state["step"] += 1

        if step == 0:
            return json.dumps({"tool": "list_policy_documents", "args": {}})

        last_obs = json.loads(prompt.messages[-1]["content"])
        if step == 1:
            return json.dumps(
                {
                    "tool": "evaluate_against_policies",
                    "args": {
                        "request_data": SAMPLE_MULTI_VIOLATION_INVOICE,
                        "policy_names": ["purchasing_rules.txt", "approved_vendors.txt"],
                    },
                }
            )
        if step == 2:
            state["eval_result"] = last_obs["result"]
            return json.dumps(
                {
                    "tool": "determine_workflow_next_step",
                    "args": {"evaluation_result": state["eval_result"]},
                }
            )

        workflow = last_obs["result"]
        audit_summary = ", ".join(
            f"{doc['name']}@{doc['version']}({doc['sha256']})"
            for doc in state["eval_result"]["audit_trail"]
        )
        sop = workflow["sop_audit"]
        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": (
                        f"Decision: {workflow['next_step']} (owner={workflow['owner']}, "
                        f"escalation={workflow['requires_escalation']}). "
                        f"Policies=[{audit_summary}], SOP={sop['name']}@{sop['version']}({sop['sha256']})."
                    )
                },
            }
        )

    return responder


def run_demo() -> Dict[str, Any]:
    """Run offline demonstrations of the Document-as-Implementation Pattern."""
    default_ctx = ActionContext({"llm": _demo_policy_llm})

    print("=== 1. Versioned Policy Discovery ===")
    discovered = list_policy_documents(default_ctx)
    print(json.dumps(discovered, indent=2))

    print("\n=== 2. Dynamic Policy Update Without Code Changes ===")
    before_eval = evaluate_against_policies(
        action_context=default_ctx,
        request_data=SAMPLE_TECH_SOLUTIONS_INVOICE,
        policy_names=["purchasing_rules.txt", "approved_vendors.txt"],
    )
    print("Before policy edit ($5,000 limit):")
    print(json.dumps(before_eval, indent=2))

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        for txt_file in DEFAULT_CONFIG_DIR.glob("*.txt"):
            shutil.copy(txt_file, tmp_path / txt_file.name)

        # Update only the human-readable text document — zero code changes
        updated_rules = (tmp_path / "purchasing_rules.txt").read_text(encoding="utf-8")
        updated_rules = updated_rules.replace("$5,000", "$10,000")
        (tmp_path / "purchasing_rules.txt").write_text(updated_rules, encoding="utf-8")

        updated_ctx = ActionContext({"llm": _demo_policy_llm, "config_dir": tmp_dir})
        after_eval = evaluate_against_policies(
            action_context=updated_ctx,
            request_data=SAMPLE_TECH_SOLUTIONS_INVOICE,
            policy_names=["purchasing_rules.txt", "approved_vendors.txt"],
        )
        print("\nAfter policy edit ($10,000 limit in temp config):")
        print(json.dumps(after_eval, indent=2))

    print("\n=== 3. Multi-Document Reasoning + SOP-Guided Workflow Agent Loop ===")
    agent = create_policy_guided_agent(_make_demo_agent_responder())
    print("Exposed tool schemas (action_context hidden):")
    for action in agent.actions.get_actions():
        print(f"- {action.name}: parameters={json.dumps(action.parameters)}")

    memory = agent.run(
        "Discover active policies, evaluate invoice INV-9042 across all policies, "
        "and determine the SOP-guided workflow next step.",
        max_iterations=8,
        action_context=default_ctx,
    )
    print(f"\nCompleted workflow in {len(memory.get_memories())} memory items.")
    return {"before": before_eval, "after": after_eval}


def main() -> None:
    """Run offline demo or live LiteLLM Document-as-Implementation workflow."""
    parser = argparse.ArgumentParser(
        description="Course 2 Task 6: The Document-as-Implementation Pattern"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run offline demonstrations of versioned policy reasoning and SOP workflows.",
    )
    parser.add_argument(
        "--config-dir",
        type=str,
        default=None,
        help="Optional directory containing policy and SOP .txt files.",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    props: Dict[str, Any] = {"llm": generate_response}
    if args.config_dir:
        props["config_dir"] = args.config_dir

    ctx = ActionContext(props)
    agent = create_policy_guided_agent(generate_response)
    memory = agent.run(
        "List the policy documents on disk, evaluate this invoice against "
        "purchasing_rules.txt and approved_vendors.txt, route it using "
        f"expense_workflow_sop.txt, and summarize with document versions:\n\n"
        f"{json.dumps(SAMPLE_MULTI_VIOLATION_INVOICE, indent=2)}",
        max_iterations=10,
        action_context=ctx,
    )
    print(f"\nCompleted live workflow in {len(memory.get_memories())} memory items.")


if __name__ == "__main__":
    main()
