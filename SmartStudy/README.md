# SmartStudy

**Agentic AI-Based Personalized Learning Assistant**

*Small steps. Big discoveries.*

Designed and developed by **Labiba Ghani**

Academic AI Project | 2026

<p align="center">
  <img src="assets/mascot/light/studying.png"
       alt="Scribble, the SmartStudy book mascot"
       width="180">
</p>

## Overview

SmartStudy is an agentic AI-based personalized learning
assistant designed to help students understand academic
concepts, study textbooks, practise questions, identify
learning weaknesses and organize their revision.

The application combines language-model generation with
deterministic learning services, document retrieval,
persistent learning memory and verified agentic workflows.

Rather than operating solely as a conversational chatbot,
SmartStudy can select and execute specialized learning
tools, retrieve recorded learning information and generate
personalized study recommendations and schedules.

Its original Cozy Academic x Playful Minimalism interface
features Scribble, the book mascot, alongside Cozy Morning
and Midnight Library appearance themes.

## Problem statement

Students often rely on separate applications for academic
explanations, textbook study, quizzes, progress tracking
and revision planning.

General-purpose AI assistants can provide useful
explanations, but may lack structured learning records,
consistent personalization, document-specific grounding
and reliable execution of learning-related tasks.

SmartStudy addresses these problems by integrating
academic assistance, assessment, learning analytics and
personalized planning into a unified learning environment.

## Project objectives

- Provide accessible academic explanations and contextual
  follow-up assistance.
- Support textbook-based learning through retrieval-augmented
  generation.
- Generate structured quizzes with validation and feedback.
- Adapt practice difficulty using recorded performance.
- Maintain persistent learning history and document storage.
- Identify revision priorities using available learning evidence.
- Generate personalized study plans and daily schedules.
- Demonstrate reliable agentic tool selection and execution.
- Provide a consistent, approachable learning interface.
- Evaluate system reliability and document AI limitations.

## Key features

| Feature | Description |
| --- | --- |
| AI Assistant | Academic explanations and contextual follow-ups |
| Agentic workflows | Intelligent tool selection, planning and verified execution |
| Persistent bookshelf | Store, search, open, rename, download and delete saved PDFs |
| Document-grounded assistance | Retrieve relevant textbook content with source attribution |
| Multi-book search | Search across saved documents using query decomposition |
| Quiz generation | General and PDF-based multiple-choice questions |
| Adaptive learning | Select difficulty using available learning performance |
| Quick practice | Individual questions with recorded feedback |
| Continuous practice | Structured sessions with 5, 10, 15 or 20 questions |
| Learning analytics | Performance trends, activity and practice-mode comparisons |
| Learning history | Persistent records of learning interactions |
| Personalized recommendations | Evidence-aware revision priorities |
| Study planner | Personalized time allocation and daily schedules |
| Dual AI providers | Groq cloud inference and Ollama local inference |
| Appearance settings | Cozy Morning and Midnight Library themes |

The complete implementation inventory contains 60
documented feature entries.

See [Final Feature Inventory](docs/feature-inventory.md)
for implementation evidence and feature classifications.

## Agentic AI architecture

SmartStudy uses a hybrid approach that combines
language-model reasoning with deterministic application
logic.

The agent architecture includes:

- Academic request routing.
- Contextual follow-up resolution.
- Request-specific workflow analysis.
- Hybrid workflow planning and execution.
- Tool authorization and argument validation.
- Execution guards and duplicate-call prevention.
- Workflow completion verification.
- Verified learning-result formatting.
- Bounded retries and provider error handling.

This approach reduces unnecessary model calls and limits
dependence on generated reasoning for structured learning
statistics, recommendations and study schedules.

### Registered agent tools

| Tool | Responsibility |
| --- | --- |
| `get_student_progress` | Retrieve student learning progress |
| `get_study_tips` | Provide study guidance |
| `get_quiz_performance_summary` | Summarize quiz performance |
| `get_learning_activity_summary` | Summarize learning activity |
| `get_quiz_performance_trend` | Analyze performance trends |
| `get_personalized_recommendations` | Retrieve revision recommendations |
| `get_learning_topic_assessment` | Assess topic performance |
| `get_adaptive_quiz_plans` | Produce adaptive quiz plans |
| `get_topic_quiz_difficulty` | Determine topic difficulty |
| `get_personalized_study_plan` | Generate personalized study plans |
| `get_daily_study_schedule` | Generate daily study schedules |

### Example agentic requests

- Explain the difference between BFS and DFS.
- Show my quiz performance and identify my weakest topic.
- Recommend what I should revise based on my learning history.
- Create a 60-minute study plan for my weak topics.
- Analyze my progress and generate a personalized revision plan.

The availability and usefulness of personalized results
depend on the learning records available to the application.

## Document-based learning

SmartStudy provides a persistent personal bookshelf that
retains uploaded PDF textbooks across application restarts.

Document capabilities include:

- SQLite-backed PDF storage.
- SHA-256 duplicate detection.
- Persistent extracted text and retrieval chunks.
- Book search, opening, renaming, downloading and deletion.
- TF-IDF retrieval with cosine similarity.
- Academic query normalization and decomposition.
- Document and page attribution.
- Grounding and citation validation.
- Partial answers when only part of a request is supported.
- Quiz generation from reopened saved documents.

The AI Assistant supports three study modes:

| Mode | Purpose |
| --- | --- |
| General AI Assistant | Academic assistance without a selected textbook |
| Study Active Book | Study the currently selected document |
| Search My Bookshelf | Retrieve relevant material across saved books |

Image-only or scanned PDFs may not contain extractable
text and therefore may not support document retrieval.

## Application interface

SmartStudy provides nine application pages organized into
three navigation groups.

| Group | Page | Purpose |
| --- | --- | --- |
| Workspace | Home | Learning overview and quick actions |
| Workspace | AI Assistant | Academic and agentic assistance |
| Workspace | Study Documents | Persistent bookshelf and document study |
| Workspace | Quiz Center | Quiz generation and practice sessions |
| My Learning | Learning Analytics | Performance and activity analysis |
| My Learning | Recommendations | Personalized revision priorities |
| My Learning | Study Planner | Personalized study schedules |
| My Learning | Learning History | Previous learning interactions |
| Preferences | Settings | Provider and appearance preferences |

### Appearance

| Cozy Morning | Midnight Library |
| --- | --- |
| Light academic appearance | Dark academic appearance |
| Warm, approachable visual identity | Low-light study environment |

The interface uses reusable components, centralized design
tokens, illustrations and Scribble mascot artwork.

## Technology stack

| Technology | Responsibility |
| --- | --- |
| Python 3.14 | Application and business logic |
| Streamlit 1.65.0 | Interactive user interface |
| SQLite | Local persistent storage |
| Groq | Cloud language-model inference |
| Ollama | Local language-model inference |
| PyMuPDF | PDF text extraction |
| scikit-learn | TF-IDF and similarity-based retrieval |
| pandas and NumPy | Data processing and analytics |
| Altair | Data visualization |
| Pillow | Image processing |
| python-dotenv | Environment configuration |
| pytest 9.2.0 | Automated testing |
| coverage 7.17.5 | Test coverage measurement |

The development environment uses Python 3.14.6.
Dependency versions are recorded in the requirements files.

## System architecture

SmartStudy follows a modular architecture with separation
of concerns between presentation, business logic,
agentic intelligence and persistence.

```mermaid
flowchart TD
    A[Student] --> B[Streamlit UI]
    B --> C[Application Services]
    C --> D[Agentic AI Layer]
    D --> E[Groq or Ollama]
    D --> F[Registered Learning Tools]
    F --> C
    C --> G[Database Repositories]
    G --> H[(SQLite Database)]
    C --> I[PDF Retrieval and Grounding]
    I --> G
    I --> E
```

### Repository structure

```text
SmartStudy/
|-- app.py
|-- agent/
|-- assets/
|-- database/
|-- docs/
|-- evaluation/
|-- services/
|-- tests/
|-- tools/
|-- ui/
|-- .streamlit/
|-- .env.example
|-- requirements.txt
|-- requirements-dev.txt
`-- README.md
```

| Layer | Responsibility |
| --- | --- |
| `app.py` | Application entry point |
| `ui/` | Presentation, navigation and session state |
| `services/` | Application and learning business logic |
| `agent/` | AI routing, planning, execution and verification |
| `tools/` | Tool registry, schemas and argument validation |
| `database/` | Repositories, persistence and migrations |
| `evaluation/` | AI and workflow evaluation |
| `tests/` | Automated regression tests |
| `assets/` | Mascot and illustration resources |
| `docs/` | Technical and user documentation |

See [Technical Architecture](docs/architecture.md)
and [Database Design](docs/database-design.md).

## Getting started

### Prerequisites

- Python 3.14.
- Git.
- A compatible web browser.
- A Groq API key or a configured Ollama installation.

The following instructions use Windows PowerShell.

### 1. Clone the repository

```powershell
git clone https://github.com/labiba-ghani/Artificial-Intelligence.git
cd Artificial-Intelligence/SmartStudy
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Prepare environment configuration

```powershell
Copy-Item .env.example .env
```

Do not overwrite an existing `.env` containing your
configuration.

### 5. Configure an AI provider

#### Groq

Obtain your own Groq API key and configure the following
variable in your local `.env` file:

```dotenv
GROQ_API_KEY=your_own_api_key
```

Never commit real API credentials to Git.

Groq is the recommended default provider based on
observed development responsiveness.

#### Ollama

Install and start Ollama on your computer.

The evaluated local model was `qwen2.5:3b`.

```powershell
ollama pull qwen2.5:3b
ollama list
```

The standalone provider service uses `openai/gpt-oss-20b`
for Groq and `qwen2.5:3b` for Ollama. Agent-specific
model settings may differ.

Ollama performance and reliability depend on the
configured model and available hardware resources.

### 6. Start SmartStudy

```powershell
streamlit run app.py
```

Open the local URL displayed by Streamlit, normally:

```text
http://localhost:8501
```

Choose your preferred AI provider in Settings.

The application manages its local database through
database initialization and migration services.

Independent installation does not require the
developer's personal learning records or saved PDFs.

## Testing

Install development dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

Run the automated regression suite:

```powershell
python -m pytest tests/ -q
```

Optional live-provider integration tests are separate
from the default deterministic regression suite.

### Verified Phase 14 regression baseline

| Metric | Result |
| --- | ---: |
| Collected test cases | 2,128 |
| Passed test cases | 2,122 |
| Failed test cases | 0 |
| Passed subtests | 95 |
| Optional integration skips | 6 |
| Collection errors | 0 |
| Execution time | 68.22 seconds |

Regression verification commit: `e517069`.

These results were recorded during Phase 14 and are not
a new Phase 15 regression run.

All executed deterministic tests passed. Skipped tests
are not counted as successful executions.

## AI evaluation

SmartStudy includes dedicated academic, agentic,
contextual, RAG, quiz and teacher-oriented evaluations.

Selected observed development results:

| Evaluation metric | Observed result |
| --- | --- |
| Groq RAG Recall@3 | 100% across 12 evaluation cases |
| RAG expected-status compliance | 91.67% |
| Quiz expected-outcome rate | 90% across 10 cases |
| Automated quiz topic match | 100% |
| Detected quiz duplicates | 0 in evaluated cases |
| Conditional quiz answer correctness | 87.5% |
| Strict unqualified quiz correctness | 75% |
| Contextual follow-up preservation | 5 of 5 evaluated follow-ups |
| Groq academic successful responses | 15 of 15 |
| Ollama academic successful responses | 14 of 15 |

These are development benchmark observations with
limited sample sizes, not independently established
general-purpose accuracy rates.

Successful response status, retrieval recall and
citation validity do not establish factual correctness.

The proposed 95% quiz correctness target was not
achieved. Overall academic accuracy and full semantic
grounding accuracy were not independently established.

See the [Phase 14 Evaluation Report](docs/phase-14-evaluation.md)
for methodology, measured results and limitations.

## Data persistence and privacy

SmartStudy stores learning history, practice sessions
and saved documents in a local SQLite database.

Implemented safeguards include:

- Tool authorization based on request intent.
- Tool argument and response validation.
- Context authorization checks.
- Selected-document scope enforcement.
- Grounding and citation validation.
- Sanitized tool execution logging.
- Safe provider error handling.
- Sensitive-file exclusions from version control.

Groq is a cloud provider. Information required for
inference may be transmitted to the configured provider.

Ollama supports local inference when appropriately
configured. Local inference does not imply that every
external dependency or installation operation is offline.

Do not upload confidential material without considering
the selected provider and applicable privacy requirements.

These safeguards do not constitute a comprehensive
independent security audit.

## Known limitations

- AI-generated explanations can contain factual,
  mathematical or reasoning errors.
- Generated quizzes may contain ambiguous questions or
  incorrect answers despite validation safeguards.
- Retrieval depends on document text quality.
- Citation validity does not guarantee complete
  semantic grounding.
- Personalized recommendations require sufficient
  learning evidence.
- Groq depends on service availability and API access.
- Ollama may experience slow responses, timeouts and
  generation failures.
- The latest optional Ollama PDF quiz evaluation
  failed semantic validation.
- Benchmark samples are limited.
- Educational effectiveness has not been established
  through a controlled student study.

SmartStudy is intended to assist academic learning,
not replace authoritative textbooks, teachers or
independent verification.

See [Known Limitations](docs/known-limitations.md)
for additional information.

## Documentation

- [Independent Installation and Configuration Guide](docs/installation-guide.md)

| Document | Purpose |
| --- | --- |
| [Feature Inventory](docs/feature-inventory.md) | Final implementation inventory |
| [Architecture](docs/architecture.md) | Technical system design |
| [Database Design](docs/database-design.md) | Persistence and schema |
| [User Guide](docs/user-guide.md) | Application usage |
| [Testing](docs/testing.md) | Verification and testing |
| [Known Limitations](docs/known-limitations.md) | Responsible use and limitations |
| [Roadmap](docs/roadmap.md) | Development milestones |
| [Phase 13 Completion](docs/phase-13-completion.md) | UI and architecture milestone |
| [Phase 14 Evaluation](docs/phase-14-evaluation.md) | Intelligence and reliability evaluation |
| [Phase 14A Completion](docs/phase-14a-completion.md) | Persistent document library |

## Development status

| Milestone | Status |
| --- | --- |
| Phases 1-12: Core development and agentic workflows | Complete |
| Phase 13: UI/UX and application structure | Complete |
| Phase 14: Intelligence, accuracy and reliability | Complete |
| Phase 14A: Persistent document library | Complete |
| Phase 15: Final documentation and delivery | In progress |

Phase 14 was completed on 19 December 2026.

All 20 planned Phase 14 development and evaluation
tasks were addressed. Database integrity and application
startup were verified.

Completion of development scope does not imply that
every proposed AI accuracy target was achieved.

## Author

**Labiba Ghani**

Academic AI Project, 2026.

SmartStudy - Small steps. Big discoveries.

## Teacher Demonstration

- [Teacher Demonstration and Evaluation Guide](docs/teacher-demo.md)
- [Technical Viva Preparation](docs/viva-guide.md)

## Final Phase 15 Verification

- 2,129 regression tests passed.
- 95 subtests passed.
- Six optional integration tests skipped.
- Zero regression failures.
- Executed test pass rate: 100%.
- Database integrity and persistent data preservation verified.
- Duplicate repository implementation removed safely.
- Current-source credential pattern review completed.

See [Final Repository Audit](docs/final-audit.md)
for verification scope and limitations.


## SmartStudy v1.0.0 Release

The agreed academic development scope is complete.

- Release version: SmartStudy v1.0.0.
- Final regression: 2,129 passed tests and zero failures.
- 95 subtests passed; six optional integration tests skipped.
- Independent fresh-clone installation verified.
- Original learning database and persistent books preserved.

See [Final Release Notes](docs/release-notes.md) for
submission contents, installation verification and remaining
limitations.

This release is intended for local academic demonstration,
not production cloud deployment.
