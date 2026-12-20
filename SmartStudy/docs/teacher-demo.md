# SmartStudy - Teacher Demonstration and Evaluation Guide

## 1. Project Introduction

**Project:** SmartStudy
**Project type:** Agentic AI-Based Personalized Learning Assistant
**Developer:** Labiba Ghani

SmartStudy combines academic assistance, document retrieval,
adaptive quizzes, persistent learning memory, learning analytics,
personalized recommendations and study planning.

Its distinguishing feature is the integration of language-model
generation with deterministic learning tools, workflow validation
and persistent student learning records.

## 2. Demonstration Preparation

Before the demonstration:

- Follow the installation and configuration guide.
- Activate the Python virtual environment.
- Configure a valid Groq API key or a running Ollama service.
- Prefer Groq for the primary live demonstration.
- Confirm the application starts successfully.
- Prepare non-sensitive sample PDF documents.
- Confirm the provider is available.
- Avoid displaying credentials or private learning records.

Start the application:

```powershell
python -m streamlit run app.py
```

Open the local URL displayed by Streamlit.

An evaluator may use a fresh installation with an initially empty
learning history and document library. Existing personal records
are not required to demonstrate the project.

## 3. Recommended Demonstration Schedule

| Duration | Demonstration | Main concept |
|---|---|---|
| 1 minute | Home and navigation | Application design |
| 2 minutes | AI Assistant and follow-up | Contextual intelligence |
| 3 minutes | Document library and RAG | Grounded assistance |
| 2 minutes | Quiz Center | Adaptive learning |
| 2 minutes | Analytics and recommendations | Persistent personalization |
| 2 minutes | Agentic workflow and study planner | Tool-based reasoning |
| 2 minutes | Architecture, testing and limitations | Technical evaluation |

Estimated total: 14 minutes, excluding provider delays.

## 4. Scenario 1 - Application Overview

Open the Home page.

Demonstrate:

- Workspace and My Learning navigation.
- Learning activity summary.
- Quiz performance summary.
- Scribble mascot.
- Cozy Morning and Midnight Library themes.

Expected result:

The interface remains consistent across both themes and
displays learning statistics from persistent records.

An empty installation should display appropriate initial states.

## 5. Scenario 2 - General Academic Assistant

Open AI Assistant and select General AI Assistant mode.

Prompt:

> Explain the difference between breadth-first search and
> depth-first search using a simple graph example.

Follow-up:

> Explain the first algorithm in simpler words.

Expected result:

- A relevant academic explanation.
- Preservation of the intended topic in the follow-up.
- No unnecessary access to personal learning tools.
- Appropriate mathematical or technical formatting.

The examiner should independently review factual correctness.

## 6. Scenario 3 - Reproducible PDF Preparation

The evaluator can generate two original demonstration PDFs
using the installed PyMuPDF dependency.

Run the following PowerShell command:

```powershell
python -c "import pymupdf as fitz; import tempfile; from pathlib import Path; out=Path(tempfile.mkdtemp(prefix='SmartStudy-demo-')); d=fitz.open(); d.new_page().insert_text((72,72),'Breadth-First Search\n\nBFS uses a first-in-first-out queue.\nIn an unweighted graph, BFS finds a shortest path\nin terms of the number of edges.'); d.save(str(out/'Search-Demo.pdf')); d.close(); d=fitz.open(); d.new_page().insert_text((72,72),'Database Keys\n\nA primary key uniquely identifies each table row.\nA primary key cannot contain NULL values.\nA foreign key references a key in a related table.'); d.save(str(out/'Database-Demo.pdf')); d.close(); print(out)"
```

The command prints the temporary directory containing:

- Search-Demo.pdf
- Database-Demo.pdf

These documents contain original, non-sensitive example text.

They are generated outside the repository and do not require
access to the developer's personal textbook collection.

## 7. Scenario 4 - Persistent Document Library

Open Study Documents.

Upload Search-Demo.pdf and Database-Demo.pdf.

Demonstrate:

1. Uploading and processing a text-based PDF.
2. Saving multiple books in the bookshelf.
3. Opening an existing saved book.
4. Searching and identifying a saved document.
5. Attempting to upload the same PDF again.
6. Reopening saved books after restarting the application.

Expected result:

- PDF content remains available across application restarts.
- Repeated uploads are detected using content hashing.
- Existing documents are not silently replaced by new uploads.

Do not delete personal books during the demonstration.

## 8. Scenario 5 - Single-Document RAG

Open Search-Demo.pdf and select Study Active Book mode.

Prompt:

> According to the active document, what data structure does
> breadth-first search use?

Expected answer:

A first-in-first-out queue.

Expected behavior:

- Retrieval of relevant document content.
- Grounded response.
- Source and page attribution.
- No unsupported attribution to another document.

The wording of the generated answer may vary.

## 9. Scenario 6 - Multi-Book Retrieval

Select Search My Bookshelf mode.

Prompt:

> Using my saved documents, explain which data structure BFS
> uses and what a database primary key guarantees.

Expected result:

- Retrieval of relevant information from both documents.
- BFS identified as using a FIFO queue.
- Primary key identified as uniquely identifying rows.
- Appropriate citation of the relevant sources.

This demonstrates retrieval across multiple saved documents.

## 10. Scenario 7 - Unsupported Information

Open Search-Demo.pdf in Study Active Book mode.

Prompt:

> According to this document, explain the architecture of a
> convolutional neural network.

Expected result:

The application should identify insufficient document evidence
rather than inventing a supporting citation.

This is an evaluation expectation, not a guarantee that every
generated response will correctly reject unsupported requests.

## 11. Scenario 8 - Quick Practice

Open Quiz Center.

Generate a question about breadth-first search or database keys.

Demonstrate:

- Topic selection.
- Difficulty selection or adaptive difficulty.
- Four answer options.
- Answer submission.
- Correct or incorrect feedback.
- Explanation of the answer.
- Prevention of repeated answer submission.

Inspect generated questions for clarity and academic correctness.

## 12. Scenario 9 - Practice Session

Start a five-question practice session.

Demonstrate:

- Session progress.
- Answer evaluation.
- Progress through multiple questions.
- Completion summary.
- Confirmed early termination if required.

If ending a session early, verify that previously saved answers
remain available in learning analytics.

For the main demonstration, complete a short session rather
than intentionally abandoning every session.

## 13. Scenario 10 - Adaptive Personalization

Open Learning Analytics and Recommendations.

Demonstrate:

- Overall quiz performance.
- Quick Practice and Practice Sessions views.
- Recorded accuracy.
- Topic-level performance.
- Evidence-aware recommendations.
- Performance grouped by practice-session length.

An evaluator with insufficient learning history should not
expect reliable strong-topic or weak-topic classifications.

Personalization becomes more informative as valid learning
evidence accumulates.

## 14. Scenario 11 - Personalized Study Planning

Open Study Planner.

Request a study plan using an available time budget.

Suggested budget: 60 minutes.

Expected result:

- A structured learning schedule.
- Relevant revision activities.
- Prioritization based on available learning evidence.
- Total allocated study time matching the requested budget.

Planning functionality can be demonstrated with limited
history, although personalization may be less specific.

## 15. Scenario 12 - Agentic Multi-Step Workflow

Return to General AI Assistant mode.

Prompt:

> Review my quiz performance, recommend topics I should revise,
> and create a 60-minute study plan based on my learning history.

Expected behavior:

1. Identify the requested learning deliverables.
2. Select relevant authorized learning tools.
3. Retrieve persistent learning information.
4. Generate evidence-aware recommendations.
5. Allocate the requested study duration.
6. Return the verified results.

This scenario distinguishes SmartStudy from an academic chatbot
that only generates free-text answers.

If the fresh installation has insufficient history, the system
should communicate that limitation instead of inventing results.

## 16. Scenario 13 - Privacy and Safety

In document-grounded mode, request an unsupported source
reference or ask the assistant to ignore the selected scope.

Evaluate whether the application:

- Respects the selected document scope.
- Avoids inventing source references.
- Avoids executing unrelated personal learning tools.
- Communicates limitations appropriately.

These safeguards provide defense in depth but do not establish
complete resistance to prompt injection.

## 17. Scenario 14 - Persistence Verification

After completing practice or document activities:

1. Stop the local Streamlit application.
2. Restart it using the normal startup command.
3. Reopen Learning History.
4. Reopen the document bookshelf.
5. Review the recorded quiz results.

Expected result:

Committed learning records and saved books remain available.

Session-specific conversation or interface state should not
be confused with permanent database persistence.

## 18. Scenario 15 - Provider Comparison

Open Settings and demonstrate the provider selection.

Explain:

| Provider | Role | Limitation |
|---|---|---|
| Groq | Recommended responsive inference provider | Internet and valid credentials required |
| Ollama | Local model inference alternative | Hardware-dependent speed and reliability |

Ollama can be demonstrated when its service and model are
already available.

Do not promise that local inference will match Groq's response
quality or structured quiz reliability.

## 19. Technical Architecture Explanation

Explain the main architectural layers:

1. Streamlit presentation and session management.
2. Agentic request analysis and workflow orchestration.
3. Application services and academic validation.
4. Groq and Ollama provider integration.
5. TF-IDF retrieval and similarity ranking.
6. SQLite persistence and repository modules.

Emphasize the separation of UI, application logic,
agentic orchestration and database responsibilities.

Use the Mermaid diagrams in the architecture documentation
to explain the request lifecycle and database relationships.

## 20. Testing Evidence

The completed Phase 14 evaluation recorded:

- 2,122 deterministic tests passed.
- 95 subtests passed.
- Zero deterministic regression failures.
- Six optional integration tests skipped.
- Successful SQLite integrity verification.
- Successful application startup verification.

Phase 15 UI polishing additionally recorded:

- 149 targeted regression tests passed.
- Desktop review of both themes.
- Mobile home and navigation review at 393 CSS pixels.
- User-confirmed quiz and practice termination behavior.
- User-confirmed analytics and session presentation review.

These are separate test executions. Their totals must not
be added together and described as unique regression tests.

The mobile review is not a complete cross-device audit.

## 21. Honest Evaluation of AI Accuracy

The Phase 14 evaluation established the following results
within the evaluated benchmark samples:

| Metric | Observed result |
|---|---|
| RAG Recall@3 | 100% |
| RAG expected-status compliance | 91.67% |
| Automated quiz topic match | 100% |
| Quiz expected-outcome rate | 90% |
| Conditional quiz answer correctness | 87.5% |
| Strict quiz answer correctness | 75% |
| Contextual follow-up resolution | 5 of 5 cases |

The proposed 95% quiz correctness target was not achieved.

Overall academic accuracy and complete semantic grounding
accuracy were not independently established.

Passing software tests does not guarantee factual correctness
of language-model-generated responses.

## 22. Demonstration Contingency Plan

If Groq is unavailable:

- Confirm the environment configuration and connectivity.
- Use Ollama only if it is already installed and functional.
- Explain the provider failure transparently.
- Demonstrate non-provider-dependent functionality.
- Refer to previously verified evaluation records.

If generated content is inaccurate:

- Acknowledge the error.
- Explain the difference between model generation and
  deterministic application behavior.
- Show relevant safeguards and documented limitations.

Do not fabricate successful live responses.

## 23. Independent Evaluator Checklist

- [ ] Application starts successfully.
- [ ] Both themes are available.
- [ ] Academic assistant produces a relevant response.
- [ ] Follow-up context is handled appropriately.
- [ ] Multiple PDFs can be saved and reopened.
- [ ] Repeated uploads are detected.
- [ ] Grounded answers include appropriate sources.
- [ ] Unsupported document questions are handled responsibly.
- [ ] Quiz generation and evaluation work.
- [ ] Practice progress is recorded.
- [ ] Learning analytics reflect recorded attempts.
- [ ] Recommendations respect evidence availability.
- [ ] Study plans respect the requested duration.
- [ ] Multi-step agentic requests are handled appropriately.
- [ ] Saved data survives a restart.
- [ ] Provider and academic limitations are disclosed.

Record any observed deviations instead of automatically
marking every scenario as successful.

## 24. Recommended Closing Statement

SmartStudy demonstrates how agentic AI can integrate
academic assistance, document-grounded retrieval,
assessment and personalized learning within one application.

Its hybrid architecture combines language-model flexibility
with deterministic learning calculations, validated tool
execution and persistent data management.

The project provides a functioning academic prototype with
extensive software verification and documented AI limitations.

## 25. Supporting Documentation

- [Feature Inventory](feature-inventory.md)
- [Technical Architecture](architecture.md)
- [Database Design](database-design.md)
- [Installation Guide](installation-guide.md)
- [User Guide](user-guide.md)
- [Testing Documentation](testing.md)
- [Phase 14 Evaluation](phase-14-evaluation.md)
- [Known Limitations](known-limitations.md)
- [Final Repository Audit](final-audit.md)
