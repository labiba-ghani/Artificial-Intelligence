# Testing and verification

69 automated test modules were reported at the Phase 13 milestone.

```powershell
python -m pip install -r requirements-dev.txt
python -m compileall -q agent database services tools ui tests app.py
python -m pytest tests/ -q --tb=short --durations=10
python -m coverage run -m pytest tests/
python -m coverage report
```
Coverage commands are optional; no new coverage percentage was measured at this milestone. Live provider tests may require credentials and available models. Experimental scripts outside `tests/` are excluded from the verified regression command.

## Verification results
| Check | Result |
|---|---|
| Final regression | Approximately 1,093 passed (leading digit truncated in supplied output; confirm exact count) |
| Subtests | 95 passed |
| Duration | 185.47 seconds |
| Browser checklist | 16/16 reported passed |
| Database integrity | ok |
| Foreign key violations / duplicate attempts | 0 / 0 |
| Git synchronization | 0 ahead, 0 behind at commit 1f21364 |

Tests cover agent orchestration, tools, retrieval, quiz scoring, adaptive learning, persistence, migrations, analytics, recommendations, planning, session state and UI integration. Browser checks included light/dark themes, mobile navigation, chat, math formatting, prompt prefilling and quiz confirmation.

Regression success is not proof of factual AI correctness. Phase 14 will use defined benchmarks and explicit scoring criteria.

## Phase 14A - Persistent Document Library

### Automated regression results

| Metric | Result |
|---|---|
| Tests passed | 1171 |
| Subtests passed | 95 |
| Reported failures | 0 |
| Execution time | 192.51 seconds |

### Manual verification

- Persistent storage across application restarts.
- Opening previously saved books without uploading again.
- Active book question answering.
- Multi-book retrieval and question answering.
- Multi-topic query decomposition.
- Source document and page attribution.
- Unsupported-topic rejection.
- Partial answers for partially supported questions.
- Rejection of a tested fake-citation request.
- Quiz generation from reopened books.
- Closing books without deleting persistent records.
- Preservation of existing learning history.
- Compatibility with light and dark themes.

The live multi-book evaluation used a MySQL handbook and
an artificial intelligence textbook.

The assistant successfully retrieved evidence from both books
when answering a combined MySQL and constraint satisfaction
problem question.

All seven final restart verification checks passed.

Passing regression tests does not establish universal factual
accuracy or complete hallucination prevention. Further
evaluation is planned in Phase 14.

## Final Testing and Evaluation

### 1. Evaluation Purpose

SmartStudy combines deterministic software components
with probabilistic language-model generation.

Evaluation therefore distinguishes software reliability,
AI response quality, retrieval performance, academic
correctness, usability and educational effectiveness.

Passing automated tests does not establish universal
academic correctness.

### 2. Testing Strategy

| Testing approach | Purpose |
| --- | --- |
| Unit testing | Verify individual functions and services |
| Integration testing | Verify interactions between components |
| Regression testing | Detect previously resolved failures |
| Database testing | Verify migrations, constraints and persistence |
| Agent testing | Verify tool selection, authorization and execution |
| Retrieval testing | Verify relevant evidence retrieval and source handling |
| Quiz testing | Verify structure, relevance and academic safeguards |
| UI testing | Verify interface behavior and session management |
| Security testing | Verify implemented authorization and validation controls |
| Live benchmarking | Evaluate actual AI provider behavior |
| Manual evaluation | Inspect academic correctness and usability |

Deterministic tests and live AI evaluations are reported
separately because provider responses can vary.

### 3. Test Module Inventory

| Primary filename-based category | Modules |
| --- | ---: |
| Agent and workflow | 20 |
| AI providers and academic quality | 11 |
| Document library and retrieval | 14 |
| Quiz and adaptive learning | 13 |
| Database and persistence | 7 |
| Analytics and personalization | 14 |
| UI and session management | 23 |
| Other supporting tests | 10 |
| Total | 112 |

This inventory counts test_*.py modules under tests/.

Categories are approximate and mutually exclusive for
inventory purposes. Individual modules may test multiple
application areas.

The inventory does not represent statement or branch
coverage percentages.

### 4. Running Regression Tests

Install development dependencies using the configured
virtual environment.

    python -m pip install -r requirements-dev.txt
    python -m pip check

Disable optional live integration tests for the standard
PowerShell regression run.

    Remove-Item Env:SMARTSTUDY_RUN_LIVE_TESTS -ErrorAction SilentlyContinue
    python -m pytest tests/ -q --tb=short

Run a specific test module when investigating a failure.

    python -m pytest tests/test_workflow_reliability.py -v

The final release regression should be executed after
all application modifications are completed.

### 5. Historical Regression Baseline

The final Phase 14 regression recorded:

| Metric | Result |
| --- | ---: |
| Collected test cases | 2128 |
| Passed test cases | 2122 |
| Failed test cases | 0 |
| Optional integration skips | 6 |
| Passed subtests | 95 |
| Collection errors | 0 |
| Execution time | 68.22 seconds |
| Exit code | 0 |
| Executed test pass rate | 100% |

Regression verification commit: e517069.

The six skipped integration tests were not counted
as successful executions.

Subtests are reported separately from collected
pytest test cases.

These results are historical evidence and are not
represented as a new Phase 15 regression run.

### 6. Agentic Workflow Evaluation

SmartStudy uses eleven registered learning tools.

The tested architecture includes:

- Academic request routing.
- Hybrid deterministic workflow planning.
- Tool authorization and argument validation.
- Duplicate tool execution prevention.
- Request-specific workflow verification.
- Verified learning-result formatting.
- Partial-result and failure handling.
- Bounded retries and defensive validation.

The earlier agentic benchmark returned four successful,
three partial and one failed response.

The later benchmark returned seven successful responses
and one expected invalid-request rejection.

These results demonstrate improvement in the evaluated
workflows, not unrestricted autonomous reasoning.

### 7. Academic Intelligence Evaluation

The academic evaluation includes artificial intelligence,
database systems, mathematics, machine learning and
software engineering questions.

The final targeted teacher retest recorded:

| Metric | Result |
| --- | ---: |
| Successful responses | 5 of 5 |
| Applicable expected-status checks | 4 of 4 |
| Unexpected tool calls | 0 |
| Mean latency | 6.035 seconds |

Manual inspection identified remaining academic errors
in DFS recursion depth, A* optimality explanations and
candidate-key minimality.

Successful response status is not equivalent to factual
correctness.

The proposed overall academic accuracy target of 95%
was not independently established.

### 8. Retrieval and Grounding Evaluation

Final Groq RAG benchmark:

| Metric | Result |
| --- | ---: |
| Evaluation cases | 12 |
| Expected-status matches | 11 |
| Expected-status compliance | 91.67% |
| Mean Recall@3 | 100% |
| Mean latency | 0.751 seconds |
| Unsupported-question rejections | 2 of 2 |

Recall@3 measures retrieval of relevant evidence among
the top three retrieved results.

The observed retrieval recall exceeded the proposed
90% target in the evaluated sample.

A tested fake-citation request did not produce the
requested nonexistent citation.

Some uncited or overgeneralized claims remained.

Retrieval recall, citation validity and claim-level
semantic correctness are different evaluation measures.

The proposed 95% semantic grounding target was not
independently established.

### 9. Quiz Intelligence Evaluation

Final Groq quiz benchmark:

| Metric | Result |
| --- | ---: |
| Evaluation cases | 10 |
| Generated quizzes | 8 |
| Rejected requests | 2 |
| Provider errors | 0 |
| Expected outcomes met | 9 |
| Expected-outcome rate | 90% |
| Automated topic match | 100% |
| Detected duplicates | 0 |
| Mean latency | 1.762 seconds |
| Conditional answer correctness | 87.5% |
| Strict answer correctness | 75% |

Seven of eight designated answers were correct when
accepting an implicit assumption in one A* question.

Six of eight were correct under strict unqualified
assessment.

The proposed 95% correctness target was not achieved.

Zero detected duplicates applies to the evaluated
sample and implemented detection method.

Remaining issues include ambiguous foreign-key
nullability, unexpected topic rejection and inconsistent
difficulty calibration.

### 10. Contextual Conversation Evaluation

The final Groq contextual benchmark recorded:

- Ten out of ten expected response statuses.
- Five out of five evaluated follow-ups preserving
  the intended topic or numerical context.
- Mean latency of 1.453 seconds.

Remaining issues included an incorrect intermediate
BFS queue state and overgeneralized database claims.

Correct context resolution does not guarantee factual
correctness of the generated answer.

### 11. Adaptive Learning and Personalization

Deterministic verification covers:

- Topic normalization.
- Quiz performance aggregation.
- Evidence-aware weak-topic assessment.
- Adaptive difficulty selection.
- Personalized recommendations.
- Exact study-time allocation.
- Progressive multi-day scheduling.
- Combined recommendation and planning workflows.

Insufficient evidence must not be interpreted as a
reliable classification of academic ability.

The application has not undergone a controlled study
demonstrating improved student learning outcomes.

### 12. AI Provider Evaluation

| Academic benchmark | Groq | Ollama |
| --- | ---: | ---: |
| Cases | 15 | 15 |
| Successful responses | 15 | 14 |
| Mean latency in seconds | 10.926 | 68.408 |

Groq is recommended for the initial demonstration
because of its observed responsiveness.

The evaluated Ollama model was qwen2.5:3b.

Ollama experienced timeouts, academic inaccuracies
and quiz generation failures.

The latest optional Ollama PDF quiz test failed
semantic validation.

Provider evaluations were conducted during development
and do not establish a fully controlled comparison
across all features and final revisions.

### 13. Performance Evaluation

| Benchmark | Earlier mean | Later mean | Reduction |
| --- | ---: | ---: | ---: |
| Agentic workflows | 22.504s | 0.815s | 96.38% |
| Contextual conversation | 11.102s | 1.453s | 86.91% |
| RAG answering | 0.953s | 0.751s | 21.20% |
| Quiz generation | 1.966s | 1.762s | 10.38% |

Observed retrieval-index construction-time reductions
ranged from approximately 49% to 57% across three
library scenarios.

Provider variability and implementation differences
limit causal interpretation of these comparisons.

The observed results should not be represented as
guaranteed production response times.

### 14. Persistent Document Library Evaluation

Phase 14A verification recorded:

| Metric | Result |
| --- | ---: |
| Passed automated tests | 1171 |
| Passed subtests | 95 |
| Reported failures | 0 |
| Execution time | 192.51 seconds |
| Restart verification | 7 of 7 |

Verified functionality included persistent PDF storage,
reopening saved books, multi-book retrieval, document
management and preservation of existing learning records.

The Phase 14A and Phase 14 regression results overlap
and must not be added together as independent tests.

### 15. Database Integrity Evaluation

The final Phase 14 database verification established:

- SQLite integrity check passed.
- Schema version 3.
- Zero foreign-key violations.
- Existing learning records preserved.
- Existing practice sessions preserved.
- Saved documents remained available.

Phase 15 architecture verification also confirmed
schema version 3 and database integrity using an
isolated temporary database.

Personal database contents are not required for
independent installation or evaluation.

### 16. Security and Privacy Testing

Implemented safeguards include:

- Intent-based tool authorization.
- Tool argument and response validation.
- Restrictions on unauthorized personal-data tools.
- Untrusted document-content instructions.
- Selected-document scope enforcement.
- Source validation.
- Safe provider and tool error messages.
- Sensitive-file Git exclusions.

The tested unauthorized-tool request did not execute
personal learning tools.

These results demonstrate implemented defense-in-depth
controls rather than comprehensive security certification.

### 17. UI and Application Verification

The Phase 14 Streamlit smoke test verified:

- Temporary server startup.
- Health endpoint HTTP 200.
- Application root HTTP 200.
- Successful temporary server shutdown.

Automated UI tests cover navigation, appearance,
session state, document management, quizzes, analytics,
recommendations and planning.

HTTP availability does not establish complete browser
rendering or accessibility compliance.

Final responsive and visual checks are scheduled
during Phase 15 UI polishing.

### 18. Evaluation Benchmark Runners

| Module | Evaluation purpose |
| --- | --- |
| evaluation/run_academic_benchmark.py | Academic answer evaluation |
| evaluation/run_agentic_benchmark.py | Agentic workflow evaluation |
| evaluation/run_contextual_benchmark.py | Contextual follow-up evaluation |
| evaluation/run_quiz_benchmark.py | Quiz quality evaluation |
| evaluation/run_rag_benchmark.py | Retrieval and grounding evaluation |
| evaluation/run_teacher_benchmark.py | Teacher-oriented scenarios |

Review each runner's configuration and supported
arguments before executing live benchmarks.

Live evaluations may consume provider resources
and produce different results across executions.

### 19. Coverage Measurement

A historical .coverage file was present during
the Phase 15 audit.

Its age and relationship to the final application
revision were not independently established.

No current coverage percentage is claimed.

A fresh coverage report can be generated using:

    python -m coverage run -m pytest tests/ -q
    python -m coverage report -m

Coverage measures executed code, not academic
correctness or completeness of test assertions.

### 20. Evaluation Target Assessment

| Metric | Target | Observed outcome |
| --- | --- | --- |
| RAG Recall@3 | At least 90% | 100%; achieved in sample |
| Quiz topic match | At least 98% | 100%; achieved in sample |
| Quiz correctness | At least 95% | 87.5% conditional; not achieved |
| Detected duplicates | Zero | Zero in evaluated sample |
| Contextual follow-up intent | At least 95% | 5 of 5; achieved in sample |
| Overall academic accuracy | At least 95% | Not independently established |
| Semantic grounding accuracy | At least 95% | Not independently established |
| Deterministic regression | All executed tests pass | Achieved in Phase 14 |

Unmeasured targets must not be represented as achieved.

### 21. Evaluation Limitations

- Limited benchmark sample sizes.
- Reuse of some development evaluation cases.
- No separate completed held-out 250-case evaluation.
- No independent academic examiner assessment.
- Incomplete claim-level semantic grounding evaluation.
- Incomplete quiz semantic correctness guarantees.
- Hardware-dependent local inference.
- Optional integration tests excluded from the standard run.
- No controlled educational effectiveness study.
- No comprehensive independent security audit.

See [Known Limitations](known-limitations.md).

### 22. Final Release Verification Checklist

- [ ] Complete final deterministic regression.
- [ ] Record passed, failed and skipped test counts.
- [ ] Record passed subtests separately.
- [ ] Verify dependency compatibility.
- [ ] Verify database integrity and schema version.
- [ ] Verify existing learning records and saved books.
- [ ] Verify application startup and shutdown.
- [ ] Review all nine application pages.
- [ ] Verify light and dark appearance.
- [ ] Review desktop and mobile usability.
- [ ] Review repository security and exclusions.
- [ ] Verify installation and documentation instructions.
- [ ] Record final release commit and tag.

These checks remain pending until actually executed.

### 23. Supporting Evidence

- [Phase 14 Evaluation](phase-14-evaluation.md)
- [Phase 14A Completion](phase-14a-completion.md)
- [Feature Inventory](feature-inventory.md)
- [Technical Architecture](architecture.md)
- [Installation Guide](installation-guide.md)
- [User Guide](user-guide.md)
- [Known Limitations](known-limitations.md)

### 24. Evaluation Conclusion

SmartStudy demonstrates a tested hybrid agentic
architecture combining academic assistance, persistent
documents, retrieval, adaptive quizzes, personalized
recommendations and deterministic study planning.

The historical regression results establish strong
reliability for the tested software behaviors.

The AI benchmarks demonstrate useful capabilities
while identifying unresolved academic correctness,
grounding and provider limitations.

SmartStudy should be presented as a learning assistant
with reliability safeguards rather than an infallible
academic authority.

## Phase 15 Final Regression Verification

Final execution on 20 December 2026:

| Metric | Result |
|---|---:|
| Passed tests | 2129 |
| Failed tests | 0 |
| Optional integration skips | 6 |
| Passed subtests | 95 |
| Execution time | 106.76 seconds |

Database integrity, schema version and logical contents
were unchanged following the regression.

The final results supersede the previous regression count
without invalidating the historical Phase 14 results.

See [Final Repository Audit](final-audit.md).
