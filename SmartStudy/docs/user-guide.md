# User guide

Start with `streamlit run app.py`. Select a configured provider in Settings. Groq requires internet and credentials; Ollama requires a running compatible local model service.

| Page | How to use |
|---|---|
| Home | Open the academic workspace and navigate to learning features. |
| AI Assistant | Type a question, press Enter or the send arrow. Shift+Enter inserts a line. Suggested prompts are editable. Clear Chat requires confirmation and leaves saved history intact. |
| Study Documents | Upload a PDF (configured limit 100 MB), inspect extracted text and ask document questions. Review retrieved sources. Scanned PDFs may not be searchable. |
| Quiz Center | Upload searchable notes, select a topic, then choose Quick Practice or a 5, 10, 15 or 20 question Practice Session. Submit one answer per question. Retry failed saves before continuing. Confirm before ending a session. |
| Learning Analytics | Compare Overall, Quick Practice and Practice Sessions; inspect observed accuracy, trends, topic performance and the Practice Diary. |
| Learning Compass | Search and filter High, Medium, Low and Limited Data priorities. Revise with AI or prepare a quiz topic without automatic submission. |
| Study Planner | Select daily minutes and days, generate a schedule and inspect daily activities. |
| Learning History | Search, filter, paginate and refresh saved interactions. |
| Settings | Select Groq or Ollama. Use Streamlit’s native appearance menu for system, light or dark. |

## Responsible use
Verify important answers independently. Avoid confidential inputs. Groq may receive relevant questions and document context. Visible chat retention does not yet imply full multi-turn reasoning. Observed quiz accuracy is not a validated measure of mastery.

## Phase 14A - Persistent Document Library

### Managing your bookshelf

1. Navigate to Study Documents.
2. Upload a supported PDF textbook.
3. The book is automatically saved in your personal bookshelf.
4. Use the search field to find previously saved books.
5. Select Open Book to activate a saved document.
6. Use the management controls to rename or delete a book.
7. Use the download controls to retrieve the original PDF.

Closing a book does not delete it. Saved books remain available
after restarting SmartStudy.

Permanent deletion requires confirmation.

### Assistant study modes

General AI Assistant:

Use the existing academic assistant and agentic learning tools.

Study Active Book:

Ask questions using the currently opened saved document.

Search My Bookshelf:

Select one or more saved books and ask questions using
the selected study materials.

Retrieved Sources displays available source metadata,
including document names and page numbers.

When relevant evidence cannot be retrieved, SmartStudy may
return a limited or unavailable answer rather than inventing
document-grounded information.

### Generating quizzes

Open a saved textbook from Study Documents and navigate
to Quiz Center to use the existing document-based quiz workflow.

## Final User Manual

SmartStudy is an agentic AI-based personalized learning
assistant designed to support academic study, document-based
learning, practice, revision and study planning.

This manual describes the implemented application features
and their intended use.

### 1. Getting Started

Follow the [Installation Guide](installation-guide.md)
to configure and launch SmartStudy.

After opening the application:

1. Review the Home page.
2. Open Settings.
3. Select a configured AI provider.
4. Navigate to the desired learning feature.

Groq is the default provider. Ollama is available as a
local inference alternative.

Selecting a provider does not verify its connectivity.

### 2. Navigating SmartStudy

The sidebar organizes the application into three groups.

| Group | Application pages |
| --- | --- |
| Workspace | Home, AI Assistant, Study Documents, Quiz Center |
| My Learning | Learning Analytics, Recommendations, Study Planner, Learning History |
| Preferences | Settings |

The interface uses a consistent academic workspace design
with Cozy Morning and Midnight Library appearances.

The Scribble mascot and illustrations provide visual
feedback throughout the learning experience.

### 3. Home

The Home page provides the starting point for learning.

Use the available navigation and quick actions to access
academic assistance, documents, quizzes and learning tools.

A new installation may initially have no learning records.

Complete learning activities before interpreting personalized
statistics and recommendations.

### 4. AI Assistant

The AI Assistant supports academic explanations,
contextual questions and agentic learning workflows.

#### Asking academic questions

1. Open AI Assistant.
2. Select General AI Assistant mode.
3. Enter an academic question.
4. Press Enter or use the send control.
5. Review the generated response.

Shift+Enter inserts a new line.

Suggested prompts can be edited before submission.

Example academic questions:

- Explain the difference between BFS and DFS.
- Explain database normalization with an example.
- Compare supervised and unsupervised learning.
- Explain conflict serializability step by step.
- What is the time complexity of binary search?

Important academic answers should be independently verified.

#### Contextual follow-up questions

The assistant supports contextual question handling.

For example:

1. Explain the A* search algorithm.
2. What is its evaluation function?
3. Give me a numerical example.

Context handling has been evaluated, but complete and
unrestricted multi-turn reasoning is not guaranteed.

Provide explicit context when a follow-up is ambiguous.

#### Agentic learning requests

The assistant can use registered learning tools to retrieve
saved progress, analyze quiz performance, generate revision
recommendations and prepare study schedules.

Example requests:

- Show my learning progress.
- Summarize my quiz performance.
- Identify topics that need further revision.
- Recommend suitable quiz difficulty.
- Create a personalized study plan.
- Prepare a three-day study schedule.
- Analyze my quiz performance and recommend what to revise.
- Identify my weakest supported topic and prepare a study plan.

Multi-step requests may involve several tools and workflow
verification.

A response can be successful, partial or unsuccessful
depending on available evidence and execution results.

Partial results should not be interpreted as confirmation
that every requested operation was completed.

#### Managing conversations

Use Clear Chat to remove the visible conversation.

Confirm the action when requested.

Clearing the visible chat does not delete previously saved
learning history.

Full restoration of an interrupted browser session is
not guaranteed.

### 5. Study Documents

Study Documents provides a persistent PDF bookshelf.

#### Uploading a textbook

1. Open Study Documents.
2. Select Choose a PDF file.
3. Select a supported PDF.
4. Wait for extraction and document processing.
5. Review the available document information.

The configured maximum upload size is 100 MB per file.

Text-based PDFs are recommended.

Image-only scanned PDFs may be saved but may not support
searchable document questions or quiz generation.

SmartStudy does not implement a complete OCR pipeline.

#### Managing the bookshelf

Previously uploaded books remain available after restarting
the application.

Available management operations include:

- Search saved books.
- Open a saved book.
- Rename a saved book.
- Download the original PDF.
- Close the active book.
- Permanently delete a saved book after confirmation.

Closing a book does not delete it.

Uploading identical document content is designed to avoid
creating duplicate stored copies.

Permanent deletion removes the saved document from the
library. Previously generated learning history may remain.

Changing or closing an active book can reset document-
dependent quiz state. Finish important practice activities
before switching documents.

#### Reviewing extracted content

Use Preview text chunks and View extracted text to inspect
the processed document.

The displayed text preview may be limited in length.

The complete processed content remains available for
supported retrieval and quiz operations.

#### Asking document questions

1. Open a searchable book.
2. Enter a question about the document.
3. Select Ask About Document.
4. Review the answer.
5. Expand View Retrieved Sources when available.

Example questions:

- Explain primary keys according to these notes.
- Summarize the definition of constraint satisfaction.
- What are the advantages of database normalization?
- Compare the search algorithms discussed in this book.

Document answers depend on retrieved evidence.

A retrieval failure does not prove that the requested
information is absent from the entire textbook.

### 6. Assistant Study Modes

The assistant supports three study modes.

| Mode | Intended use |
| --- | --- |
| General AI Assistant | Academic questions and agentic learning tools |
| Study Active Book | Questions grounded in the currently opened book |
| Search My Bookshelf | Questions using selected saved documents |

#### Study Active Book

Open a saved searchable book in Study Documents.

Navigate to AI Assistant and select Study Active Book.

Ask questions related to the active document.

#### Search My Bookshelf

Select Search My Bookshelf in AI Assistant.

Choose the relevant saved books and submit a question.

SmartStudy retrieves relevant text from the selected
materials rather than reading every page into the model
for each request.

#### Understanding retrieved sources

Retrieved source metadata may include document names
and page numbers.

Use the original textbook to verify important claims.

Retrieved sources improve traceability but do not
guarantee the correctness of every generated statement.

When evidence is insufficient, the application may
return a limited or unavailable answer.

### 7. Quiz Center

Quiz Center supports document-based questions,
adaptive difficulty and continuous practice.

#### Preparing a quiz

1. Open a searchable PDF in Study Documents.
2. Navigate to Quiz Center.
3. Select or enter an appropriate topic.
4. Choose the desired practice mode.
5. Generate a question using the available controls.

Generated questions contain four answer options.

The application validates generated question structures
and applies academic quality safeguards.

Validation can reject unsuitable AI-generated questions.

#### Quick Practice

Quick Practice supports individual quiz questions.

1. Select Quick Practice.
2. Generate a question.
3. Choose one answer.
4. Select Submit Answer.
5. Review the result and explanation.
6. Select Generate Another Question to continue.

An evaluated answer is locked against repeated submission.

Reset Quiz clears the active quiz state rather than
serving as a deletion control for saved learning history.

#### Practice Sessions

Practice Sessions support continuous learning activities.

Available session lengths:

- 5 questions.
- 10 questions.
- 15 questions.
- 20 questions.

Select Practice Session and the desired session length.

Questions are generated progressively.

The application displays answered questions, correct
answers, incorrect answers and remaining questions.

Use Next Question to continue after answering.

At completion, review the final score and accuracy.

Select Start Another Session to begin a new session.

#### Ending a practice session

Select End Practice Session when necessary.

Use Confirm End Session to confirm termination or
Continue Practice to return to the current session.

Previously saved answers are retained.

Ending a session early is not equivalent to completing
all its questions.

#### Recovering failed answer saves

If an answer cannot be saved, use Retry Saving Answer.

Resolve the failed save before continuing where required.

This helps preserve consistent learning records and
prevents accidental duplicate attempts.

#### Adaptive difficulty

SmartStudy adjusts question difficulty using available
learning performance evidence and implemented rules.

Difficulty adaptation is a heuristic learning feature,
not a scientifically validated measure of mastery.

AI-generated difficulty may not always match the
requested difficulty precisely.

### 8. Learning Analytics

Learning Analytics summarizes recorded learning activity
and quiz performance.

#### Learning activity overview

Available activity metrics include:

- AI Questions.
- Document Questions.
- Quiz Answers.
- Total Interactions.

The activity distribution summarizes the recorded
types of learning interactions.

#### Quiz performance

Quiz performance includes attempted questions,
correct answers, incorrect answers and accuracy.

Accuracy is calculated as correct answers divided
by attempted questions, multiplied by 100.

For example, 8 correct answers from 10 attempts
correspond to 80 percent observed accuracy.

No attempts should not be interpreted as evidence
of poor academic ability.

#### Performance trends

The performance trend displays changes in recorded
quiz accuracy over time.

Cumulative accuracy summarizes the available
recorded attempts.

#### Practice mode comparison

The practice journey distinguishes individual practice,
continuous sessions and historical quiz records.

Older quiz records may lack a classified practice mode.

#### Practice session analytics

Available session statistics include:

- Sessions started.
- Completed sessions.
- Incomplete sessions.
- Completion rate.
- Average session accuracy.
- Best session score.
- Abandoned sessions.

Average session accuracy and best score use completed
sessions as indicated by the application.

Practice by Session Length compares available results
for supported session lengths.

#### Topic performance

Topic comparisons use normalized and suitable
recorded topic labels.

Unsuitable labels may be excluded from topic-level
comparisons while their original attempts remain
included in overall statistics.

Observed quiz accuracy does not establish academic
mastery or predict examination performance.

### 9. Recommendations - Learning Compass

The Recommendations page presents personalized
revision guidance through the Learning Compass.

Recommendations depend on recorded quiz performance.

Available priority categories include:

| Priority | Interpretation |
| --- | --- |
| High | Topic identified as requiring greater revision attention |
| Medium | Topic requiring further improvement or reinforcement |
| Low | Topic with comparatively stronger observed performance |
| Limited Data | Insufficient recorded evidence for reliable classification |

Use Search topics to find a particular subject.

Use Revision priority to filter recommendations.

Use Sort recommendations to change their displayed order.

Revision actions can prepare an AI Assistant prompt
or a recommended quiz topic.

Review the prepared prompt or topic before submitting.

These actions do not automatically submit an AI request.

Limited data should not be treated as confirmed weakness.

Recommendations are heuristic guidance rather than
validated educational diagnoses.

### 10. Study Planner

Study Planner allocates available study time using
recorded learning performance.

To generate a plan:

1. Open Study Planner.
2. Enter Study minutes per day.
3. Enter Number of study days.
4. Review the total available study time.
5. Select Generate Study Plan.
6. Review the generated daily activities.

Supported inputs:

| Setting | Range |
| --- | --- |
| Study minutes per day | 1 to 480 |
| Number of study days | 1 to 30 |

For example, 60 minutes per day over five days
provides a total study budget of 300 minutes.

The planner uses available performance evidence to
allocate study activities and revision time.

Topics with limited evidence may require additional
practice before reliable classification.

The generated plan is a recommendation, not a guarantee
of improved educational outcomes.

The application does not provide a complete persistent
calendar or study-task completion tracking system.

### 11. Learning History

Learning History presents saved learning interactions.

Available controls include:

- Search learning history.
- Activity type.
- Sort history.
- Quiz mode.
- Entries per page.
- Refresh Learning History.
- Previous and Next page navigation.

Use the search field to find topics, questions
or recorded answers.

Use filters to focus on relevant learning activities.

Summary counts may include all saved activities,
while the timeline reflects the selected filters.

Learning records remain stored locally across
application restarts.

The visible assistant conversation and persistent
learning history are separate concepts.

### 12. Settings

#### AI provider selection

Use Choose your AI provider to select Groq or Ollama.

Groq uses the configured openai/gpt-oss-20b model.

Ollama uses the configured qwen2.5:3b model.

Provider changes apply to future AI requests.

Previous answers and learning progress are retained.

SmartStudy does not automatically switch providers
when a selected provider fails.

Provider selection alone does not establish that
the service is available.

See the [Installation Guide](installation-guide.md)
for configuration instructions.

#### Appearance

SmartStudy provides two designed visual appearances:

- Cozy Morning: light academic workspace.
- Midnight Library: dark academic workspace.

Use Streamlit's native appearance menu to select
System, Light or Dark.

The previews in Settings are illustrative.

They do not independently control the actual
application appearance.

### 13. Suggested Learning Workflow

A recommended student learning routine is:

1. Open a textbook in Study Documents.
2. Ask questions about difficult concepts.
3. Review retrieved sources.
4. Practise the topic in Quiz Center.
5. Review answer explanations.
6. Complete a continuous practice session.
7. Review Learning Analytics.
8. Open Learning Compass.
9. Generate a suitable study plan.
10. Return to the textbook for targeted revision.

This workflow combines academic assistance, retrieval,
practice, performance analysis and personalized planning.

It is intended to support independent learning rather
than replace textbooks, lecturers or academic judgment.

### 14. Example Agentic Workflows

| Student request | Intended workflow |
| --- | --- |
| Show my progress | Retrieve recorded learning activity |
| Analyze my quiz performance | Retrieve and summarize quiz statistics |
| What should I revise? | Assess available topic evidence and recommendations |
| Recommend my quiz difficulty | Evaluate topic-specific performance |
| Make a three-day study plan | Allocate study activities within the requested budget |
| Analyze my performance and suggest revision | Combine verified analytics and recommendations |
| Explain normalization and recommend revision | Combine academic explanation and learning tools |

The agent may execute multiple registered tools.

Tool results are validated and workflow completion is
checked before presenting the final response.

Requests can produce partial results when a dependency
or provider operation cannot be completed.

### 15. Troubleshooting

| Situation | Recommended action |
| --- | --- |
| AI provider unavailable | Check provider configuration in the installation guide |
| Slow AI response | Allow processing time or select another configured provider |
| Unsupported document question | Rephrase the question and review the selected sources |
| Scanned PDF not searchable | Use a text-based version where available |
| Quiz generation rejected | Retry with a clearer topic or configured alternative provider |
| Answer save failed | Use Retry Saving Answer |
| No analytics available | Complete and save learning activities |
| Limited recommendation data | Complete additional practice questions |
| Incorrect active textbook | Open the intended saved book |
| Theme does not change | Use Streamlit's native appearance menu |
| Interrupted browser session | Reopen the application and review saved records |

Do not repeatedly submit the same operation while
it is still processing.

Do not delete the database to resolve ordinary
application errors.

### 16. Privacy and Persistence

SmartStudy stores learning history, practice records
and saved PDFs in a local SQLite database.

Saved documents persist until explicitly deleted.

Visible browser-session state is not guaranteed to
survive every interruption.

Groq may receive relevant prompts and retrieved
document passages for external inference.

Ollama is intended to perform inference locally.

Do not submit confidential information or documents
without appropriate authorization.

Local database storage does not provide cross-device
synchronization, cloud backup or a complete multi-user
access-control system.

Keep the database, credentials and backups private.

### 17. Responsible Academic Use

AI-generated explanations can contain factual errors.

Verify important definitions, calculations, algorithms
and academic claims independently.

Review quiz explanations rather than memorizing
generated answers without checking them.

Use retrieved sources as supporting evidence rather
than automatic proof of correctness.

Observed quiz performance is not a validated measure
of academic mastery.

SmartStudy supports learning but does not replace
professional teaching or independent assessment.

See [Known Limitations](known-limitations.md) and
[Phase 14 Evaluation](phase-14-evaluation.md).

### 18. Evaluator Checklist

- [ ] Application launches successfully.
- [ ] All nine navigation pages are accessible.
- [ ] Groq or Ollama is configured.
- [ ] Academic questions can be submitted.
- [ ] Contextual follow-up questions can be attempted.
- [ ] A PDF can be uploaded and saved.
- [ ] Saved books can be reopened.
- [ ] Document-grounded questions display available sources.
- [ ] Quick Practice can be completed.
- [ ] Continuous practice sessions can be completed.
- [ ] Ending a session requires confirmation.
- [ ] Learning Analytics reflects recorded attempts.
- [ ] Recommendations reflect available evidence.
- [ ] Study Planner respects the requested time budget.
- [ ] Learning History displays saved activities.
- [ ] Light and dark appearances can be selected.
- [ ] Saved books remain available after restarting.
- [ ] Known limitations are communicated.

### 19. Supporting Documentation

- [Installation Guide](installation-guide.md)
- [Feature Inventory](feature-inventory.md)
- [Technical Architecture](architecture.md)
- [Database Design](database-design.md)
- [Testing](testing.md)
- [Known Limitations](known-limitations.md)
- [Phase 14 Evaluation](phase-14-evaluation.md)

### 20. Manual Verification Scope

This manual is based on inspected application navigation,
UI controls, session behavior and existing documentation.

The instructions describe implemented features rather
than guaranteeing every live AI request will succeed.

Final browser-based usability review and independent
teacher evaluation remain separate verification activities.
