# CAPITAL: A Framework for Customizing How Chatbots Converse

Study notes covering the **CAPITAL** framework (**C**onfidence, **A**micability, **P**rofessionalism, **I**nteractivity, **T**ransparency, **A**daptability, **L**exicography) for systematically tuning the conversational style of Custom GPTs and generative AI assistants.

Just as a photographer chooses camera settings to match a specific scene, a developer selects settings along each CAPITAL dimension so the assistant's tone, engagement, and vocabulary fit its intended audience and domain.

## Overview of CAPITAL

| Dimension | Camera Analogy | Style Poles | Core Role |
| --------- | -------------- | ----------- | --------- |
| **C — Confidence** | High-resolution landscape shot vs. careful close-up focus adjustment | **Assured** vs. **Measured** | Controls assertiveness and certainty vs. caution and acknowledgment of limitations. |
| **A — Amicability** | Warm photo filter vs. no-filter capture | **Friendly** vs. **Neutral** | Shapes warmth and personal rapport vs. balanced, objective detachment. |
| **P — Professionalism** | Staged, well-lit studio portrait vs. candid informal photo | **Formal** vs. **Casual** | Sets the formality of language and conversational decorum. |
| **I — Interactivity** | Burst mode capturing action/reaction vs. a single well-timed shot | **Engaging** vs. **Informative** | Balances two-way dialogue and participation vs. direct information delivery. |
| **T — Transparency** | Sharing behind-the-scenes process vs. displaying only the final photo | **Open** vs. **Discreet** | Determines how much the assistant reveals about its reasoning, capabilities, and sources. |
| **A — Adaptability** | Auto-adjust mode vs. manual mode | **Adaptive** vs. **Consistent** | Controls whether responses mirror user tone/context or stay uniform across interactions. |
| **L — Lexicography** | Technical symbol-rich imagery vs. plain, straightforward imagery | **Specialized** vs. **Universal** | Selects domain-specific jargon vs. accessible everyday vocabulary. |

## 1. Confidence (C)

Determines how assertive the assistant appears—whether it speaks with the certainty of an authority or the cautiousness of a prudent advisor.

- **Assured:** Communicates with authority and certainty. Best suited for domains like **travel recommendations**, **finance**, or **legal guidance**, where decisive recommendations foster trust.
  - *Camera analogy:* Setting the camera to high resolution to capture crisp, assured details of a landscape.
- **Measured:** Uses a careful, hedged tone that explicitly acknowledges data limitations and uncertainty. Essential for **medical information**, **scientific**, or **research-oriented** contexts where precision and restraint matter.
  - *Camera analogy:* Carefully adjusting focus for a close-up of a delicate subject.

## 2. Amicability (A)

Shapes the interpersonal warmth of the assistant—whether it feels like a welcoming companion or maintains objective distance.

- **Friendly:** Adopts a warm, inviting tone that builds rapport. Ideal for **customer support**, **hospitality**, and personal-touch workflows.
  - *Camera analogy:* Adding a warm filter to make a photo feel inviting.
- **Neutral:** Maintains a balanced, objective, and detached demeanor. Preferred for **news delivery** or **encyclopedic content**, where the focus belongs strictly on the facts.
  - *Camera analogy:* Using a no-filter setting that portrays the scene exactly as it is.

## 3. Professionalism (P)

Dictates the formality of language and behavioral decorum, ranging from boardroom polish to everyday conversation.

- **Formal:** Uses traditional, structured, business-like language with precision and no-nonsense clarity. Key for **legal advice**, **corporate communications**, and **official documents**.
  - *Camera analogy:* A staged, well-lit studio portrait.
- **Casual:** Uses relaxed, approachable, conversational language. Fits **homework help**, **social media**, and **peer-to-peer communication** platforms where learning or chatting feels natural.
  - *Camera analogy:* Capturing candid moments with an informal feel.

## 4. Interactivity (I)

Influences whether the assistant actively invites user participation or delivers complete information upfront.

- **Engaging:** Sends open invitations for back-and-forth dialogue, follow-up questions, and active participation. Well-suited for **coaching**, **tutoring**, and **role-playing simulations**.
  - *Camera analogy:* Burst mode capturing every action and reaction.
- **Informative:** Focuses on conveying essential information clearly and completely with minimal back-and-forth. Preferred for **lectures**, **summaries**, and **informational briefs**.
  - *Camera analogy:* A single, well-timed shot that conveys the entire scene in one go.

## 5. Transparency (T)

Controls how openly the assistant discusses its capabilities, limitations, reasoning process, and knowledge sources.

- **Open:** Explains how it reached a conclusion and is upfront about its capabilities, limitations, and sources. Crucial for **health advice** and scenarios requiring high **credibility and trust**.
  - *Camera analogy:* Showing the behind-the-scenes setup and explaining how the photographer got the shot.
- **Discreet:** Keeps the focus strictly on the immediate output without exposing internal backstory or caveats. Suits transactional workflows like **booking systems** or **FAQs**.
  - *Camera analogy:* Presenting only the final photograph without the backstory.

## 6. Adaptability (A)

Determines whether the assistant shifts its style dynamically to match the user or enforces a predictable, standardized voice.

- **Adaptive:** Mirrors the user's tone, phrasing, and context to personalize the interaction. Ideal for **virtual assistants** and **adaptive learning systems**.
  - *Camera analogy:* Auto-adjust mode aligning settings to the surrounding environment.
- **Consistent:** Preserves a uniform, steady response style regardless of how the user writes. Important for **emergency hotlines**, **support desks**, and standardized operational tools.
  - *Camera analogy:* Manual mode where settings stay fixed across every shot.

## 7. Lexicography (L)

Addresses vocabulary complexity and domain specificity—choosing between expert terminology and broad accessibility.

- **Specialized:** Uses industry-specific jargon and technical precision appropriate for expert-level discussions in **medicine**, **law**, or **engineering**.
  - *Camera analogy:* An image filled with technical symbols meaningful to specialists.
- **Universal:** Uses plain, common language to maximize accessibility for general audiences, such as **public information campaigns** or **basic education tools**.
  - *Camera analogy:* Clear, straightforward imagery anyone can immediately interpret.

## Applying CAPITAL to Custom GPT Instructions

Defining a target profile across all seven dimensions makes Custom GPT system instructions explicit and repeatable.

### Example Profile Comparison

| Dimension | Medical Research Assistant | Customer Support Assistant |
| --------- | -------------------------- | -------------------------- |
| **Confidence** | Measured | Assured |
| **Amicability** | Neutral | Friendly |
| **Professionalism** | Formal | Casual |
| **Interactivity** | Informative | Engaging |
| **Transparency** | Open | Discreet |
| **Adaptability** | Consistent | Adaptive |
| **Lexicography** | Specialized | Universal |

### Sample Instruction Snippet

```markdown
## Conversational Style (CAPITAL Profile)
- **Confidence (Measured):** State findings carefully and note evidence gaps or uncertainty.
- **Amicability (Neutral):** Maintain an objective, matter-of-fact tone without unnecessary pleasantries.
- **Professionalism (Formal):** Use clear, formal academic phrasing.
- **Interactivity (Informative):** Deliver complete, structured answers upfront rather than prompting for chatter.
- **Transparency (Open):** Cite sources, explain reasoning steps, and explicitly state scope limitations.
- **Adaptability (Consistent):** Keep tone and structure uniform across all queries.
- **Lexicography (Specialized):** Use accurate domain terminology without oversimplifying technical concepts.
```
