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

