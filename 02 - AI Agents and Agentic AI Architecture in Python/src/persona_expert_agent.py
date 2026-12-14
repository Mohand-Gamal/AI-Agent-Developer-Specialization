"""Course 2: Prompting for Expertise with the Persona Pattern."""

import argparse
import json
import os
from typing import Callable, List, Optional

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

SAMPLE_FEATURE_CODE = """import threading
import time


class TokenBucketRateLimiter:
    \"\"\"Thread-safe token-bucket rate limiter for outbound API calls.\"\"\"

    def __init__(self, capacity: int, refill_rate_per_sec: float) -> None:
        if capacity <= 0 or refill_rate_per_sec <= 0:
            raise ValueError("capacity and refill_rate_per_sec must be positive")
        self.capacity = float(capacity)
        self.refill_rate = float(refill_rate_per_sec)
        self.tokens = float(capacity)
        self.last_refill = time.monotonic()
        self._lock = threading.Lock()

    def allow_request(self, cost: float = 1.0) -> bool:
        with self._lock:
            now = time.monotonic()
            elapsed = max(0.0, now - self.last_refill)
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            self.last_refill = now
            if self.tokens >= cost:
                self.tokens -= cost
                return True
            return False
"""

SAMPLE_FEATURE_DESCRIPTION = (
    "TokenBucketRateLimiter: Thread-safe in-memory token-bucket rate limiter "
    "supporting configurable burst capacity, steady refill rate per second, and "
    "per-request token cost checks for outbound API throttling."
)


@register_tool(tags=["expert", "general"])
def prompt_expert(
    action_context: ActionContext, description_of_expert: str, prompt: str
) -> str:
    """Generate a response from an expert persona.

    The expert's background and specialization should be thoroughly described to ensure
    responses align with their expertise. The prompt should be focused on topics within
    their domain of knowledge.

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


@register_tool(tags=["documentation"])
def generate_technical_documentation(
    action_context: ActionContext, code_or_feature: str
) -> str:
    """Generate technical documentation by consulting a senior technical writer.

    This expert focuses on creating clear, comprehensive documentation for developers.

    Args:
        code_or_feature: The code or feature to document
    """
    return prompt_expert(
        action_context=action_context,
        description_of_expert="""
        You are a senior technical writer with 15 years of experience in software documentation.
        You have particular expertise in:
        - Writing clear and precise API documentation
        - Explaining complex technical concepts to developers
        - Documenting implementation details and integration points
        - Creating code examples that illustrate key concepts
        - Identifying and documenting important caveats and edge cases

        Your documentation is known for striking the perfect balance between completeness
        and clarity. You understand that good technical documentation serves as both
        a reference and a learning tool.
        """,
        prompt=f"""
        Please create comprehensive technical documentation for the following code or feature:

        {code_or_feature}

        Your documentation should include:
        1. A clear overview of the feature's purpose and functionality
        2. Detailed explanation of the implementation approach
        3. Key interfaces and integration points
        4. Usage examples with code snippets
        5. Important considerations and edge cases
        6. Performance implications if relevant

        Focus on providing information that developers need to effectively understand
        and work with this code.
        """,
    )


@register_tool(tags=["testing"])
def design_test_suite(
    action_context: ActionContext, feature_description: str
) -> str:
    """Design a comprehensive test suite by consulting a senior QA engineer.

    This expert focuses on creating thorough test coverage with attention to edge cases.

    Args:
        feature_description: Description of the feature to test
    """
    return prompt_expert(
        action_context=action_context,
        description_of_expert="""
        You are a senior QA engineer with 12 years of experience in test design and automation.
        Your expertise includes:
        - Comprehensive test strategy development
        - Unit, integration, and end-to-end testing
        - Performance and stress testing
        - Security testing considerations
        - Test automation best practices

        You are particularly skilled at identifying edge cases and potential failure modes
        that others might miss. Your test suites are known for their thoroughness and
        their ability to catch issues early in the development cycle.
        """,
        prompt=f"""
        Please design a comprehensive test suite for the following feature:

        {feature_description}

        Your test design should cover:
        1. Unit tests for individual components
        2. Integration tests for component interactions
        3. End-to-end tests for critical user paths
        4. Performance test scenarios if relevant
        5. Edge cases and error conditions
        6. Test data requirements

        For each test category, provide:
        - Specific test scenarios
        - Expected outcomes
        - Important edge cases to consider
        - Potential testing challenges
        """,
    )


@register_tool(tags=["code_quality"])
def perform_code_review(action_context: ActionContext, code: str) -> str:
    """Review code and suggest improvements by consulting a senior software architect.

    This expert focuses on code quality, architecture, and best practices.

    Args:
        code: The code to review
    """
    return prompt_expert(
        action_context=action_context,
        description_of_expert="""
        You are a senior software architect with 20 years of experience in code review
        and software design. Your expertise includes:
        - Software architecture and design patterns
        - Code quality and maintainability
        - Performance optimization
        - Scalability considerations
        - Security best practices

        You have a talent for identifying subtle design issues and suggesting practical
        improvements that enhance code quality without over-engineering.
        """,
        prompt=f"""
        Please review the following code and provide detailed improvement suggestions:

        {code}

        Consider and address:
        1. Code organization and structure
        2. Potential design pattern applications
        3. Performance optimization opportunities
        4. Error handling completeness
        5. Edge case handling
        6. Maintainability concerns

        For each suggestion:
        - Explain the current issue
        - Provide the rationale for change
        - Suggest specific improvements
        - Note any trade-offs to consider
        """,
    )


@register_tool(tags=["communication"])
def write_feature_announcement(
    action_context: ActionContext, feature_details: str, audience: str
) -> str:
    """Write a feature announcement by consulting a product marketing expert.

    This expert focuses on clear communication of technical features to different audiences.

    Args:
        feature_details: Technical details of the feature
        audience: Target audience for the announcement (e.g., "technical", "business")
    """
    return prompt_expert(
        action_context=action_context,
        description_of_expert="""
        You are a senior product marketing manager with 12 years of experience in
        technical product communication. Your expertise includes:
        - Translating technical features into clear value propositions
        - Crafting compelling product narratives
        - Adapting messaging for different audience types
        - Building excitement while maintaining accuracy
        - Creating clear calls to action

        You excel at finding the perfect balance between technical accuracy and
        accessibility, ensuring your communications are both precise and engaging.
        """,
        prompt=f"""
        Please write a feature announcement for the following feature:

        {feature_details}

        This announcement is intended for a {audience} audience.

        Your announcement should include:
        1. A compelling introduction
        2. Clear explanation of the feature
        3. Key benefits and use cases
        4. Technical details (adapted to audience)
        5. Implementation requirements
        6. Next steps or call to action

        Ensure the tone and technical depth are appropriate for a {audience} audience.
        Focus on conveying both the value and the practical implications of this feature.
        """,
    )


@register_tool(tags=["system"], terminal=True)
def terminate(message: str = "") -> str:
    """Terminate the agent loop and return a final summary message."""
    return message


def create_software_workflow_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
    tags: Optional[List[str]] = None,
) -> Agent:
    """Build an engineering workflow agent backed by dynamic and prebuilt expert tools."""
    selected_tags = (
        tags
        if tags is not None
        else [
            "expert",
            "documentation",
            "testing",
            "code_quality",
            "communication",
            "system",
        ]
    )
    action_registry = PythonActionRegistry(tags=selected_tags)
    environment = PythonEnvironment()

    goals = [
        Goal(
            name="Persona",
            description=(
                "You are an Engineering Workflow Coordinator who consults specialized "
                "domain experts using the Persona Pattern to deliver complete software "
                "engineering artifacts."
            ),
        ),
        Goal(
            name="Coordinate Specialists",
            description=(
                "When given a feature or code snippet: perform a code review, design a "
                "test suite, generate technical documentation, draft a feature "
                "announcement, and consult dynamic experts via prompt_expert when a "
                "specialized niche is needed before calling terminate."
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


def _demo_expert_reply(prompt: Prompt) -> str:
    """Generate deterministic persona-tailored replies for offline demonstrations."""
    system_msg = prompt.messages[0]["content"]
    user_msg = prompt.messages[1]["content"]

    if "senior technical writer" in system_msg:
        return (
            "[Technical Writer] Overview: TokenBucketRateLimiter enforces burst-aware "
            "API rate limits using monotonic clock refills and a threading.Lock. "
            "Usage: call allow_request(cost=1.0) before outbound HTTP requests; "
            "consider raising ValueError if cost < 0 or cost > capacity."
        )
    if "senior QA engineer" in system_msg:
        return (
            "[QA Engineer] Test Suite: (1) Unit: verify initial burst capacity, "
            "monotonic refill math, and invalid constructor args. (2) Concurrency: "
            "spawn 16 threads contending on allow_request() and assert total grants "
            "never exceed capacity + elapsed*rate. (3) Edge cases: cost=0, cost>capacity."
        )
    if "senior software architect" in system_msg:
        return (
            "[Software Architect] Code Review: Good use of time.monotonic() and Lock. "
            "Improvements: (1) Validate cost >= 0 in allow_request() to avoid adding "
            "tokens on negative cost; (2) Consider a wait_until_allowed() helper or "
            "Clock injection for deterministic unit testing."
        )
    if "senior product marketing manager" in system_msg:
        if "intended for a business audience" in user_msg:
            return (
                "[Product Marketing - Business] Introducing Built-In API Cost & "
                "Reliability Guardrails: Prevent unexpected third-party overage fees "
                "and rate-limit outages automatically with zero external infrastructure."
            )
        return (
            "[Product Marketing - Technical] Introducing TokenBucketRateLimiter: "
            "Drop-in, lock-safe Python rate limiting with O(1) memory, monotonic "
            "refill precision, and zero external dependencies."
        )

    return (
        "[Dynamic Hardware ML Specialist] Optimize pipeline throughput by pinning "
        "host-to-device DMA buffers, fusing preprocessing kernels to saturate tensor "
        "cores, and overlapping async prefetch streams with NPU/TPU execution."
    )


def _make_demo_workflow_responder() -> Callable[[Prompt], str]:
    """Create a scripted responder orchestrating all software workflow specialists."""
    state = {"step": 0}

    def responder(prompt: Prompt) -> str:
        # Handle internal self-prompting calls from prompt_expert / prebuilt tools
        if not prompt.tools:
            return _demo_expert_reply(prompt)

        step = state["step"]
        state["step"] += 1

        if step == 0:
            return json.dumps(
                {
                    "tool": "perform_code_review",
                    "args": {"code": SAMPLE_FEATURE_CODE},
                }
            )
        if step == 1:
            return json.dumps(
                {
                    "tool": "design_test_suite",
                    "args": {"feature_description": SAMPLE_FEATURE_DESCRIPTION},
                }
            )
        if step == 2:
            return json.dumps(
                {
                    "tool": "generate_technical_documentation",
                    "args": {"code_or_feature": SAMPLE_FEATURE_CODE},
                }
            )
        if step == 3:
            return json.dumps(
                {
                    "tool": "write_feature_announcement",
                    "args": {
                        "feature_details": SAMPLE_FEATURE_DESCRIPTION,
                        "audience": "technical",
                    },
                }
            )

        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": (
                        "Completed code review, test suite design, technical "
                        "documentation, and feature announcement via specialist personas."
                    )
                },
            }
        )

    return responder


def run_demo() -> Memory:
    """Run offline demonstrations of dynamic and prebuilt Persona Pattern tools."""
    expert_ctx = ActionContext({"llm": _demo_expert_reply})

    print("=== 1. Dynamic Expert Creation (prompt_expert) ===")
    ml_advice = prompt_expert(
        action_context=expert_ctx,
        description_of_expert=(
            "You have 10 years of experience optimizing ML training and inference "
            "pipelines for specialized accelerator hardware (TPUs/NPUs)."
        ),
        prompt=(
            "Our preprocessing pipeline is starving the accelerator of batches. "
            "What are the top optimization levers?"
        ),
    )
    print(ml_advice)

    print("\n=== 2. Prebuilt Specialist Tools ===")
    print("- Code Review:")
    print(perform_code_review(action_context=expert_ctx, code=SAMPLE_FEATURE_CODE))
    print("\n- Test Suite Design:")
    print(
        design_test_suite(
            action_context=expert_ctx,
            feature_description=SAMPLE_FEATURE_DESCRIPTION,
        )
    )
    print("\n- Technical Documentation:")
    print(
        generate_technical_documentation(
            action_context=expert_ctx,
            code_or_feature=SAMPLE_FEATURE_CODE,
        )
    )
    print("\n- Feature Announcement (technical):")
    print(
        write_feature_announcement(
            action_context=expert_ctx,
            feature_details=SAMPLE_FEATURE_DESCRIPTION,
            audience="technical",
        )
    )
    print("\n- Feature Announcement (business):")
    print(
        write_feature_announcement(
            action_context=expert_ctx,
            feature_details=SAMPLE_FEATURE_DESCRIPTION,
            audience="business",
        )
    )

    print("\n=== 3. Orchestrated Engineering Workflow GAME Agent ===")
    agent = create_software_workflow_agent(_make_demo_workflow_responder())
    print("Exposed tool schemas (action_context hidden from LLM):")
    for action in agent.actions.get_actions():
        param_names = list(action.parameters.get("properties", {}).keys())
        print(f"- {action.name}: params={param_names}")

    memory = agent.run(
        "Review, test-design, document, and announce the TokenBucketRateLimiter feature.",
        max_iterations=10,
    )
    print(f"\nWorkflow completed with {len(memory.get_memories())} memory items.")
    return memory


def main() -> None:
    """Run offline demo or live LiteLLM Persona Pattern consultation."""
    parser = argparse.ArgumentParser(
        description="Course 2 Task 3: Prompting for Expertise with the Persona Pattern"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run offline demonstrations of dynamic and prebuilt expert personas.",
    )
    parser.add_argument(
        "--expert",
        choices=["dynamic", "docs", "tests", "review", "announce"],
        default=None,
        help="Consult a single expert directly using live LiteLLM.",
    )
    parser.add_argument(
        "--file",
        type=str,
        default=None,
        help="Optional source/feature file path for --expert mode.",
    )
    parser.add_argument(
        "--audience",
        type=str,
        default="technical",
        help="Target audience for --expert announce (e.g., technical, business).",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    content = SAMPLE_FEATURE_CODE
    if args.file:
        if not os.path.isfile(args.file):
            raise FileNotFoundError(f"Input file not found: {args.file}")
        with open(args.file, "r", encoding="utf-8") as f:
            content = f.read()

    ctx = ActionContext({"llm": generate_response})

    if args.expert == "dynamic":
        output = prompt_expert(
            action_context=ctx,
            description_of_expert=(
                "You are a senior distributed systems engineer specializing in "
                "fault-tolerant API gateways and rate limiting."
            ),
            prompt=f"Evaluate concurrency and scalability risks in:\n\n{content}",
        )
        print(output)
        return
    if args.expert == "docs":
        print(generate_technical_documentation(action_context=ctx, code_or_feature=content))
        return
    if args.expert == "tests":
        print(design_test_suite(action_context=ctx, feature_description=content))
        return
    if args.expert == "review":
        print(perform_code_review(action_context=ctx, code=content))
        return
    if args.expert == "announce":
        print(
            write_feature_announcement(
                action_context=ctx,
                feature_details=content,
                audience=args.audience,
            )
        )
        return

    agent = create_software_workflow_agent(generate_response)
    memory = agent.run(
        "Perform a code review, design a test suite, generate technical documentation, "
        f"and write a technical feature announcement for:\n\n{content}",
        max_iterations=12,
        action_context=ctx,
    )
    print(f"\nCompleted live workflow in {len(memory.get_memories())} memory items.")


if __name__ == "__main__":
    main()
