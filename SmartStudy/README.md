# SmartStudy

**Agentic AI-Based Personalized Learning Assistant**

*Small steps. Big discoveries.*

Designed and developed by **Labiba Ghani** — Academic AI Project, 2026.

## Overview
SmartStudy combines academic AI assistance, PDF-grounded retrieval, adaptive quizzes, persistent learning history, analytics, revision recommendations and personalized study planning. Its original Cozy Academic × Playful Minimalism interface features Scribble, the book mascot, and Cozy Morning and Midnight Library themes.

## Getting started (Windows)
```powershell
git clone https://github.com/labiba-ghani/Artificial-Intelligence.git
cd Artificial-Intelligence/SmartStudy
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```
Use Python 3.14 (development environment: 3.14.6). Enter your own Groq key in `.env`, or configure a running Ollama service with the models required by the implementation. Do not commit credentials. The standalone provider service uses `openai/gpt-oss-20b` and `qwen2.5:3b`; agent-specific model settings may differ.

## Technology
Python, Streamlit 1.65.0, SQLite, Groq, Ollama, PyMuPDF, scikit-learn TF-IDF, pandas, NumPy, Altair and Pillow. Development: pytest 9.2.0 and coverage 7.17.5.

## Documentation
- [Architecture](docs/architecture.md)
- [User Guide](docs/user-guide.md)
- [Database Design](docs/database-design.md)
- [Testing](docs/testing.md)
- [Known Limitations](docs/known-limitations.md)
- [Roadmap](docs/roadmap.md)
- [Phase 13 Completion](docs/phase-13-completion.md)

## Testing
Run `python -m pip install -r requirements-dev.txt` and `python -m pytest tests/ -q`. See the testing document for the verified results and limitations. Phase 14 remains planned.

## Phase 14A - Persistent Document Library

SmartStudy supports a persistent personal bookshelf that retains
uploaded PDF textbooks across application restarts.

Features include:

- Persistent PDF storage using SQLite.
- SHA-256 duplicate detection.
- Book search, opening, renaming, downloading and deletion.
- Restoration of extracted text and retrieval chunks.
- General AI Assistant, Study Active Book and Search My Bookshelf modes.
- Multi-book retrieval with query decomposition.
- Document-grounded answers with source and page attribution.
- Partial answers when only some requested topics are supported.
- Quiz generation from reopened saved books.

Verification: 1,171 automated tests and 95 subtests passed.

## Phase 14 - Intelligence, Accuracy and Reliability

Completed on 19 December 2026.

- 20 planned development and evaluation tasks addressed.
- 2,122 deterministic tests passed.
- 95 subtests passed.
- Six optional integration tests skipped.
- Zero deterministic regression failures.
- Database integrity and application startup verified.
- Hybrid agentic workflows and verified learning results.
- Improved RAG, adaptive quizzes and contextual memory.
- Documented AI accuracy and provider limitations.

See [Phase 14 Evaluation Report](docs/phase-14-evaluation.md)
for benchmark results, methodology and limitations.
