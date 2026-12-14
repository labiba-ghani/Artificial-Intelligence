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
