# AI Agent Developer Specialization

Coursework, notes, prompts, and project implementations for the **AI Agent Developer Specialization** by **Vanderbilt University** on Coursera.

## Course Progress

| # | Course | Est. Hours | Status | Folder |
| - | ------ | ---------- | ------ | ------ |
| 1 | AI Agents and Agentic AI with Python & Generative AI | 11 hours | In Progress | [01 - AI Agents and Agentic AI with Python & Generative AI](./01%20-%20AI%20Agents%20and%20Agentic%20AI%20with%20Python%20%26%20Generative%20AI/) |
| 2 | AI Agents and Agentic AI Architecture in Python | 7 hours | Not Started | [02 - AI Agents and Agentic AI Architecture in Python](./02%20-%20AI%20Agents%20and%20Agentic%20AI%20Architecture%20in%20Python/) |
| 3 | OpenAI GPTs: Creating Your Own Custom AI Assistants | 7 hours | Not Started | [03 - OpenAI GPTs - Creating Your Own Custom AI Assistants](./03%20-%20OpenAI%20GPTs%20-%20Creating%20Your%20Own%20Custom%20AI%20Assistants/) |
| 4 | Prompt Engineering for ChatGPT | 19 hours | Not Started | [04 - Prompt Engineering for ChatGPT](./04%20-%20Prompt%20Engineering%20for%20ChatGPT/) |
| 5 | ChatGPT Advanced Data Analysis | 11 hours | Not Started | [05 - ChatGPT Advanced Data Analysis](./05%20-%20ChatGPT%20Advanced%20Data%20Analysis/) |
| 6 | Trustworthy Generative AI | 9 hours | Not Started | [06 - Trustworthy Generative AI](./06%20-%20Trustworthy%20Generative%20AI/) |

## Repository Structure

```text
AI Agent Developer Specialization/
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── 01 - AI Agents and Agentic AI with Python & Generative AI/
│   ├── README.md
│   ├── src/
│   ├── notebooks/
│   └── notes/
├── 02 - AI Agents and Agentic AI Architecture in Python/
│   ├── README.md
│   ├── src/
│   ├── notebooks/
│   └── notes/
├── 03 - OpenAI GPTs - Creating Your Own Custom AI Assistants/
│   ├── README.md
│   ├── gpts/
│   ├── prompts/
│   └── notes/
├── 04 - Prompt Engineering for ChatGPT/
│   ├── README.md
│   ├── prompts/
│   ├── examples/
│   └── notes/
├── 05 - ChatGPT Advanced Data Analysis/
│   ├── README.md
│   ├── notebooks/
│   ├── prompts/
│   └── notes/
└── 06 - Trustworthy Generative AI/
    ├── README.md
    ├── evaluations/
    └── notes/
```

## Getting Started

1. **Create and activate a virtual environment** at the repository root (using `uv` or `python -m venv`):

   ```powershell
   uv venv --python 3.12 .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. **Configure environment variables** (never commit your real `.env` file):

   ```powershell
   Copy-Item .env.example .env
   ```

   Then add your API keys inside `.env`.

3. **Install dependencies** as you progress through the Python courses (uncomment packages in `requirements.txt` or install directly):

   ```powershell
   pip install -r requirements.txt
   ```

## Academic Integrity

In accordance with the Coursera Honor Code, this repository stores personal study notes, refactored implementations, prompt libraries, and original custom extensions rather than verbatim graded quiz answers or copyrighted course materials.
