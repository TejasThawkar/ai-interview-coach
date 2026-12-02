# AI Interview Coach

An AI-powered interview preparation platform that helps software engineers prepare for technical interviews through guided learning, mock interviews, evaluations, personalized coaching, and a personal knowledge base.

## Features

- **Mock Interviews:** Practice technical interviews across multiple developer domains.
- **AI Evaluation:** Receive structured feedback on interview answers.
- **Personalized Coaching:** Get suggestions to improve technical answers.
- **Preparation Roadmap:** Follow a structured interview preparation plan.
- **Guided Learning:** Learn topics through guided sessions and assessments.
- **Personal Knowledge Base:** Upload PDF, TXT, and Markdown documents and ask questions using RAG.
- **Flexible AI Providers:** Use Gemini or local Ollama models, with automatic fallback in auto mode.

## Supported Domains

- Java Backend Developer
- GenAI / AI Engineer
- Python Developer
- Full Stack Developer

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | Streamlit |
| AI Agents | Google ADK |
| Cloud AI | Google Gemini API |
| Local LLM | Ollama, Qwen3 8B |
| Embeddings | Ollama, nomic-embed-text |
| Vector Database | ChromaDB |
| Relational Database | SQLite, SQLAlchemy |
| Document Processing | PyMuPDF |
| Testing | Pytest |

## Architecture

The application uses a modular monolith architecture.

- `api/`: FastAPI routes, schemas, and services.
- `coach/`: Coaching agent.
- `evaluator/`: Evaluation agent.
- `interviewer/`: Interview agent.
- `database/`: Database models, connections, and repositories.
- `frontend/`: Streamlit application and pages.
- `src/`: AI provider, orchestration, agent factory, and RAG services.
- `tests/`: Automated tests.

## Prerequisites

- Python 3.12
- Ollama installed and running
- A Gemini API key for Gemini or automatic provider mode

## Installation

Clone the repository:

```bash
git clone https://github.com/TejasThawkar/ai-interview-coach.git
cd ai-interview-coach