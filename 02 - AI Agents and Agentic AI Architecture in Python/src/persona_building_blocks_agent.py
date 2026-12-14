"""Course 2: The Persona as an Agent Building Block."""

import argparse
import json
from typing import Callable, Dict, List, Optional

from game.core import (
    ActionContext,
    Agent,
    AgentFunctionCallingActionLanguage,
    Goal,
    Memory,
    Prompt,
    PythonEnvironment,
)
from game.llm import call_expert, generate_response
from game.tools import PythonActionRegistry, register_tool

SAMPLE_AUTH_PROBLEM = (
    "Design a passwordless authentication upgrade for an enterprise B2B SaaS portal "
    "with SSO, passkeys, session timeout policies, and legacy API token migration."
)

SAMPLE_FEATURE_REQUEST = (
    "Add webhook event delivery with exponential backoff retries, HMAC-SHA256 "
    "payload signatures, and a dead-letter replay endpoint."
)


@register_tool(tags=["persona", "expert"])
def prompt_expert(
    action_context: ActionContext, description_of_expert: str, prompt: str
) -> str:
    """Generate a response from an expert persona.

    Args:
        description_of_expert: Detailed description of the expert's background and expertise
        prompt: The specific question or task for the expert

    Returns:
        The expert's response
    """
    return call_expert(
        action_context=action_context,
        description_of_expert=description_of_expert,
        prompt=prompt,
    )


@register_tool(tags=["persona", "dynamic_expertise"])
def create_and_consult_expert(
    action_context: ActionContext, expertise_domain: str, problem_description: str
) -> str:
    """Dynamically create and consult an expert persona based on domain and problem.

    Args:
        expertise_domain: The specific domain of expertise needed
        problem_description: Detailed description of the problem to be solved

    Returns:
        The expert's insights and recommendations
    """
    generate_response_fn = action_context.get("llm")
    if generate_response_fn is None:
        raise ValueError("ActionContext must provide an 'llm' callable.")

    # Step 1: Dynamically generate a persona description
    persona_description_prompt = f"""
    Create a detailed description of an expert in {expertise_domain} who would be
    ideally suited to address the following problem:

    {problem_description}

    Your description should include:
    - The expert's background and experience
    - Their specific areas of specialization within {expertise_domain}
    - Their approach to problem-solving
    - The unique perspective they bring to this type of challenge
    """
    persona_description = generate_response_fn(
        Prompt(messages=[{"role": "user", "content": persona_description_prompt}])
    )

    # Step 2: Generate a specialized consultation prompt
    consultation_prompt_generator = f"""
    Create a detailed consultation prompt for an expert in {expertise_domain}
    addressing the following problem:

    {problem_description}

    The prompt should guide the expert to provide comprehensive insights and
    actionable recommendations specific to this problem.
    """
    consultation_prompt = generate_response_fn(
        Prompt(messages=[{"role": "user", "content": consultation_prompt_generator}])
    )

    # Step 3: Consult the dynamically created persona in its own focused context window
    return prompt_expert(
        action_context=action_context,
        description_of_expert=persona_description,
        prompt=consultation_prompt,
    )


@register_tool(tags=["persona", "meta_cognition"])
def consult_multiple_perspectives(
    action_context: ActionContext, problem_description: str, perspectives: List[str]
) -> dict:
    """Consult multiple expert personas in isolated contexts and synthesize insights.

    Args:
        problem_description: The architectural or product challenge to analyze
        perspectives: Non-empty list of expert roles/perspectives to consult

    Returns:
        Dictionary containing individual perspective responses and a unified synthesis
    """
    if not perspectives:
        raise ValueError("perspectives must be a non-empty list of expert roles.")

    collected: Dict[str, str] = {}
    for perspective in perspectives:
        collected[perspective] = prompt_expert(
            action_context=action_context,
            description_of_expert=(
                f"You are an experienced {perspective} analyzing the problem strictly "
                "through your domain priorities, methodologies, and risk model."
            ),
            prompt=(
                f"Analyze the following problem from your perspective as a {perspective}:\n\n"
                f"{problem_description}"
            ),
        )

    formatted_inputs = "\n\n".join(
        f"### {role}\n{advice}" for role, advice in collected.items()
    )
    synthesis = prompt_expert(
        action_context=action_context,
        description_of_expert=(
            "You are a principal systems architect skilled at resolving cross-domain "
            "trade-offs across security, usability, and performance."
        ),
        prompt=(
            f"Synthesize the following specialist perspectives for:\n{problem_description}\n\n"
            f"{formatted_inputs}\n\n"
            "Identify key trade-offs and recommend a cohesive, balanced solution."
        ),
    )

    return {
        "problem": problem_description,
        "perspectives": collected,
        "synthesis": synthesis,
    }


@register_tool(tags=["persona", "expertise_chain"])
def develop_feature(action_context: ActionContext, feature_request: str) -> dict:
    """Process a feature request through a 5-stage chain of expert personas.

    Args:
        feature_request: High-level description of the feature to build

    Returns:
        Dictionary with requirements, architecture, implementation, tests, and documentation
    """
    # Step 1: Product expert defines requirements
    requirements = prompt_expert(
        action_context,
        "product manager expert",
        f"Convert this feature request into detailed requirements: {feature_request}",
    )

    # Step 2: Architecture expert designs the solution
    architecture = prompt_expert(
        action_context,
        "software architect expert",
        f"Design an architecture for these requirements: {requirements}",
    )

    # Step 3: Developer expert implements the code
    implementation = prompt_expert(
        action_context,
        "senior developer expert",
        f"Implement code for this architecture: {architecture}",
    )

    # Step 4: QA expert creates test cases
    tests = prompt_expert(
        action_context,
        "QA engineer expert",
        f"Create test cases for this implementation: {implementation}",
    )

    # Step 5: Documentation expert creates documentation
    documentation = prompt_expert(
        action_context,
        "technical writer expert",
        f"Document this implementation: {implementation}",
    )

    return {
        "requirements": requirements,
        "architecture": architecture,
        "implementation": implementation,
        "tests": tests,
        "documentation": documentation,
    }


@register_tool(tags=["system"], terminal=True)
def terminate(message: str = "") -> str:
    """Terminate the agent loop and return a final summary message."""
    return message


def create_persona_architecture_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
    tags: Optional[List[str]] = None,
) -> Agent:
    """Build an agent demonstrating dynamic expertise, role-switching, and chains."""
    selected_tags = tags if tags is not None else ["persona", "system"]
    action_registry = PythonActionRegistry(tags=selected_tags)
    environment = PythonEnvironment()

    goals = [
        Goal(
            name="Persona",
            description=(
                "You are an Engineering Architecture Orchestrator that treats "
                "specialized expertise as a modular resource."
            ),
        ),
        Goal(
            name="Orchestrate Modular Expertise",
            description=(
                "Use create_and_consult_expert for novel domain challenges, "
                "consult_multiple_perspectives for meta-cognition across competing "
                "priorities, and develop_feature to execute multi-stage expertise "
                "chains before calling terminate with a concise summary."
            ),
        ),
    ]

    return Agent(
        goals=goals,
        agent_language=AgentFunctionCallingActionLanguage(),
        action_registry=action_registry,
        generate_response=generate_response_fn,
        environment=environment,
    )


def _demo_persona_responder(prompt: Prompt) -> str:
    """Generate deterministic responses for dynamic, multi-perspective, and chain calls."""
    messages = prompt.messages

    # Steps 1 & 2 of create_and_consult_expert send a single user message (no system message)
    if len(messages) == 1 and messages[0]["role"] == "user":
        content = messages[0]["content"]
        if "Create a detailed description of an expert" in content:
            return (
                "Senior Cybersecurity Auditor with 15 years securing regulated "
                "payment rails, PCI-DSS controls, HSM key custody, and ledger audit trails."
            )
        if "Create a detailed consultation prompt" in content:
            return (
                "Audit our ledger reconciliation and API authentication controls: "
                "list top threat vectors, compliance gaps, and prioritized mitigations."
            )

    system_msg = messages[0]["content"]
    user_msg = messages[1]["content"]

    if "Senior Cybersecurity Auditor" in system_msg:
        return (
            "[Dynamic Financial Security Auditor] Enforce mutual TLS for settlement "
            "webhooks, immutable append-only audit logs with cryptographic chaining, "
            "and dual-control approval on ledger adjustments."
        )
    if "security expert" in system_msg:
        return (
            "[Security Expert] Bind WebAuthn passkeys to origin, enforce short-lived "
            "access tokens with refresh-token rotation, and deprecate static API keys "
            "with scoped OAuth2 client credentials."
        )
    if "UX designer expert" in system_msg:
        return (
            "[UX Designer Expert] Provide one-click passkey enrollment after SSO login, "
            "clear fallback recovery codes, and non-disruptive grace banners for legacy tokens."
        )
    if "performance engineer expert" in system_msg:
        return (
            "[Performance Engineer Expert] Cache JWKS public keys at edge POPs, "
            "store session revocations in Redis with TTL, and keep token validation stateless."
        )
    if "principal systems architect" in system_msg:
        return (
            "[Unified Synthesis] Pair stateless edge-cached JWT validation with "
            "WebAuthn passkeys, Redis-backed revocation lists for high-risk actions, "
            "and a 30-day guided migration banner for legacy API token holders."
        )
    if "product manager expert" in system_msg:
        return (
            "Requirements: (1) At-least-once webhook delivery with exponential backoff; "
            "(2) X-Signature-256 HMAC header; (3) POST /webhooks/{id}/replay for DLQ items."
        )
    if "software architect expert" in system_msg:
        return (
            "Architecture: Outbox table -> async worker queue -> HMAC signer + jittered "
            "backoff scheduler -> PostgreSQL DLQ table backing the replay endpoint."
        )
    if "senior developer expert" in system_msg:
        return (
            "def sign_payload(secret: bytes, body: bytes) -> str: "
            "return hmac.new(secret, body, hashlib.sha256).hexdigest()"
        )
    if "QA engineer expert" in system_msg:
        return (
            "Tests: verify constant-time HMAC verification, backoff cap after 5 failures, "
            "DLQ persistence on 5xx responses, and idempotent replay delivery."
        )
    if "technical writer expert" in system_msg:
        return (
            "Docs: Configure your webhook signing secret, verify X-Signature-256 over the "
            "raw request body, and trigger /replay to re-enqueue failed deliveries."
        )

    return f"[Expert Response] Processed prompt: {user_msg[:80]}"


def _make_demo_agent_responder() -> Callable[[Prompt], str]:
    """Create a scripted responder exercising all building blocks inside Agent.run."""
    state = {"step": 0}

    def responder(prompt: Prompt) -> str:
        if not prompt.tools:
            return _demo_persona_responder(prompt)

        step = state["step"]
        state["step"] += 1

        if step == 0:
            return json.dumps(
                {
                    "tool": "create_and_consult_expert",
                    "args": {
                        "expertise_domain": "financial cybersecurity auditing",
                        "problem_description": "Audit payment webhook and ledger access controls.",
                    },
                }
            )
        if step == 1:
            return json.dumps(
                {
                    "tool": "consult_multiple_perspectives",
                    "args": {
                        "problem_description": SAMPLE_AUTH_PROBLEM,
                        "perspectives": [
                            "security expert",
                            "UX designer expert",
                            "performance engineer expert",
                        ],
                    },
                }
            )
        if step == 2:
            return json.dumps(
                {
                    "tool": "develop_feature",
                    "args": {"feature_request": SAMPLE_FEATURE_REQUEST},
                }
            )

        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": (
                        "Completed dynamic expert creation, multi-perspective role-switching, "
                        "and 5-stage develop_feature expertise chain."
                    )
                },
            }
        )

    return responder


def run_demo() -> Memory:
    """Run offline demonstrations of Persona Building Blocks."""
    ctx = ActionContext({"llm": _demo_persona_responder})

    print("=== 1. Dynamic Expertise (3-Step create_and_consult_expert) ===")
    dynamic_result = create_and_consult_expert(
        action_context=ctx,
        expertise_domain="financial cybersecurity auditing",
        problem_description="Audit payment webhook and ledger access controls.",
    )
    print(dynamic_result)

    print("\n=== 2. Meta-Cognition Through Role-Switching ===")
    multi_result = consult_multiple_perspectives(
        action_context=ctx,
        problem_description=SAMPLE_AUTH_PROBLEM,
        perspectives=[
            "security expert",
            "UX designer expert",
            "performance engineer expert",
        ],
    )
    print(json.dumps(multi_result, indent=2))

    print("\n=== 3. Chain of Expertise (5-Stage develop_feature) ===")
    feature_artifacts = develop_feature(
        action_context=ctx,
        feature_request=SAMPLE_FEATURE_REQUEST,
    )
    print(json.dumps(feature_artifacts, indent=2))

    print("\n=== 4. Orchestrated GAME Agent Loop ===")
    agent = create_persona_architecture_agent(_make_demo_agent_responder())
    print("Exposed tool schemas (action_context hidden from LLM):")
    for action in agent.actions.get_actions():
        print(f"- {action.name}: parameters={json.dumps(action.parameters)}")

    memory = agent.run(
        "Audit payment security dynamically, analyze passwordless auth from three "
        "perspectives, and develop the webhook retry feature via expertise chain.",
        max_iterations=8,
    )
    print(f"\nCompleted Persona Building Blocks workflow ({len(memory.get_memories())} memory items).")
    return memory


def main() -> None:
    """Run offline demo or live LiteLLM Persona Building Blocks."""
    parser = argparse.ArgumentParser(
        description="Course 2 Task 4: The Persona as an Agent Building Block"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run offline demonstrations of dynamic expertise, role-switching, and chains.",
    )
    parser.add_argument(
        "--mode",
        choices=["dynamic", "perspectives", "chain", "agent"],
        default="agent",
        help="Which live LiteLLM workflow to execute (default: agent).",
    )
    parser.add_argument(
        "--domain",
        type=str,
        default="financial cybersecurity auditing",
        help="Expertise domain for --mode dynamic.",
    )
    parser.add_argument(
        "--problem",
        type=str,
        default=SAMPLE_AUTH_PROBLEM,
        help="Problem description for --mode dynamic or --mode perspectives.",
    )
    parser.add_argument(
        "--feature",
        type=str,
        default=SAMPLE_FEATURE_REQUEST,
        help="Feature request for --mode chain.",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    ctx = ActionContext({"llm": generate_response})

    if args.mode == "dynamic":
        print(
            create_and_consult_expert(
                action_context=ctx,
                expertise_domain=args.domain,
                problem_description=args.problem,
            )
        )
        return

    if args.mode == "perspectives":
        result = consult_multiple_perspectives(
            action_context=ctx,
            problem_description=args.problem,
            perspectives=[
                "security expert",
                "UX designer expert",
                "performance engineer expert",
            ],
        )
        print(json.dumps(result, indent=2))
        return

    if args.mode == "chain":
        result = develop_feature(action_context=ctx, feature_request=args.feature)
        print(json.dumps(result, indent=2))
        return

    agent = create_persona_architecture_agent(generate_response)
    memory = agent.run(
        f"Analyze '{args.problem}' from security, UX, and performance perspectives, "
        f"and outline '{args.feature}' through the develop_feature expertise chain.",
        max_iterations=10,
        action_context=ctx,
    )
    print(f"\nCompleted live workflow in {len(memory.get_memories())} memory items.")


if __name__ == "__main__":
    main()
