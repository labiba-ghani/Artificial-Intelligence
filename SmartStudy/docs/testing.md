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

