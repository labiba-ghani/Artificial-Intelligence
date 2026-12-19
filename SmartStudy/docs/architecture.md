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

---

## Final Technical Architecture

This section consolidates the architecture established
through Phase 14 and Phase 14A for independent project
evaluation and technical demonstration.

The diagrams describe conceptual responsibilities and
supported workflows. They are not exhaustive runtime
sequence traces.

### 1. Architectural principles

SmartStudy follows a modular architecture based on:

- Separation of presentation, business logic and persistence.
- Centralized AI provider integration.
- Hybrid deterministic and probabilistic reasoning.
- Explicit tool registration and authorization.
- Defensive validation and bounded error recovery.
- Persistent learning and document storage.
- Evidence-aware personalization.
- Reusable presentation components and design tokens.

### 2. System architecture

```mermaid
flowchart TD
    Student[Student] --> UI[Streamlit Presentation]
    Entry[app.py] --> UI
    UI --> State[Shared Session State]
    UI --> Services[Application Services]
    Services --> Agent[Agentic Intelligence]
    Services --> RAG[Document Retrieval]
    Services --> Quiz[Quiz and Adaptive Learning]
    Services --> Learning[Analytics and Study Planning]
    Agent --> Tools[Registered Learning Tools]
    Tools --> Learning
    Agent --> Providers[Groq or Ollama]
    RAG --> Providers
    Quiz --> Providers
    RAG --> Repository[Database Repositories]
    Quiz --> Repository
    Learning --> Repository
    Repository --> DB[(SQLite)]
```

The presentation layer delegates learning operations to
application services. The intelligence layer coordinates
agentic workflows and provider-based generation.

Database repositories isolate persistent storage operations
from the presentation layer.

### 3. Agentic intelligence workflow

```mermaid
flowchart TD
    Request[Student Request] --> Context[Context Resolution]
    Context --> Routing[Assistant Routing]
    Routing --> Analysis[Academic and Workflow Analysis]
    Analysis --> Direct{Direct Academic Request}
    Direct -->|Yes| Academic[Academic Generation]
    Direct -->|No| Planner[Hybrid Planner]
    Planner --> Supported{Supported Deterministic Plan}
    Supported -->|Yes| Executor[Hybrid Executor]
    Supported -->|No| ProviderAgent[Provider Agent]
    Executor --> Guard[Execution Guard]
    ProviderAgent --> Guard
    Guard --> Authorization[Tool Authorization]
    Authorization --> Validation[Argument Validation]
    Validation --> Registry[Tool Registry]
    Registry --> Results[Learning Tool Results]
    Results --> Verify[Workflow Verification]
    Verify --> Format[Verified Result Formatting]
    Academic --> Response[Structured Agent Response]
    Format --> Response
    Response --> UI[Display Result]
```

The hybrid planner recognizes explicitly supported
learning request structures. Deterministic workflows
reduce unnecessary language-model calls for structured
learning operations.

Requests outside supported deterministic structures
can use the provider-based agent workflow.

Execution guards, tool policies and argument validators
restrict inappropriate or invalid tool execution.

Workflow verification checks whether requested deliverables
have usable results. Verified formatting preserves
available learning statistics and communicates limitations.

Mixed requests can combine academic generation with
verified learning-tool results.

Implementation references:

- `agent/smartstudy_agent.py`
- `agent/hybrid_planner.py`
- `agent/hybrid_executor.py`
- `agent/workflow_analyzer.py`
- `agent/workflow_verifier.py`
- `agent/execution_guard.py`
- `agent/tool_policy.py`
- `agent/response_formatter.py`
- `services/mixed_response_service.py`
- `tools/tool_registry.py`

### 4. Retrieval-augmented generation pipeline

```mermaid
flowchart TD
    Question[Document Question] --> Context[Resolve Context]
    Context --> Scope[Selected Document Scope]
    Scope --> Decompose[Query Normalization and Decomposition]
    Decompose --> Retrieve[TF-IDF Retrieval]
    Chunks[Stored Searchable Chunks] --> Retrieve
    Retrieve --> Rank[Rank Relevant Passages]
    Rank --> Evidence{Usable Evidence}
    Evidence -->|No| Unsupported[Unsupported Response]
    Evidence -->|Yes| SourceContext[Source Identifiers and Context]
    SourceContext --> Provider[AI Provider]
    Provider --> Grounding[Citation Validation]
    Grounding --> Result[Grounded Response or Explicit Limitation]
    Result --> Display[Answer and Source Attribution]
```

SmartStudy uses sparse lexical retrieval based on TF-IDF
and cosine similarity rather than a neural embedding
database.

Academic notation normalization and query decomposition
support retrieval of technical terminology and explicit
multi-topic requests.

The library retriever builds a shared index across
selected searchable books. Retrieval-specific loading
avoids unnecessary loading of original PDF binary data
and redundant individual retrieval indexes.

Grounding checks validate citation syntax and source
identifiers. These checks reduce unsupported citation
generation but do not prove complete semantic correctness.

Implementation references:

- `services/rag_service.py`
- `services/rag_answer_service.py`
- `services/library_retrieval_service.py`
- `services/query_decomposition_service.py`
- `services/grounding_service.py`

### 5. Persistent document lifecycle

```mermaid
flowchart TD
    Upload[Upload PDF] --> Validate[Validate PDF and Filename]
    Validate --> Hash[SHA-256 Fingerprint]
    Hash --> Duplicate{Already Stored}
    Duplicate -->|Yes| Existing[Reuse Existing Document]
    Duplicate -->|No| Extract[PyMuPDF Text Extraction]
    Extract --> Chunk[Create Text Chunks]
    Chunk --> Save[Persist PDF and Processed Content]
    Save --> Library[Persistent Bookshelf]
    Existing --> Library
    Library --> Open[Open Saved Document]
    Library --> Rename[Rename Document]
    Library --> Download[Download Original PDF]
    Library --> Delete[Delete Document]
    Open --> Searchable{Searchable Text Available}
    Searchable -->|Yes| Retriever[Restore Retrieval Index]
    Searchable -->|No| Limited[Document Without Text Retrieval]
    Retriever --> Study[Document Study and Quiz Generation]
```

The document library retains original PDF bytes,
document metadata, extracted content and retrieval
chunks in SQLite.

Document fingerprints prevent duplicate storage.
Metadata-only listing avoids loading every saved PDF.

Opening a saved document restores its processed
content and reconstructs the retriever when searchable
text is available.

Deletion is an explicit library operation. The final
delivery process must not delete existing user documents.

Implementation references:

- `services/document_storage_service.py`
- `services/pdf_service.py`
- `services/text_service.py`
- `database/document_repository.py`
- `ui/components/bookshelf.py`

### 6. Quiz generation and evaluation

```mermaid
flowchart TD
    Request[Quiz Request] --> Settings[Topic and Difficulty]
    Settings --> Source{Quiz Source}
    Source -->|General| Generate[Structured AI Generation]
    Source -->|PDF| Retrieve[Retrieve Document Evidence]
    Retrieve --> Generate
    Generate --> Parse[Parse Structured Response]
    Parse --> Validate[Schema and Option Validation]
    Validate --> Quality[Topic and Quality Checks]
    Quality --> Semantic[Semantic Validation]
    Semantic --> Accepted{Valid Question}
    Accepted -->|No| Retry{Retry Available}
    Retry -->|Yes| Generate
    Retry -->|No| Error[Report Generation Failure]
    Accepted -->|Yes| Duplicate[Session Duplicate Check]
    Duplicate --> Present[Present Accepted Question]
    Present --> Answer[Student Answer]
    Answer --> Evaluate[Evaluate Answer]
    Evaluate --> Feedback[Feedback and Explanation]
    Evaluate --> Persist[Persist Evaluated Attempt]
```

Quiz generation combines structured model output with
deterministic validation and conservative semantic
checks.

The quality services identify detectable topic mismatch,
duplicate questions and recognizable ambiguity.

Continuous practice maintains session-level question
and answer state. Stable attempt identifiers and
database constraints help prevent duplicate persistence.

Validation cannot guarantee that every generated
question is academically correct.

Implementation references:

- `services/quiz_service.py`
- `services/quiz_quality_service.py`
- `services/quiz_semantic_service.py`
- `ui/quiz_session.py`
- `ui/quiz_persistence.py`
- `services/practice_session_service.py`

### 7. Adaptive learning workflow

```mermaid
flowchart TD
    History[(Recorded Quiz Attempts)] --> Aggregate[Topic Performance Aggregation]
    Aggregate --> Assess[Evidence-Aware Topic Assessment]
    Assess --> Recommendations[Revision Recommendations]
    Assess --> Difficulty[Adaptive Difficulty Selection]
    Recommendations --> Plans[Adaptive Quiz Plans]
    Difficulty --> Plans
    Plans --> Practice[Personalized Practice]
    Practice --> Evaluate[Evaluate Student Answer]
    Evaluate --> History
```

Adaptive learning uses recorded quiz performance rather
than unsupported assumptions about student ability.

Topic assessments consider available learning evidence.
Topics with insufficient attempts are not treated as
reliably weak or strong.

The resulting difficulty and revision recommendations
can guide subsequent practice.

This is evidence-aware adaptive learning, not a trained
student-knowledge prediction model.

Implementation references:

- `services/topic_aggregation_service.py`
- `services/weak_topic_service.py`
- `services/adaptive_learning_service.py`
- `services/adaptive_quiz_service.py`
- `services/recommendation_service.py`

### 8. AI provider architecture

```mermaid
flowchart TD
    Preference[Selected Provider] --> Agent[Agent Workflows]
    Preference --> Services[Generation Services]
    Agent --> Groq[Groq Agent Integration]
    Agent --> Ollama[Ollama Agent Integration]
    Services --> Shared[Standalone Provider Service]
    Shared --> Cloud[Groq Cloud Inference]
    Shared --> Local[Ollama Local Inference]
    Groq --> Cloud
    Ollama --> Local
    Cloud --> Response[Provider Response]
    Local --> Response
    Response --> Validation[Workflow-Specific Validation]
    Validation --> Result[Result or Explicit Failure]
```

SmartStudy supports both cloud and local inference.

The agent has provider-specific execution functions.
Other generation services can use the standalone
provider abstraction or their own workflow-specific
generation integration.

Groq is recommended for responsiveness based on
development observations.

Ollama offers a local inference alternative, but its
performance depends on model capability, hardware and
configuration.

Provider availability does not guarantee factual
accuracy or successful structured generation.

Implementation references:

- `services/ai_provider.py`
- `agent/smartstudy_agent.py`
- `agent/retry_handler.py`
- `agent/error_handler.py`
- `services/rag_answer_service.py`

### 9. Personalized learning and study planning

```mermaid
flowchart TD
    Activity[Learning Interactions] --> Memory[Learning History]
    Practice[Quiz Attempts] --> Memory
    Memory --> Analytics[Learning Analytics]
    Memory --> Assessment[Topic Assessment]
    Assessment --> Recommendations[Revision Priorities]
    Assessment --> Adaptive[Adaptive Quiz Plans]
    Recommendations --> Adaptive
    Adaptive --> Allocation[Study Time Allocation]
    Allocation --> Activities[Study Activity Selection]
    Activities --> Schedule[Daily or Multi-Day Schedule]
    Analytics --> Display[Personalized Learning Interface]
    Recommendations --> Display
    Schedule --> Display
    Display --> Revision[Student Revision]
    Revision --> Activity
```

Learning analytics summarize recorded performance and
activity.

Recommendation services use available topic-level
evidence to identify revision priorities.

Study planning services allocate requested time budgets
and select learning activities. Schedule progression
distributes activities across the requested period.

Personalization is based on recorded learning behavior.
Actual educational effectiveness has not been established
through a controlled student study.

Implementation references:

- `services/memory_service.py`
- `services/analytics_service.py`
- `services/weak_topic_service.py`
- `services/recommendation_service.py`
- `services/study_plan_service.py`
- `services/study_activity_service.py`

### 10. Presentation and session state

The Streamlit presentation layer contains nine application
pages, centralized navigation and reusable components.

Shared session state manages active provider preferences,
appearance preferences, active documents and quiz state.

The quiz persistence coordinator connects presentation
state with persistent practice services.

Temporary presentation state and persistent database
records have different lifecycles. Clearing active UI
state does not necessarily delete stored learning records.

The interface preserves the Cozy Morning and Midnight
Library themes and the Scribble mascot identity.

### 11. Architectural design decisions

| Decision | Justification | Trade-off |
| --- | --- | --- |
| Streamlit | Rapid Python-based interactive development | Less frontend control than a dedicated web framework |
| SQLite | Lightweight local persistence and independent installation | Limited suitability for large concurrent multi-user deployments |
| TF-IDF retrieval | Explainable, lightweight lexical retrieval | Limited semantic understanding of paraphrases |
| Hybrid agentic planning | Reliable execution of supported structured requests | Deterministic coverage depends on recognized request structures |
| Dual AI providers | Flexible cloud and local inference | Provider behavior and performance differ |
| Persistent PDF storage | Books remain available across restarts | Original PDFs increase local database storage |
| Structured quiz validation | Reduces detectable generation errors | Cannot guarantee complete academic correctness |
| Modular services | Improves maintainability and isolated testing | Requires coordination between multiple modules |

### 12. Reliability and security boundaries

The architecture incorporates:

- Request-specific tool authorization.
- Tool argument validation.
- Execution limits and duplicate-call prevention.
- Workflow completion verification.
- Context and document scope restrictions.
- Structured response validation.
- Bounded provider retries.
- Sanitized execution logging.
- Versioned database migrations.
- Persistent attempt deduplication.

These controls provide defense in depth. They do not
constitute proof of complete prompt-injection resistance,
perfect AI accuracy or independent security certification.

### 13. Supporting documentation

- [Final Feature Inventory](feature-inventory.md)
- [Database Design](database-design.md)
- [Phase 14 Evaluation](phase-14-evaluation.md)
- [Phase 14A Completion](phase-14a-completion.md)
- [Known Limitations](known-limitations.md)
- [Testing](testing.md)
