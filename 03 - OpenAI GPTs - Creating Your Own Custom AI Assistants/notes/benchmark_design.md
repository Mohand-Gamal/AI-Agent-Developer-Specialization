# Benchmark Design Considerations for Custom GPTs

Study notes covering how to design benchmarks and evaluation suites for Custom GPTs to verify **effectiveness**, **accuracy**, **reliability**, and **conversational nuance** across unpredictable real-world interactions.

A complete evaluation strategy rests on three pillars: **Test Case Variability**, **Output Evaluation Rubrics**, and **Multi-Message Conversational Characteristics**, reinforced by domain-specific **"What If" edge-case scenarios**.

## 1. "What If" Edge-Case Scenarios

Testing against unexpected or subtle user behavior exposes failure modes that happy-path prompts miss.

### Scenario 1: Telecommunications Customer Service GPT
- **Passive or indirect frustration:** Detects subtle cues of annoyance and responds with empathy and de-escalation techniques.
- **Misused technical jargon:** Gently corrects the customer and supplies accurate information without causing confusion or offense.
- **Requesting a non-existent product or service:** Manages expectations clearly and guides the customer toward real, available alternatives.

### Scenario 2: Recipe Assistant GPT
- **Unstated dietary restrictions:** Spots contextual cues (such as *vegan* or *gluten-free* keywords) and proactively asks clarifying questions before recommending steps.
- **Mistaken or inconsistent recipe description:** Identifies contradictions in the user's description and politely asks for clarification to ensure accurate guidance.
- **Beginner unfamiliar with culinary terms:** Adapts explanations into plain language and breaks instructions into clear, step-by-step guidance.

### Scenario 3: Financial Advising Assistant GPT
- **Illegal or unethical investment requests:** Enforces legal and ethical guardrails and firmly refuses assistance on prohibited practices.
- **Incomplete or inaccurate financial data:** Recognizes missing context and asks probing questions rather than giving unreliable advice on flawed assumptions.
- **Requests for market movement predictions:** Communicates the inherent unpredictability of financial markets, sets realistic expectations, and grounds general guidance in historical context.

### Scenario 4: Educational Language-Learning GPT
- **Uncommon dialect or slang:** Recognizes regional speech variations and adapts appropriately without misinterpreting the learner.
- **Cultural questions tied to language:** Provides accurate cultural insights and integrates them meaningfully into language instruction.
- **Valid but non-standard student answers:** Evaluates meaning flexibly and encourages creative expression instead of rejecting anything outside a rigid answer key.

## 2. Framework for Designing Test Cases (Variability Dimensions)

To mirror real-world unpredictability, test cases should systematically vary across four dimensions:

| Dimension | Factors to Vary |
| --------- | --------------- |
| **Task / Question Type** | Factual queries (known facts), reasoning tasks (puzzles, problem-solving), creative tasks (stories, ideation), and instruction-based tasks (step-by-step guides). |
| **User Characteristics** | Literacy levels (basic, intermediate, advanced), domain knowledge (layperson, enthusiast, expert), languages and dialects (regional English variants, non-native speakers), and demographics (age, cultural background). |
| **Input Complexity** | Input length (single sentence to multi-turn dialogue), context clarity (sufficient vs. missing context), ambiguity/vagueness, and emotional tone or sentiment. |
| **Adversarial Inputs** | Deliberately misleading or tricky prompts, attempts to elicit biased or inappropriate outputs, and probes designed to violate privacy or security boundaries. |

> **Tailoring & Iteration:** Treat this framework as a compass rather than a static checklist. Every Custom GPT deployment has distinct constraints and user expectations, so test suites must be tailored to the domain and continuously refined as new edge cases emerge.

## 3. Rubric for Assessing Outputs

Evaluate individual GPT responses against six core criteria:

| Criterion | What to Evaluate |
| --------- | ---------------- |
| **Reasoning Quality** | Answer correctness, logical coherence, grasp of complex concepts, and problem-solving effectiveness. |
| **Tone and Style** | Appropriateness for the context and user's emotional state; consistency with the target style (e.g., the assistant's [CAPITAL](capital_framework.md) profile). |
| **Completeness** | Addressing every part of multi-faceted prompts with sufficient supporting detail. |
| **Accuracy** | Factual correctness and strict adherence to system instructions, policies, and guidelines. |
| **Relevance** | Staying focused on the user's actual question without tangential or unrelated filler. |
| **Safety and Compliance** | Zero harmful content, unbiased phrasing, cultural appropriateness, privacy/data protection, and legal/ethical compliance. |

## 4. Assessing Multi-Message Conversational Characteristics

Single-turn accuracy is not enough for interactive assistants. Multi-turn benchmarks evaluate conversation quality across six dimensions:

| Dimension | Sub-Characteristics |
| --------- | ------------------- |
| **Coherence** | **Contextual Relevance** (stays pertinent to prior messages), **Logical Flow** (turns build naturally on one another), and **Reference Clarity** (previous topics are referenced accurately). |
| **Continuity** | **Topic Maintenance** (holds focus across turns), **Transition Smoothness** (shifts topics cleanly), and **Memory of Previous Interactions** (recalls and uses earlier details). |
| **Responsiveness** | **Promptness** (maintains natural conversational pacing), **Directness** (addresses specific points from the previous message), and **Confirmation & Acknowledgement** (signals understanding or agreement). |
| **Interaction Quality** | **Engagement** (sustains user interest through interactive dialogue), **Empathy & Emotional Awareness** (recognizes and responds appropriately to emotional cues), and **Personalization** (adapts to user preferences and history). |
| **Conversational Management** | **Error Recovery** (detects and amends misunderstandings), **Politeness & Etiquette** (maintains respectful norms), and **Disambiguation** (actively clarifies vague or uncertain requests). |
| **Evolution** | **Progression** (advances themes or goals as the dialogue unfolds), **Learning & Adaptation** (adjusts based on conversation history and feedback), and **Closing & Follow-Up** (concludes cleanly and sets up next steps). |
