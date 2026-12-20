# SmartStudy - Installation and Configuration Guide

This guide supports independent installation, academic
evaluation and demonstration of SmartStudy.

The evaluator does not require the developer's personal
API credentials, saved textbooks or learning history.

## 1. System Requirements

| Component | Verified version |
| --- | --- |
| Operating system | Windows 64-bit |
| Python | 3.14.6 |
| Streamlit | 1.65.0 |
| Groq SDK | 1.7.0 |
| Ollama SDK | 0.6.3 |
| PyMuPDF | 1.28.2 |
| Scikit-learn | 1.9.1 |
| Pandas | 3.0.6 |
| Altair | 6.3.0 |
| Pytest | 9.2.0 |

The requirements files define the complete dependency baseline.

Additional requirements:

- Git and a modern web browser.
- Internet access for dependency installation.
- Internet access and an API key for Groq.
- Sufficient RAM and storage for local Ollama inference.
- Additional storage for saved PDF documents.

At least 8 GB RAM is a practical starting recommendation
for local inference, not a verified minimum requirement.

A dedicated GPU is not required for Groq.

Windows PowerShell is the verified development environment.
Other operating systems have not received equivalent testing.

## 2. Clone the Repository

Open Windows PowerShell:

```powershell
git clone https://github.com/labiba-ghani/Artificial-Intelligence.git
Set-Location Artificial-Intelligence/SmartStudy
```

Private repositories require authorized access.

The project directory contains application code, dependencies,
database modules, services, agent modules, UI components,
tests and supporting documentation.

## 3. Create the Virtual Environment

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If activation is blocked, use a session-only execution policy
where permitted:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Alternatively, invoke the virtual environment's Python
executable directly without activating the environment.

```powershell
.\.venv\Scripts\python.exe --version
```

## 4. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

Expected dependency health result:

```text
No broken requirements found.
```

For development and testing:

```powershell
python -m pip install -r requirements-dev.txt
python -m pip check
```

Avoid arbitrary dependency upgrades during evaluation.
The project uses a pinned dependency baseline.

## 5. Environment Configuration

Create a local configuration file without overwriting
an existing configuration:

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
```

| Variable | Purpose |
| --- | --- |
| GROQ_API_KEY | Authentication for Groq inference |
| SMARTSTUDY_LOG_TOPICS | Optional topic logging configuration |

Retain the privacy-conscious logging defaults.

Never commit the populated environment file.

## 6. Configure Groq

Groq is recommended for the initial teacher demonstration
because of its observed responsiveness during evaluation.

1. Visit https://console.groq.com/.
2. Sign in or create an account.
3. Generate an API key.
4. Configure the key locally.
5. Select Groq in SmartStudy.

The configured model is:

```text
openai/gpt-oss-20b
```

Configure the API key for the current PowerShell session:

```powershell
$secureKey = Read-Host "Enter Groq API key" -AsSecureString
$env:GROQ_API_KEY = [System.Net.NetworkCredential]::new("", $secureKey).Password
Remove-Variable secureKey
```

Launch SmartStudy from the same terminal.

Alternatively, store the API key in the ignored local
.env file for use across sessions.

The configured network timeout is 60 seconds.

Retries and multi-step workflows can increase total
response time.

Groq requires external cloud inference. Provider availability,
account limits and model availability may change.

## 7. Configure Ollama

Download Ollama from https://ollama.com/download.

Verify the installation and download the configured model:

```powershell
ollama --version
ollama pull qwen2.5:3b
ollama list
```

If the Ollama service is not already running, start it
in a separate terminal:

```powershell
ollama serve
```

Select Ollama in SmartStudy.

The configured model is qwen2.5:3b.
The configured network timeout is 120 seconds.

Ollama does not require a Groq API key.
Internet access is normally required for the initial
model download.

Local inference performance depends on hardware resources.

Phase 14 evaluation identified slower local inference
and limitations in structured quiz generation.

The latest optional Ollama PDF quiz test failed semantic
validation. Ollama should not be presented as equivalent
to Groq in demonstrated accuracy or responsiveness.

## 8. Provider Comparison

| Characteristic | Groq | Ollama |
| --- | --- | --- |
| Inference | External cloud | Local machine |
| Model | openai/gpt-oss-20b | qwen2.5:3b |
| Groq API key | Required | Not required |
| Network timeout | 60 seconds | 120 seconds |
| Internet during inference | Required | Normally unnecessary |
| Local hardware dependence | Lower | Higher |
| Demonstration preference | Recommended | Alternative |

Both providers remain subject to model capability,
availability and response validation.

Neither provider guarantees academically correct answers.

## 9. Database Initialization

SmartStudy uses a local SQLite database:

```text
database/smartstudy.db
```

Database operations initialize or migrate the database
automatically when required.

Explicit initialization:

```powershell
python -c "from database.db_manager import initialize_database; initialize_database(); print('Database initialized successfully.')"
```

The expected schema version is 3.

Application tables:

- learning_history
- practice_sessions
- documents

A fresh installation creates independent learning records.

Never delete an existing database merely to resolve
a configuration or startup problem.

Verify the database using a read-only connection:

```powershell
python -c "import sqlite3; from pathlib import Path; c=sqlite3.connect(Path('database/smartstudy.db').resolve().as_uri()+'?mode=ro',uri=True); print('Schema:',c.execute('PRAGMA user_version').fetchone()[0]); print('Integrity:',c.execute('PRAGMA integrity_check').fetchone()[0]); print('Foreign-key violations:',len(c.execute('PRAGMA foreign_key_check').fetchall())); c.close()"
```

Expected results:

- Schema: 3.
- Integrity: ok.
- Foreign-key violations: 0.

## 10. Launch SmartStudy

```powershell
python -m streamlit run app.py
```

Open the local address printed by Streamlit,
normally http://localhost:8501.

If the default port is occupied:

```powershell
python -m streamlit run app.py --server.port 8502
```

Press Ctrl+C to stop the application.

## 11. First-Run Evaluation

1. Open the Home page.
2. Configure the AI provider in Settings.
3. Ask an academic question in AI Assistant.
4. Upload a text-based PDF in Study Documents.
5. Ask a document-grounded question.
6. Generate and complete a quiz.
7. Review Learning Analytics and Learning History.
8. Review Recommendations and Study Planner.
9. Restart the application and verify persistence.

A fresh database may initially contain no learning records.

Personalized recommendations depend on available learning
evidence. Insufficient history should not be interpreted
as a reliable assessment of student ability.

## 12. Persistent Document Library

The configured Streamlit upload limit is 100 MB per file.

The library stores original PDF bytes, metadata,
processed text and retrieval chunks.

Text-based PDFs are recommended for document question
answering and PDF quiz generation.

Image-only scanned documents may lack searchable text.
SmartStudy does not implement a complete OCR pipeline.

Saved documents remain available across application
restarts until explicitly deleted.

Only upload documents that the evaluator has permission
to process.

## 13. Regression Testing

```powershell
python -m pip install -r requirements-dev.txt
Remove-Item Env:SMARTSTUDY_RUN_LIVE_TESTS -ErrorAction SilentlyContinue
python -m pytest tests/ -q --tb=short
```

The verified Phase 14 regression baseline recorded:

| Metric | Result |
| --- | --- |
| Passed tests | 2122 |
| Passed subtests | 95 |
| Failed tests | 0 |
| Optional integration tests skipped | 6 |

These are historical verified results, not a guarantee
that every new environment will reproduce them.

Regression tests verify implemented software behavior.
They do not establish perfect AI accuracy.

See [Testing](testing.md) and
[Phase 14 Evaluation](phase-14-evaluation.md).

## 14. Optional Live Integration Tests

Live tests may require configured AI providers,
internet connectivity and external PDF fixtures.

```powershell
$env:SMARTSTUDY_RUN_LIVE_TESTS = "1"

python -m pytest tests/test_smartstudy_agent.py tests/test_rag_answer.py tests/test_pdf_quiz.py tests/test_document_search.py -q --tb=short

Remove-Item Env:SMARTSTUDY_RUN_LIVE_TESTS -ErrorAction SilentlyContinue
```

Review the individual test files for their external
PDF fixture requirements.

Live failures may result from model availability,
rate limits, network conditions or rejected AI responses.

Report live integration outcomes separately from
deterministic regression results.

## 15. Troubleshooting

| Problem | Recommended action |
| --- | --- |
| Python unavailable | Install Python and reopen PowerShell |
| Incorrect environment | Activate the project virtual environment |
| Missing Python module | Install pinned requirements |
| Dependency conflict | Run pip check |
| Activation blocked | Use session-only policy or direct Python executable |
| Port occupied | Select an alternative Streamlit port |
| Groq authentication error | Verify the local API key |
| Groq rate limit | Wait and retry within provider limits |
| Groq model unavailable | Check provider model availability |
| Ollama connection error | Verify the local service |
| Ollama model unavailable | Download qwen2.5:3b |
| Slow Ollama inference | Review hardware or select Groq |
| Quiz rejected | Retry with a clearer topic or another provider |
| PDF retrieval unavailable | Use a text-based PDF |
| Empty analytics | Complete learning activities |
| Database error | Check permissions and database integrity |
| Missing assets | Verify the repository was cloned completely |

Do not disable validation or security controls merely
to make an unsuccessful AI request appear successful.

## 16. Privacy and Data Protection

Local environment files, SQLite databases and common
credential files are excluded from normal Git tracking.

Learning records and uploaded PDFs are stored locally.

When Groq is selected, relevant prompts and retrieved
document passages may be transmitted to the external
provider for inference.

Ollama is intended to perform inference locally.

Avoid submitting sensitive information without
appropriate authorization.

Local SQLite storage is not equivalent to encrypted
storage or a multi-user access-control system.

Keep credentials, database files and backups private.

## 17. Updating an Existing Installation

Stop SmartStudy before updating.

Create a consistent database backup if important
learning records or saved documents exist:

```powershell
python -c "import sqlite3; from pathlib import Path; from datetime import datetime; p=Path('database/smartstudy.db').resolve(); d=Path.home()/'SmartStudy-backups'; d.mkdir(exist_ok=True); target=d/('smartstudy-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.db'); source=sqlite3.connect(p.as_uri()+'?mode=ro',uri=True); backup=sqlite3.connect(target); source.backup(backup); backup.close(); source.close(); print('Backup:',target)"
```

The backup contains private learning records and PDFs.
Store it securely.

Review local changes before updating:

```powershell
git status --short
git pull --ff-only origin main
python -m pip install -r requirements.txt
python -m pip check
```

Do not overwrite unrelated local modifications.

Database migrations are applied during initialization.

## 18. Independent Evaluator Checklist

- [ ] Repository access confirmed.
- [ ] Verified Python version installed.
- [ ] Virtual environment created.
- [ ] Dependencies installed.
- [ ] Dependency compatibility verified.
- [ ] AI provider configured.
- [ ] Database initialized.
- [ ] Database integrity verified.
- [ ] Streamlit launched.
- [ ] Academic assistant tested.
- [ ] Document library tested.
- [ ] Quiz generation and evaluation tested.
- [ ] Learning analytics reviewed.
- [ ] Persistence across restarts verified.
- [ ] Known limitations reviewed.

## 19. Supporting Documentation

- [Project README](../README.md)
- [Feature Inventory](feature-inventory.md)
- [Technical Architecture](architecture.md)
- [Database Design](database-design.md)
- [User Guide](user-guide.md)
- [Testing](testing.md)
- [Known Limitations](known-limitations.md)
- [Phase 14 Evaluation](phase-14-evaluation.md)
- [Phase 14A Completion](phase-14a-completion.md)

## 20. Verification Scope

This guide is based on the verified development environment
and inspected application configuration.

Dependency compatibility was checked during Phase 15.

Database migration and integrity were independently
verified using an isolated temporary database.

Independent fresh-clone installation verification was
successfully completed during Phase 15.11.

SmartStudy is an academic learning assistant, not an
independently certified educational system.
