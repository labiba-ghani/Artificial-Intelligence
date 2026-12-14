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
