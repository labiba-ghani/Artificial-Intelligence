# Architecture

## Layered design
```mermaid
flowchart TD
 U[Student] --> UI[Streamlit pages and components]
 UI --> A[Agent orchestration]
 UI --> S[Learning services]
 A --> T[Tool registry and validation]
 T --> S
 A --> P[Groq or Ollama]
 S --> P
 S --> R[Database repositories]
 R --> DB[(SQLite)]
 S --> F[PDF and TF-IDF retrieval]
```
The entry point is `app.py`. The `ui/` package manages navigation, presentation, theme, session state and workflow coordination. `agent/` handles orchestration, structured responses, execution guards, retry and logging. `tools/` defines registered tools, schemas and validation. `services/` contains business logic; `database/` owns persistence and migrations. Eleven learning tools were integrated by Phase 12.

## Agent workflow (conceptual)
```mermaid
flowchart TD
 Q[Academic request] --> V[Agent and execution safeguards]
 V --> M[Selected model]
 M --> C{Tool needed?}
 C -->|Yes| T[Validate tool arguments]
 T --> E[Execute learning tool]
 E --> M
 C -->|No| F[Format structured response]
 F --> U[Display response]
 F --> H[Save eligible learning interaction]
```
Structured success, partial and failure responses support controlled error handling. This diagram describes the intended high-level flow, not a guarantee of correct model decisions.

## Document retrieval
```mermaid
flowchart LR
 P[PDF] --> E[PyMuPDF extraction] --> C[Text chunks] --> T[TF-IDF index]
 Q[Question] --> R[Cosine similarity retrieval]
 T --> R --> A[AI answer with retrieved context] --> S[Answer and sources]
```
Retrieval is lexical, not neural embedding search. Source display does not prove every generated claim is grounded.

## State and security
Visible conversation, active document, quiz and planner state are session-based. SQLite stores eligible interactions and practice metadata. Credentials are environment-based; tool validation, parameterized database access, retry safeguards and configurable topic logging reduce risk. These controls are not an independent security audit.

## Phase 14A - Persistent Document Library

The document library follows the existing separation of concerns.

### Database layer

- database/document_repository.py
- database/migrations.py

Responsible for persistent PDF storage, metadata, extracted text,
retrieval chunks and document management operations.

### Service layer

- services/document_storage_service.py
- services/library_retrieval_service.py
- services/query_decomposition_service.py
- services/assistant_service.py
- services/rag_service.py
- services/rag_answer_service.py

The retrieval workflow combines selected document chunks into a
shared TF-IDF index. Query decomposition and normalized query
variants improve retrieval for multi-topic academic questions.

Round-robin result merging distributes retrieved evidence across
supported question topics.

The answer-generation service receives retrieved passages and
source metadata, including document names and page numbers.

### Presentation layer

- ui/components/bookshelf.py
- ui/components/assistant_study_mode.py
- ui/components/chat.py
- ui/pages/documents.py
- ui/pages/assistant.py
- ui/styles/documents.css

The existing Cozy Morning and Midnight Library themes are preserved.

Closing an active book clears temporary document state without
deleting its persistent library record.

## Phase 14 - Intelligence and Reliability Architecture

Phase 14 introduces a hybrid intelligence architecture
combining language-model generation with deterministic
planning, execution and validation.

The agent layer handles intent analysis, tool policy,
workflow verification, execution guards and grounded
response formatting.

The service layer handles academic routing, document
retrieval, citation validation, quiz quality, contextual
resolution, adaptive learning and personalized planning.

The database layer remains responsible for persistence,
integrity and transactional data operations.

The UI layer manages presentation, interaction state
and user-facing feedback.

Groq and Ollama remain interchangeable generation
providers, while deterministic learning workflows
operate independently of provider reasoning.

See [Phase 14 Evaluation Report](phase-14-evaluation.md)
for verified results and known limitations.
