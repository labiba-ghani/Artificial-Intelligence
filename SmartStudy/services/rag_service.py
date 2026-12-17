import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def normalize_academic_notation(text: str) -> str:
    """Preserve meaningful academic notation during retrieval."""

    text = text.lower()

    return re.sub(
        r"\ba\s*\*|\ba[\s-]+star\b",
        " astar ",
        text,
    )


class DocumentRetriever:

    def __init__(self, chunks: list[dict]):

        # Keep only chunks containing readable text
        self.chunks = [
            chunk
            for chunk in chunks
            if chunk["text"].strip()
        ]

        if not self.chunks:
            raise ValueError(
                "No readable document chunks available."
            )

        # Extract text from each chunk
        texts = [
            chunk["text"]
            for chunk in self.chunks
        ]

        # Initialize the TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            preprocessor=normalize_academic_notation,
        )

        # Convert document chunks into TF-IDF vectors
        self.document_vectors = (
            self.vectorizer.fit_transform(texts)
        )

        analyzer = self.vectorizer.build_analyzer()

        self.chunk_keywords = [
            set(analyzer(text))
            for text in texts
        ]

    # --------------------------------------------------
    # Extract Meaningful Keywords from Question
    # --------------------------------------------------

    def _get_query_keywords(
        self,
        question: str
    ) -> set[str]:

        analyzer = self.vectorizer.build_analyzer()

        keywords = set(analyzer(question))

        # Remove general instruction words
        question_words = {
            "explain",
            "describe",
            "define",
            "tell",
            "give",
            "example",
            "examples",
            "difference",
            "discuss",
            "meaning"
        }

        return keywords - question_words

    # --------------------------------------------------
    # Search Relevant Document Chunks
    # --------------------------------------------------

    def search(
        self,
        question: str,
        top_k: int = 3,
        min_score: float = 0.15
    ) -> list[dict]:

        # Check for an empty question
        if not question.strip():
            return []

        # Check for an invalid number of results
        if top_k <= 0:
            return []

        # Convert the question into a TF-IDF vector
        question_vector = self.vectorizer.transform(
            [question]
        )

        # Extract meaningful keywords from the question
        query_keywords = self._get_query_keywords(
            question
        )

        # No meaningful keywords available
        if not query_keywords:
            return []

        # Calculate similarity between the question
        # and all document chunks
        similarities = cosine_similarity(
            question_vector,
            self.document_vectors
        )[0]

        # Sort chunk indexes by similarity (highest first)
        ranked_indexes = similarities.argsort()[::-1]

        results = []

        # Examine chunks in order of similarity
        for index in ranked_indexes:

            score = float(similarities[index])

            chunk = self.chunks[index]

            # Extract keywords from the current chunk
            chunk_keywords = self.chunk_keywords[index]

            # Calculate keyword coverage
            keyword_coverage = (
                len(query_keywords & chunk_keywords)
                / len(query_keywords)
            )

            # Recognize explicit A* notation even when a long
            # academic passage dilutes cosine similarity.
            exact_notation_match = (
                query_keywords == {"astar"}
                and "astar" in chunk_keywords
                and score > 0
            )

            # Preserve the normal similarity threshold for
            # all other academic queries.
            if score < min_score and not exact_notation_match:
                continue

            # Require sufficient keyword coverage.
            if keyword_coverage < 0.75:
                continue

            # Store the relevant chunk
            results.append({
                "chunk_id": chunk["chunk_id"],
                "page_number": chunk["page_number"],
                "text": chunk["text"],
                "score": score,
                "keyword_coverage": keyword_coverage,
                "ranking_score": (
                    0.75 * score
                    + 0.25 * keyword_coverage
                )
            })

        results.sort(
            key=lambda item: (
                item["ranking_score"],
                item["score"],
            ),
            reverse=True,
        )

        return results[:top_k]
