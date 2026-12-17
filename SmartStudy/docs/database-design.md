# Database design

SQLite database: `database/smartstudy.db`. Verified schema version: 2. Database files are excluded from Git.

```mermaid
erDiagram
 PRACTICE_SESSIONS o|--o{ LEARNING_HISTORY : contains
 PRACTICE_SESSIONS {
 integer id PK
 text topic
 integer total_questions
 text status
 text created_at
 text completed_at
 }
 LEARNING_HISTORY {
 integer id PK
 text interaction_type
 text topic
 text content
 integer score
 text created_at
 text quiz_mode
 integer practice_session_id FK
 integer question_number
 text attempt_id
 }
```
History stores eligible learning interactions. Quiz scores are binary; quiz modes distinguish legacy, quick and session answers. Practice sessions have active, completed or abandoned status and supported lengths of 5, 10, 15 or 20.

## Persistence workflow
```mermaid
flowchart TD
 A[Submit answer] --> V[Validate score and session position]
 V --> T[Transactional save]
 T --> C{Save successful?}
 C -->|Yes| P[Advance or complete session]
 C -->|No| R[Retain result and offer retry]
 R --> T
```
Unique non-null attempt identifiers and session question positions support retry-safe recording. Foreign keys are enforced. Version 1 introduced session tracking and quiz modes; version 2 added attempt identifiers. Existing records are preserved. Analytics uses a consistent database snapshot.

## Verification snapshot
14 December 2026: integrity `ok`, zero foreign key violations, 61 history records, five practice sessions, zero duplicate attempts. These are local development counts, not permanent totals.

Back up SQLite consistently before migration. Never publish personal learning records.

## Phase 14A - Persistent Document Library

The SQLite database schema was upgraded to version 3.

### Documents table

| Column | Type | Purpose |
|---|---|---|
| file_id | TEXT | SHA-256 document fingerprint and primary key |
| filename | TEXT | Display filename |
| pdf_bytes | BLOB | Original PDF content |
| file_size | INTEGER | Original PDF size in bytes |
| page_count | INTEGER | Number of PDF pages |
| chunk_count | INTEGER | Number of retrieval chunks |
| has_text | INTEGER | Readable text availability |
| pdf_data_json | TEXT | Extracted text and page metadata |
| chunks_json | TEXT | Persisted retrieval chunks |
| created_at | TEXT | Document creation timestamp |

The documents table supports duplicate prevention through its
primary key and includes an index on the creation timestamp.

Existing learning history and practice session records are
preserved during migration.

Original PDF content and extracted data are stored together
to simplify consistency and document lifecycle management.

The maximum supported individual PDF size is 100 MiB.

