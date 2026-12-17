# Known limitations

| Area | Outstanding issue |
|---|---|
| AI accuracy | Answers may be inaccurate or unsupported; independent verification required. |
| Quiz relevance | An A* request previously produced a DFS question. Correctness, relevance and duplicates need evaluation. |
| Conversation | Visible transcript persists in session; full contextual reasoning is not established. |
| Providers | Groq rate limits and malformed output; intermittent Ollama timeouts. |
| Retrieval | Lexical TF-IDF may miss semantic matches; scanned PDFs may require OCR. |
| Adaptive learning | Heuristic difficulty and recommendation thresholds are not validated mastery measures. |
| Topic normalization | Alias and filtering rules may exclude valid labels; original records remain intact. |
| Recovery | Full browser-session restoration is not guaranteed. |
| Planning | No persistent calendar or completion tracking. |
| Math | Common LaTeX delimiters supported; not all Markdown combinations. |
| Streamlit | Page-relative health and host-config requests return 404; root endpoints returned 200. Cause unconfirmed. |
| Charts | Vega/Altair extent, scale binding and sizing warnings observed. |
| Security | Prompt injection, privacy boundaries and adversarial evaluation remain open. |

Phase 13 completes the UI transformation, not full AI evaluation readiness. Do not conceal these issues or weaken safeguards to suppress warnings.

## Phase 14A - Persistent Document Library

The following limitations remain relevant to future evaluation:

- TF-IDF retrieval depends on lexical similarity.
- Rule-based query decomposition may not handle every complex question.
- Retrieval failure does not prove that information is absent
  from an entire textbook.
- Retrieved sources do not guarantee factual correctness of
  every generated statement.
- AI-generated citation formatting may be inconsistent.
- Complex academic explanations require factual evaluation.
- Large document libraries may increase SQLite storage usage
  and retrieval-index construction time.
- Image-only PDFs require future OCR support.
- Local SQLite persistence does not provide cross-device
  synchronization or cloud backup.
- Previously generated learning history may remain after
  deleting its original source document.

Future Phase 14 work will evaluate retrieval quality, factual
accuracy, uncertainty handling, citation reliability and
student-friendly feedback.

