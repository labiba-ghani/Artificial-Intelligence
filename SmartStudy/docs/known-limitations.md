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

At the Phase 14A milestone, further Phase 14 evaluation
was planned. The subsequent results are documented below.

## Current Limitations Following Phase 14

The preceding sections preserve historical development
observations. The following assessment reflects the
completed Phase 14 evaluation and Phase 15 audit.

| Area | Current assessment |
| --- | --- |
| Academic accuracy | Improved safeguards; overall 95% accuracy not independently established |
| Quiz correctness | 87.5% conditional and 75% strict correctness in the final evaluated sample |
| Quiz relevance | 100% automated topic match in the final ten-case benchmark |
| Duplicate prevention | Zero detected duplicates in the evaluated quiz sample |
| Contextual reasoning | Five of five evaluated follow-ups preserved intended context; broader reliability remains unverified |
| RAG retrieval | 100% mean Recall@3 in the evaluated sample; lexical retrieval limitations remain |
| Semantic grounding | Claim-level accuracy target not independently established |
| Groq | External availability, rate limits and generated-answer variability |
| Ollama | Slower observed inference, timeouts and structured quiz limitations |
| OCR | No complete image-only PDF recognition pipeline |
| Adaptive learning | Heuristic difficulty and evidence thresholds |
| Recommendations | No controlled validation of educational effectiveness |
| Planning | No persistent calendar or completion tracking |
| Persistence | Local storage without cross-device synchronization |
| Recovery | Complete browser-session restoration not guaranteed |
| Mathematics | Not all mathematical Markdown combinations supported |
| Streamlit | Previously observed page-relative endpoint warnings require final review |
| Charts | Previously observed Vega/Altair warnings require final review |
| Accessibility | No comprehensive independent accessibility audit |
| Security | Defense-in-depth controls without independent security certification |

The original Phase 14 evaluation remains the authoritative
record of benchmark results.

Phase 15 documentation completion does not establish
new AI accuracy results.

Final UI review, repository security review, fresh
installation verification and release regression remain
separate delivery activities.

See [Final Testing and Evaluation](testing.md) and
[Phase 14 Evaluation](phase-14-evaluation.md).
