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
