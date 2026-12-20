# SmartStudy - Technical Viva Preparation

This guide supports academic examination and technical
discussion of the implemented SmartStudy project.

Answers should be understood and explained naturally rather
than memorized word for word.

## 1. Project Fundamentals

### Q1. What is SmartStudy?

SmartStudy is an agentic AI-based personalized learning
assistant that integrates academic question answering,
document retrieval, adaptive quizzes, learning analytics,
revision recommendations and personalized study planning.

### Q2. What problem does your project solve?

Students frequently use disconnected tools for reading,
question answering, assessment and study planning.

SmartStudy brings these activities into one learning
environment using persistent learning evidence.

### Q3. What makes SmartStudy different from a normal chatbot?

A conventional chatbot mainly produces generated responses.

SmartStudy also retrieves saved documents, executes
authorized learning tools, calculates learning statistics,
stores learning records and creates structured study plans.

### Q4. What is the main contribution of your project?

The main contribution is integrating a hybrid agentic
architecture with document-grounded academic assistance
and evidence-aware personalized learning.

The contribution is the application architecture and its
integration, not the training of a new foundation model.

### Q5. Did you train your own language model?

No. SmartStudy integrates existing language models through
Groq and Ollama.

The development focuses on orchestration, retrieval,
validation, learning tools, persistence and the application.

### Q6. Who are the intended users?

Students who need academic explanations, document-based
study assistance, self-assessment and structured revision.

The current application is primarily a personal learning
prototype rather than a multi-user institutional platform.

## 2. Agentic AI and Intelligent Workflows

### Q7. What is agentic AI?

Agentic AI describes systems that can select and execute
actions to achieve requested objectives, rather than only
generating conversational text.

### Q8. Why is SmartStudy considered agentic?

It can analyze a request, identify required learning
operations, select authorized tools, execute workflows and
return verified application results.

### Q9. What is a hybrid agentic architecture?

It combines language-model generation with deterministic
application logic.

The model handles flexible academic language tasks, while
deterministic services handle trusted calculations and
structured learning operations.

### Q10. Why not rely entirely on an LLM?

Language models may hallucinate, miscalculate, select
irrelevant tools or return incomplete workflows.

Deterministic operations improve reliability for tasks such
as accuracy calculation precisely from recorded results.

### Q11. What is tool calling?

Tool calling allows the agent to request an application
function for a specific purpose.

Examples include retrieving quiz performance, identifying
revision topics and generating a study plan.

### Q12. How does the system select appropriate tools?

The request is analyzed to determine the intended learning
operations. Tool policies restrict execution to relevant,
authorized and validated actions.

### Q13. What is workflow verification?

Workflow verification checks whether requested deliverables
were actually attempted and successfully produced.

It helps prevent an incomplete workflow from being reported
as fully successful.

### Q14. How does SmartStudy prevent unnecessary tool execution?

The application uses intent-aware routing, tool policies,
argument validation and duplicate execution safeguards.

Direct academic requests do not automatically require access
to personal learning information.

### Q15. Explain a multi-step agentic workflow.

Consider a request to review quiz performance, recommend
revision topics and create a 60-minute study plan.

The system identifies the required operations, retrieves
learning evidence, computes recommendations, constructs the
schedule and verifies the resulting deliverables.

### Q16. Is the agent fully autonomous?

No. SmartStudy performs bounded, application-specific
operations in response to user requests.

It does not provide unrestricted autonomous system access.

## 3. Retrieval-Augmented Generation

### Q17. What is RAG?

Retrieval-Augmented Generation retrieves relevant external
information before generating a response.

In SmartStudy, the external information comes from saved
PDF document content.

### Q18. Explain the SmartStudy RAG pipeline.

1. Upload and process the PDF.
2. Extract readable text.
3. Divide text into searchable chunks.
4. Represent text using TF-IDF.
5. Rank relevant chunks for the query.
6. Provide retrieved evidence to the language model.
7. Return an answer with appropriate source attribution.

### Q19. What is TF-IDF?

Term Frequency-Inverse Document Frequency is a statistical
method that measures the importance of words in documents.

Terms appearing frequently in a document but less frequently
across the collection receive greater importance.

### Q20. What is cosine similarity?

Cosine similarity measures the similarity between two
vectors using their angle.

The standard formula is:

cosine(A, B) = (A dot B) / (norm(A) * norm(B))

For non-negative TF-IDF vectors, higher values generally
indicate greater lexical similarity.

### Q21. Why did you choose TF-IDF?

TF-IDF is interpretable, computationally inexpensive and
does not require an external embedding service.

It provides an appropriate baseline for an academic prototype
with local document retrieval.

### Q22. What are the limitations of TF-IDF?

TF-IDF relies primarily on term overlap.

It may struggle with synonyms, paraphrases, semantic
relationships and queries that use different terminology
from the source documents.

### Q23. Why not use neural embeddings or a vector database?

They could improve semantic retrieval, but would introduce
additional dependencies, computation and complexity.

SmartStudy uses a simpler retrieval architecture suitable
for its current scope. Semantic retrieval is future work.

### Q24. What is document chunking?

Chunking divides large documents into smaller searchable
segments so the retrieval system can identify relevant
passages instead of processing the entire document at once.

### Q25. Why is retrieval grounding important?

Grounding provides document evidence for generated answers
and reduces dependence on unsupported model knowledge.

It cannot guarantee that every generated statement is
semantically supported by that evidence.

### Q26. How does multi-book retrieval work?

The system searches eligible saved documents and retrieves
relevant chunks across the permitted bookshelf scope.

Query decomposition helps handle requests involving
multiple topics or documents.

### Q27. What happens when a document does not contain the answer?

The system is designed to identify insufficient evidence
and avoid unsupported source attribution.

The language model may still make errors, so this safeguard
is not an absolute guarantee.

### Q28. What about scanned PDFs?

PDF extraction depends on readable text content.

Scanned image-only PDFs without an extractable text layer
have limited search functionality. OCR enhancement is
a possible future improvement.

### Q29. Does a valid citation prove the answer is correct?

No. Source validity confirms that a referenced source
exists or is permitted, not necessarily that every generated
claim is correctly supported by it.

## 4. Database and Persistent Learning Memory

### Q30. Why use SQLite?

SQLite provides lightweight, local, file-based relational
storage without a separately managed database server.

It is suitable for SmartStudy's personal learning scope.

### Q31. What are the main database tables?

- learning_history
- practice_sessions
- documents

SQLite may also maintain internal system tables.

### Q32. What is learning memory in SmartStudy?

Learning memory consists of recorded learning interactions
and quiz outcomes that can be used for analytics,
recommendations and personalized planning.

It is distinct from temporary conversational context.

### Q33. How are documents stored persistently?

Saved documents contain PDF binary content, file metadata,
extracted text information and searchable chunks in SQLite.

The document repository manages persistent access.

### Q34. How are duplicate uploads prevented?

A SHA-256 content identifier is used to detect a previously
stored PDF with identical content.

Renaming the file does not change its underlying content.

### Q35. What is a database migration?

A migration updates the database schema while preserving
existing compatible data.

SmartStudy uses schema versioning, with version 3 verified
during the completed development and evaluation phases.

### Q36. Does restarting the application delete learning history?

No. Committed database records remain available across
application restarts.

Temporary interface or conversation state should not be
confused with persistent storage.

### Q37. How was database integrity checked?

The evaluation used SQLite integrity checks and foreign-key
validation.

The final Phase 14 verification reported no integrity errors
or foreign-key violations.

## 5. Quiz Generation and Personalized Learning

### Q38. How are AI-generated quizzes created?

The language model generates structured question data with
answer options, a designated correct answer and explanation.

Application-side validation checks the required structure
and additional quality constraints.

### Q39. Why is structured output important?

It allows the application to validate model responses and
render questions consistently instead of depending on
arbitrary free-text responses.

### Q40. How do you prevent invalid quizzes?

The application checks structure, answer options,
duplicate content and applicable semantic constraints.

Invalid generation may trigger bounded regeneration.

### Q41. Can you guarantee every generated answer is correct?

No. Structured validation and semantic safeguards reduce
errors but cannot establish perfect academic correctness.

### Q42. What is adaptive quiz difficulty?

Adaptive difficulty adjusts practice difficulty using
available evidence about the learner's performance.

The aim is to avoid presenting only questions of fixed
difficulty regardless of learning progress.

### Q43. How are recommendations personalized?

They use recorded quiz attempts and performance evidence
to identify suitable revision priorities.

Topics with insufficient evidence should not be confidently
classified as strong or weak.

### Q44. How is quiz accuracy calculated?

Accuracy = (correct answers / attempted answers) * 100

Zero-attempt cases must be handled without division by zero
or misleading performance statistics.

### Q45. How is a study plan personalized?

The application uses available learning evidence and the
requested time budget to construct structured study activities.

Deterministic scheduling preserves the allocated duration.

### Q46. Has SmartStudy been proven to improve student grades?

No. Its software behavior and learning functionality have
been evaluated, but a controlled educational effectiveness
study has not been completed.

## 6. Provider Integration

### Q47. Why support both Groq and Ollama?

Groq provides responsive hosted inference, while Ollama
offers a local inference alternative.

Supporting both reduces dependence on one deployment model.

### Q48. Is Groq itself the language model?

No. Groq provides inference infrastructure and an API
for accessing supported language models.

### Q49. Which models were used?

The standalone provider configuration uses
openai/gpt-oss-20b for Groq and qwen2.5:3b for Ollama.

Agent-specific configuration can differ. The current source
configuration should be checked before quoting a universal
model setting.

### Q50. Why is Groq recommended for demonstrations?

Development benchmarks showed substantially lower mean
response latency than the evaluated local Ollama setup.

### Q51. What are the main limitations of Ollama?

Response speed and reliability depend on hardware,
model capability and generation complexity.

Observed limitations included timeouts, academic errors
and structured quiz generation failures.

### Q52. Can SmartStudy operate completely offline?

Local inference with Ollama can support offline functionality
after its dependencies and models are installed.

Groq inference requires network connectivity.

Not every offline feature has been proven equally reliable.

## 7. Architecture and Software Engineering

### Q53. Why use Python?

Python provides a rich AI, document-processing and testing
ecosystem and supports rapid application development.

### Q54. Why use Streamlit?

Streamlit enables Python-based interactive applications
without requiring a separate frontend implementation.

Its limitations include reduced control over certain
frontend behaviors compared with custom web frameworks.

### Q55. What is separation of concerns?

It means assigning distinct responsibilities to different
software modules.

SmartStudy separates presentation, services, agent orchestration,
provider integration and database persistence.

### Q56. Why use repository modules?

Repository modules centralize persistence operations.

This reduces direct database coupling within UI and
business-logic modules and improves maintainability.

### Q57. Why use modular application services?

Services isolate reusable operations, simplify testing and
allow UI and agent workflows to share application logic.

### Q58. How does Streamlit session state differ from SQLite?

Session state manages temporary interactive application state.

SQLite stores committed records that should survive
application restarts.

### Q59. How does the project support maintainability?

It uses modular packages, centralized responsibilities,
automated regression tests, documentation and Git-based
development checkpoints.

### Q60. Why was Git used?

Git provides version history, traceability, recoverable
checkpoints and release tagging.

## 8. Security and Privacy

### Q61. How are API credentials protected?

Credentials are configured outside tracked application
source using environment configuration.

Sensitive local configuration should not be committed.

### Q62. How is prompt injection handled?

The system uses untrusted-content instructions, tool
authorization, validation and document-scope restrictions.

These are layered safeguards, not proof of complete
prompt-injection resistance.

### Q63. How are SQL injection risks reduced?

Repository operations use parameterized SQL queries for
applicable user-controlled values rather than constructing
queries through unsafe string concatenation.

### Q64. Is all learning information guaranteed to remain local?

No. The SQLite database is local, but requests using a
hosted provider may transmit relevant input, retrieved
content or learning context for inference.

Provider choice and data sensitivity must be considered.

### Q65. Is SmartStudy ready for unrestricted public deployment?

The current scope is an academic personal-learning
application.

Broader public deployment would require further assessment
of authentication, authorization, multi-user isolation,
operational monitoring and security.

## 9. Testing and Evaluation

### Q66. What types of testing were used?

The project includes unit tests, integration tests,
workflow tests, UI tests, database tests and live-provider
evaluation benchmarks.

### Q67. What were the final Phase 14 regression results?

- 2,122 passed tests.
- 95 passed subtests.
- Zero failed tests.
- Six skipped optional integration tests.

The optional skipped tests are not successful executions.

### Q68. What was the result of final UI polishing tests?

149 targeted regression tests passed during Phase 15.7.

These tests overlap with the broader regression suite and
must not be added to earlier totals as unique tests.

### Q69. Does a 100% executed regression pass rate mean the AI is 100% accurate?

No. Regression testing verifies expected software behavior.

AI factual correctness requires separate evaluation.

### Q70. What is Recall@3?

Recall@3 measures how much known relevant retrieval evidence
appears within the three highest-ranked results.

The exact reported value depends on the benchmark's
relevance labels and averaging method.

### Q71. What was the final RAG evaluation result?

The evaluated Groq RAG benchmark reported:

- Mean Recall@3: 100%.
- Expected-status compliance: 91.67%.

These results apply to a limited evaluation sample and
do not establish perfect semantic grounding.

### Q72. What was the final quiz accuracy result?

Manual benchmark review found 87.5% conditional designated
answer correctness, or 75% under strict unqualified review.

The proposed 95% answer correctness target was not achieved.

### Q73. What were the contextual follow-up results?

All five evaluated contextual follow-ups preserved the
intended topic or numerical context.

This was a limited sample and does not establish factual
correctness of every generated answer.

### Q74. How did Groq and Ollama compare?

The development academic benchmark recorded:

- Groq: 15 successful responses from 15 cases.
- Ollama: 14 successful responses from 15 cases.
- Mean latency: 10.926 seconds for Groq.
- Mean latency: 68.408 seconds for Ollama.

The results were not a fully controlled matched comparison
across every feature and final revision.

### Q75. What is the difference between deterministic tests and live AI tests?

Deterministic tests verify controlled software behavior
without depending on variable model outputs.

Live AI tests evaluate provider-dependent generation and
can vary across executions.

### Q76. What are the main evaluation limitations?

Limited benchmark samples, reused development cases,
incomplete independent academic evaluation, model variability
and the absence of controlled educational outcome studies.

## 10. Critical Discussion and Future Work

### Q77. What is the greatest technical limitation?

Reliable academic correctness remains a major limitation.

Retrieval, validation and deterministic workflows reduce
certain errors, but language models can still generate
incorrect or incomplete explanations.

### Q78. How could retrieval be improved?

Possible improvements include semantic embeddings,
hybrid lexical-semantic retrieval, reranking and improved
document chunking.

These changes should be evaluated rather than assumed
to improve every retrieval scenario.

### Q79. How could quiz accuracy be improved?

Potential improvements include independent answer validation,
better ambiguity detection, stronger domain-specific
evaluation and controlled benchmark datasets.

### Q80. How could the database architecture evolve?

A server-based relational database could be considered for
larger multi-user requirements.

Such a migration would require account isolation,
concurrency management and security design.

### Q81. What additional features could be developed?

- Optical character recognition for scanned PDFs.
- Semantic retrieval and reranking.
- Improved mathematical reasoning validation.
- Multi-user authentication and isolated learning profiles.
- Long-term educational effectiveness studies.
- Additional accessibility evaluation.

### Q82. What is the most important lesson from this project?

Intelligent systems benefit from combining flexible model
generation with deterministic application logic,
controlled execution, evidence and systematic evaluation.

AI capability and software reliability should be measured
and discussed separately.

## 11. One-Minute Project Introduction

My project is SmartStudy, an agentic AI-based personalized
learning assistant designed to integrate academic support
and independent learning activities into one application.

It combines language-model assistance, document-grounded
retrieval, adaptive quizzes, persistent learning records,
analytics, recommendations and personalized study planning.

Its hybrid architecture combines probabilistic AI generation
with deterministic application services to improve the
reliability of learning operations.

The project has undergone extensive automated regression
testing and live-provider evaluation. Remaining limitations
in academic correctness and local model reliability are
explicitly documented.

## 12. Important Viva Rules

- Explain what the project actually implements.
- Distinguish integration from training a foundation model.
- Do not claim perfect AI accuracy.
- Do not claim full semantic grounding accuracy.
- Do not combine overlapping regression totals.
- Explain the reason for each major technology choice.
- Use diagrams when discussing architecture.
- Demonstrate practical behavior when possible.
- Acknowledge unresolved limitations honestly.

## 13. Source Documentation

- [Feature Inventory](feature-inventory.md)
- [Architecture](architecture.md)
- [Database Design](database-design.md)
- [Testing](testing.md)
- [Phase 14 Evaluation](phase-14-evaluation.md)
- [Known Limitations](known-limitations.md)
- [Teacher Demonstration Guide](teacher-demo.md)
- [Final Repository Audit](final-audit.md)
