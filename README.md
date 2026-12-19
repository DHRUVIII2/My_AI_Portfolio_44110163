# Generative AI Portfolio — Dhruv Satyawali

- **Name & Role:** Dhruv Satyawali (Software & Generative AI Developer)
- **Roll Number:** `44110163`
- **Course:** Generative AI Placement Training Programme (T.I.M.E.)
- **Live Mini-Project App:** [AI-31 Vocabulary Flashcard Builder (Streamlit Cloud)](https://myaiportfolio44110163-munbhyenwkfdrz4bffvzcp.streamlit.app/)
- **Project Report:** [`mini_Project_Documentation.pdf`](mini_Project_Documentation.pdf)

---

## Technical Skills

| Category | Skills & Technologies |
| --- | --- |
| **Languages** | Python, Java, SQL |
| **AI / LLM Tools** | Groq API (`openai/gpt-oss-20b`), Prompt Engineering (Role/Constraint Design, Few-Shot Prompting, JSON Schema Enforcement, Hallucination Auditing), Streamlit |
| **Data & Dev Tools** | Pandas, Git, GitHub, VS Code |

---

## Portfolio Directory

| Folder | Focus Area | Description |
| --- | --- | --- |
| [`2-Prompt-Templates/`](2-Prompt-Templates/prompt_templates.md) | Prompt Engineering & Audits | Contains 5 domain-specific prompt engineering transformations (SQL generation, Pandas validation, JSON flashcard extraction, bug diagnosis, and MCQ quiz generation) with documented failure modes, few-shot engineered prompts, and 10-point rubric scores. Also archives the original December 2026 prompt comparison, hallucination, and tokenization audit PDFs in [`original-pdfs/`](2-Prompt-Templates/original-pdfs/). |
| [`3-AI-Coding/`](3-AI-Coding/README.md) | AI-Assisted Coding & Debugging | Showcases an end-to-end AI coding workflow around [`flashcard_validator.py`](3-AI-Coding/flashcard_validator.py), comparing defective LLM-generated code against production-hardened Python. Documents root-cause debugging for Pandas `NaN` handling, markdown-fenced JSON parsing crashes, LLM counting errors, and polysemy drift false matches with runnable unit tests. |
| [`4-Productivity/`](4-Productivity/) | Workplace AI Productivity | Includes three standalone, human-reviewed workplace deliverables: a sprint review and architecture summary ([`meeting-summary.md`](4-Productivity/meeting-summary.md)), a stakeholder progress email ([`client-update-email.md`](4-Productivity/client-update-email.md)), and a 9-slide demo deck outline ([`presentation-outline.md`](4-Productivity/presentation-outline.md)). Each document reflects real technical decisions, metrics, and blockers encountered while building the AI-31 application. |
| [`mini_project/`](mini_project/README.md) | Capstone Mini-Project (AI-31) | Houses the complete **Vocabulary Flashcard Builder** built with Streamlit, Pandas, and the Groq API (`openai/gpt-oss-20b`), featuring strict 5-column CSV validation, `st.session_state` flip flashcards, meaning-mismatch flagging, shuffled MCQs, and CSV export. Includes the 100-word dataset, prompt registry, 10-case test log, and live Streamlit Cloud deployment configuration. |
| [`5-Reflection/`](5-Reflection/reflection.md) | Learning & Responsible AI Reflection | Presents a first-person reflection essay analyzing how my prompting strategy evolved from one-line requests to constraint-driven specifications with deterministic Python verification. Highlights key lessons on LLM failure modes, polysemy control, API key hygiene, and integrating AI responsibly into software engineering workflows. |
