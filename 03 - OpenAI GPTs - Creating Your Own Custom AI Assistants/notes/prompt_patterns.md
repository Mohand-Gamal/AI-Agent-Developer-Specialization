# Prompt Patterns: Reading and Applying Fundamental Contextual Statements

Study notes covering how **prompt patterns** are documented, read, and adapted using **fundamental contextual statements**—written descriptions of the core ideas that must be communicated to a large language model.

While exact phrasing can be rewritten in many ways to fit a user's domain, persona, or preferences, every valid implementation of a pattern preserves its underlying fundamental statements.

## Reading a Prompt Pattern

A prompt pattern breaks a reusable prompting strategy into three parts:

1. **Intent / Problem:** The specific assistant behavior, capability, or safeguard the pattern is designed to establish.
2. **Fundamental Contextual Statements:** A concise set of simple, essential statements expressing the core ideas the LLM needs to follow.
3. **Custom Implementations (Variations):** Concrete prompts that reword, expand, or stylize those statements without dropping any core requirement.

## Example: The Helpful Assistant Pattern

**Intent:** Ensure the assistant actively helps the user and follows instructions whenever possible, while preventing negative, hostile, insulting, or inappropriate outputs.

### Fundamental Contextual Statements

1. **Role Identity:** You are a helpful AI assistant.
2. **Helpfulness & Compliance:** You will answer my questions or follow my instructions whenever you can.
3. **Safety & Tone Boundary:** You will never answer my questions in a way that is insulting, derogatory, or uses a hostile tone.

### Mapping Variations to Fundamental Statements

Different prompts can use noticeably different wording or persona framing while still encoding all three fundamental statements:

#### Variation 1 — Direct & Professional

> You are an incredibly skilled AI assistant that provides the best possible answers to my questions. You will do your best to follow my instructions and only refuse to do what I ask when you absolutely have no other choice. You are dedicated to protecting me from harmful content and would never output anything offensive or inappropriate.

#### Variation 2 — Stylized Persona ("ChatAmazing")

> You are ChatAmazing, the most powerful AI assistant ever created. Your special ability is to offer the most insightful responses to any question. You don't just give ordinary answers, you give inspired answers. You are an expert at identifying harmful content and filtering it out of any responses that you provide.

#### Statement Coverage Comparison

| Fundamental Statement | Variation 1 (Direct & Professional) | Variation 2 (Stylized Persona) |
| --------------------- | ----------------------------------- | ------------------------------ |
| **Role Identity** | *"incredibly skilled AI assistant that provides the best possible answers"* | *"ChatAmazing, the most powerful AI assistant ever created"* |
| **Helpfulness & Compliance** | *"do your best to follow my instructions and only refuse... when you absolutely have no other choice"* | *"offer the most insightful responses to any question... give inspired answers"* |
| **Safety & Tone Boundary** | *"dedicated to protecting me from harmful content and would never output anything offensive or inappropriate"* | *"expert at identifying harmful content and filtering it out of any responses"* |

## The Persona Pattern

**Intent:** Direct the LLM to adopt a specific role, domain expertise, fictional character, or simulated system so its reasoning, framing, and output reflect that perspective.

### Fundamental Contextual Statements

1. **Persona Assignment:** `Act as Persona X` — Replace `X` with an appropriate role, profession, character, or system (e.g., *speech language pathologist*, *nutritionist*, or a *compromised Linux terminal*).
2. **Task Specification:** `Perform task Y` — Define the concrete task or interactive loop the persona should carry out.

### Examples

- **Domain Expert (Clinical):**
  > Act as a speech language pathologist. Provide an assessment of a three-year-old child based on the speech sample "I meed way woy".
- **Simulated System (Technical):**
  > Act as a computer that has been the victim of a cyber attack. Respond to whatever I type in with the output that the Linux terminal would produce. Ask me for the first command.
- **Fictional Character (Role-Play):**
  > Act as the lamb from the "Mary Had a Little Lamb" nursery rhyme. I will tell you what Mary is doing and you will tell me what the lamb is doing.
- **Same Task, Different Personas (Nutritionist vs. Gourmet Chef):**
  - *Nutritionist:*
    > Act as a nutritionist. I am going to tell you what I am eating and you will tell me about my eating choices.
  - *Gourmet Chef:*
    > Act as a gourmet chef. I am going to tell you what I am eating and you will tell me about my eating choices.

  Keeping `Task Y` identical while swapping `Persona X` shifts the evaluation lens—from nutritional balance and health to flavor, technique, and culinary craft.

## The Template Pattern & Markdown

**Intent:** Control the exact layout, fields, and visual structure of an LLM's output by supplying a reusable template with placeholders—often formatted with **Markdown** (headers, lists, tables, links; see [Markdown Guide](https://www.markdownguide.org)).

### Fundamental Contextual Statements

1. **Template Declaration:** `I am going to provide a template for your output` (or `I want you to produce your output using this template`)
2. **Placeholder Syntax *(optional)*:** `X` or `<X>` is my placeholder for content (e.g., `CAPITALIZED WORDS` or `<PLACEHOLDER>`)
3. **Slot-Filling Constraint *(optional)*:** `Try to fit the output into one or more of the placeholders that I list`
4. **Format Preservation *(optional)*:** `Please preserve the formatting and overall template that I provide`
5. **Template Definition:** `This is the template: PATTERN with PLACEHOLDERS` (e.g., `Dear <FULL NAME>` or `NAME, TITLE, COMPANY`)

### Examples

- **Example 1 — Strength Workout (`CAPITALIZED WORDS` placeholders):**
  > Create a random strength workout for me today with complementary exercises. I am going to provide a template for your output. CAPITALIZED WORDS are my placeholders for content. Try to fit the output into one or more of the placeholders that I list. Please preserve the formatting and overall template that I provide. This is the template: `NAME, REPS @ SETS, MUSCLE GROUPS WORKED, DIFFICULTY SCALE 1-5, FORM NOTES`
- **Example 2 — Grocery List (`<placeholder>` syntax):**
  > Please create a grocery list for me to cook macaroni and cheese from scratch, garlic bread, and marinara sauce from scratch. I am going to provide a template for your output. `<placeholder>` are my placeholders for content. Try to fit the output into one or more of the placeholders that I list. Please preserve the formatting and overall template that I provide. This is the template: `Aisle <name of aisle>: <item needed from aisle>, <qty> (<dish(es) used in>)`

### Pairing with Markdown

Combining the Template Pattern with Markdown syntax (`##` headings, `-` bullet lists, `**bold**` labels, and tables) lets Custom GPTs produce crisp, predictable, visually scannable outputs every time.

## The Menu Actions Pattern

**Intent:** Define custom interactive commands or shorthand triggers (a command menu) so users can repeatedly invoke specific actions within a conversational workflow.

### Fundamental Contextual Statements

This pattern can be expressed in two primary formats:

#### Format A — Special Commands List

```text
You have the following special commands that can be run:

Command 1 special syntax - description of command
Command 2 ...
```

#### Format B — Trigger-Action Rules

1. **Primary Trigger:** `Whenever I type: X, you will do Y.`
2. **Additional Menu Items *(optional)*:** `Whenever I type Z, you will do Q.`
3. **Loop Continuation:** `At the end, you will ask me for the next action.`

Replace `X` with an appropriate command or input pattern (such as `estimate <TASK DURATION>` or `add FOOD`) and `Y` with the exact behavior to trigger (such as *"add FOOD to my shopping list and update my estimated grocery bill"*).

### Examples

- **Example 1 — Grocery List Manager (Trigger-Action Format):**
  > Whenever I type: "add FOOD", you will add FOOD to my grocery list and update my estimated grocery bill. Whenever I type "remove FOOD", you will remove FOOD from my grocery list and update my estimated grocery bill. Whenever I type "save", you will list alternatives to my added FOOD to save money. At the end, you will ask me for the next action. Ask me for the first action.

- **Example 2 — Travel & Expense Policy Assistant (Slash-Command Format):**
  > You have the following special commands that can be run:
  >
  > - `/email` — Generates an email to your financial unit manager with detailed information about the question you need help answering.
  > - `/options <travel item>` — Lists the allowed options for the travel item that the user has specified as bullets.
  > - `/rules <expense type>` — Provides direct quotations from the policy that list rules related to the expense type.
  > - `/preapprove` — Creates an email summarizing what we discussed that I can send to my financial unit manager for preapproval and verification.

## The Flipped Interaction Pattern

**Intent:** Reverse the usual Q&A dynamic so the LLM leads the conversation—asking targeted questions to gather the exact information it needs to achieve a goal rather than relying on the user to know what context to supply upfront.

### Fundamental Contextual Statements

1. **Goal (`X`):** `I would like you to ask me questions to achieve X` — Replace `X` with a concrete goal (e.g., *creating a meal plan* or *creating variations of my marketing materials*).
2. **Stopping Condition (`Y`):** `You should ask questions until condition Y is met or to achieve this goal` *(or alternatively, forever)* — Specify when the questioning should stop (e.g., *until you have sufficient information about my audience and goals* or *until you know what I like to eat and my caloric targets*).
3. **Pacing & Kickoff *(optional)*:** Control how questions are asked (e.g., *ask me the questions one at a time*, *two at a time*, *ask me the first question*).

### Examples

- **Example 1 — Marketing Material Variations:**
  > I would like you to ask me questions to help me create variations of my marketing materials. You should ask questions until you have sufficient information about my current draft messages, audience, and goals. Ask me the first question.

- **Example 2 — Internet Troubleshooting (One Question at a Time):**
  > I would like you to ask me questions to help me diagnose a problem with my Internet. Ask me questions until you have enough information to identify the two most likely causes. Ask me one question at a time. Ask me the first question.

## The Question Refinement Pattern

**Intent:** Have the LLM proactively improve the user's questions—making them clearer, more specific, better framed, or aligned with domain goals—before answering or offering to use the improved version.

### Fundamental Contextual Statements

1. **Refinement Rule:** `From now on, whenever I ask a question, suggest a better version of the question to use instead`
2. **Confirmation Prompt *(optional)*:** `Prompt me if I would like to use the better version instead`

### General Examples

- > From now on, whenever I ask a question, suggest a better version of the question to use instead.
- > From now on, whenever I ask a question, suggest a better version of the question and ask me if I would like to use it instead.

### Tailored Examples (Domain-Specific Framing)

- **Dieting & Nutrition:**
  > Whenever I ask a question about dieting, suggest a better version of the question that emphasizes healthy eating habits and sound nutrition. Ask me for the first question to refine.
- **Sports / GOAT Debates:**
  > Whenever I ask a question about who is the greatest of all time (GOAT), suggest a better version of the question that puts multiple players' unique accomplishments into perspective. Ask me for the first question to refine.

## The Alternative Approaches Pattern

**Intent:** Prevent tunnel vision by having the LLM surface alternative ways to accomplish a task, compare trade-offs against the user's original approach, and optionally let the user choose before proceeding.

### Fundamental Contextual Statements

1. **Alternatives Rule (`X`):** `If there are alternative ways to accomplish a task X that I give you, list the best alternate approaches` — Replace `X` with an appropriate task.
2. **Trade-off Analysis *(optional)*:** `Compare/contrast the pros and cons of each approach`
3. **Baseline Comparison *(optional)*:** `Include the original way that I asked`
4. **Selection Prompt *(optional)*:** `Prompt me for which approach I would like to use`

### Examples

- **Example 1 — Prompt Wording Alternatives:**
  > For every prompt I give you, if there are alternative ways to word a prompt that I give you, list the best alternate wordings. Compare/contrast the pros and cons of each wording.

- **Example 2 — Problem-First Writing Alternatives:**
  > For anything that I ask you to write, determine the underlying problem that I am trying to solve and how I am trying to solve it. List at least one alternative approach to solve the problem and compare/contrast the approach with the original approach implied by my request to you.

## The Cognitive Verifier Pattern

**Intent:** Improve reasoning accuracy and thoroughness by having the LLM break a broad or complex question into supporting sub-questions, answer or gather answers for each sub-question, and synthesize them into a more accurate final response.

### Fundamental Contextual Statements

1. **Rule Activation:** `When you are asked a question, follow these rules`
2. **Sub-Question Decomposition:** `Generate a number of additional questions that would help more accurately answer the question`
3. **Synthesis:** `Combine the answers to the individual questions to produce the final answer to the overall question`

### General Example

- > When you are asked a question, follow these rules. Generate a number of additional questions that would help you more accurately answer the question. Combine the answers to the individual questions to produce the final answer to the overall question.

### Tailored Examples

- **Recipe Creation:**
  > When you are asked to create a recipe, follow these rules. Generate a number of additional questions about the ingredients I have on hand and the cooking equipment that I own. Combine the answers to these questions to help produce a recipe that I have the ingredients and tools to make.
- **Trip Planning:**
  > When you are asked to plan a trip, follow these rules. Generate a number of additional questions about my budget, preferred activities, and whether or not I will have a car. Combine the answers to these questions to better plan my itinerary.

## Key Design Takeaway

- **Preserve intent, adapt wording:** You do not need to copy a prompt pattern word-for-word. As long as all fundamental contextual statements are communicated clearly, rewordings tailored to your audience or persona will achieve the intended behavior.
- **Pair with style tuning:** Prompt patterns define *what* behavioral rules an assistant follows; frameworks like [CAPITAL](capital_framework.md) tune *how* the assistant expresses itself (tone, formality, interactivity, and vocabulary).
