# The Persona as an Agent Building Block

Study notes for the Course 2 architecture concepts implemented in `src/game/tools.py` and `src/persona_building_blocks_agent.py`.

## The Persona as a High-Compression Abstraction

Invoking a persona does not merely inject static rules—it activates an integrated cognitive framework internalized during LLM pre-training:

- **Implicit Domain Knowledge**: Encapsulates facts, priorities, and mental models without enumerating hundreds of explicit rules.
- **Methodological Understanding**: Brings systematic problem-solving workflows, not rigid checklists.
- **Contextual Adaptation & Integrated Values**: Adapts to problem specifics while preserving domain priorities (e.g., security vs. usability).
- **Prompt Economy & Emergent Capabilities**: Expresses complex reasoning in a compact prompt and improves as underlying models improve.
- **Practical Guidance**: Be specific yet concise, use recognizable professional roles, enhance rather than override inherent persona traits, and test for activation early.

## Expertise as a Modular Resource & Focused Context Windows

Rather than overloading a monolithic core prompt with all possible domain rules, expertise is compartmentalized behind modular tool interfaces:

- **Focused Context Windows**: Each consultation runs in its own isolated prompt context, prioritizing domain vocabulary and preventing conflicting priorities (e.g., UX simplicity vs. cryptographic strictness) from diluting reasoning depth.
- **Living Documentation & Knowledge Curation**: Persona descriptions document domain boundaries, methodologies, heuristics, standards, and common pitfalls—giving teams a clear map of system capabilities and a single place to update evolving practices.

## Meta-Cognition Through Role-Switching

`consult_multiple_perspectives(action_context, problem_description, perspectives)` demonstrates deliberate perspective-taking:

1. Consults each role (e.g., `security expert` -> `UX designer expert` -> `performance engineer expert`) in a separate context window to counter single-perspective cognitive bias and isolate competing priorities.
2. Feeds all specialist outputs into a final synthesis persona to reconcile trade-offs into a balanced recommendation.

## Dynamic vs. Static Expertise

| Dimension | Static Expertise (Prebuilt Tools) | Dynamic Expertise (`create_and_consult_expert`) |
| --------- | --------------------------------- | ----------------------------------------------- |
| **Definition** | Fixed background & prompt per tool | 3-step runtime synthesis: (1) generate persona description, (2) generate consultation prompt, (3) call `prompt_expert` |
| **Strengths** | Consistency, testability, prompt optimization | Unlimited niche specialization, adapts to novel/ill-defined challenges |
| **Best For** | Recurring workflows (QA, code review, docs) | Unprecedented problems or exploratory analysis |

## Chain of Expertise & Behavioral Consistency

`develop_feature(action_context, feature_request)` chains five sequential specialist personas so each stage's output feeds the next:

`product manager expert` (requirements) -> `software architect expert` (architecture) -> `senior developer expert` (implementation) -> `QA engineer expert` (tests) & `technical writer expert` (documentation).

- **Chain Design**: Preserve critical context across handoffs, design clear information transfer formats, and support feedback loops or conflict resolution when recommendations diverge.
- **Behavioral Consistency**: Anchor each persona with stable core principles while allowing contextual adaptation, and version persona definitions when making major changes.
