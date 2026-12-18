"""Multi-query retrieval for SmartStudy's persistent library."""

import re

from services.academic_query_service import extract_comparison_topics

from services import document_storage_service
from services.rag_service import DocumentRetriever

from services.query_decomposition_service import (
    decompose_query,
    build_query_variants,
)


class LibraryRetriever:
    """Search selected books using a shared TF-IDF index."""

    def __init__(self, file_ids):

        self.documents = {}
        self.sources = {}
        self.retriever = None
        self.missing_queries = []

        combined_chunks = []

        for file_id in dict.fromkeys(file_ids):

            document = document_storage_service.load_document_for_retrieval(
                file_id
            )

            self.documents[file_id] = document["filename"]

            for chunk in document["chunks"]:

                if not chunk["text"].strip():
                    continue

                global_id = len(combined_chunks) + 1

                self.sources[global_id] = {
                    "file_id": file_id,
                    "filename": document["filename"],
                    "chunk_id": chunk["chunk_id"],
                    "page_number": chunk["page_number"],
                }

                combined_chunks.append({
                    "chunk_id": global_id,
                    "page_number": chunk["page_number"],
                    "text": chunk["text"],
                })

        if combined_chunks:

            try:
                self.retriever = DocumentRetriever(
                    combined_chunks
                )

            except ValueError as exc:

                if "empty vocabulary" not in str(exc).lower():
                    raise

    @staticmethod
    def _ranking_score(result):
        """Prefer substantive passages over navigation content."""

        score = float(
            result.get("ranking_score", result["score"])
        )
        text = result["text"]

        contents_heading = re.search(
            r"(?im)^\s*(?:table of contents|contents)\s*$",
            text,
        )

        numbered_entries = re.findall(
            r"(?m)^\s*\d+(?:\.\d+)+\s+",
            text,
        )

        dotted_entries = re.findall(
            r"(?:\.\s*){4,}",
            text,
        )

        if (
            contents_heading
            or len(numbered_entries) >= 4
            or len(dotted_entries) >= 3
        ):
            score *= 0.45

        return score

    def _search_single_query(
        self,
        question,
        top_k,
        min_score,
    ):
        """Evaluate query variants and retain stronger evidence."""

        candidates = {}

        for variant in build_query_variants(question):

            results = self.retriever.search(
                question=variant,
                top_k=max(top_k * 4, 12),
                min_score=min_score,
            )

            for result in results:

                metadata = self.sources[result["chunk_id"]]

                candidate = {
                    **result,
                    **metadata,
                    "matched_query": question,
                    "retrieval_query": variant,
                }

                identity = (
                    candidate["file_id"],
                    candidate["chunk_id"],
                )

                previous = candidates.get(identity)

                if (
                    previous is None
                    or self._ranking_score(candidate)
                    > self._ranking_score(previous)
                ):
                    candidates[identity] = candidate

        ranked = sorted(
            candidates.values(),
            key=self._ranking_score,
            reverse=True,
        )

        return ranked[:top_k]

    def search(
        self,
        question,
        top_k=3,
        min_score=0.15,
    ):
        """Retrieve balanced evidence across question topics."""

        self.missing_queries = []

        if top_k <= 0 or not question.strip():
            return []

        comparison_topics = extract_comparison_topics(question)

        queries = (
            comparison_topics
            if comparison_topics
            else decompose_query(question)
        )

        if self.retriever is None:
            self.missing_queries = queries
            return []

        grouped_results = []
        available_queries = []

        for query in queries:

            results = self._search_single_query(
                question=query,
                top_k=top_k,
                min_score=min_score,
            )

            if results:
                grouped_results.append(results)
                available_queries.append(query)
            else:
                self.missing_queries.append(query)

        merged = []
        seen = set()

        # Round-robin merging ensures that the first
        # topic does not consume the entire source budget.
        for position in range(top_k):

            for group in grouped_results:

                if position >= len(group):
                    continue

                result = group[position]

                identity = (
                    result["file_id"],
                    result["chunk_id"],
                )

                if identity in seen:
                    continue

                seen.add(identity)
                merged.append(result)

                if len(merged) >= top_k:
                    return self._finalize_results(
                        merged,
                        grouped_results,
                        available_queries,
                    )

        return self._finalize_results(
            merged,
            grouped_results,
            available_queries,
        )

    def _finalize_results(self, merged, groups, queries):
        selected = {
            (item["file_id"], item["chunk_id"])
            for item in merged
        }

        for item in merged:

            identity = (
                item["file_id"],
                item["chunk_id"],
            )

            item["covered_queries"] = [
                query
                for query, group in zip(queries, groups)
                if any(
                    (
                        candidate["file_id"],
                        candidate["chunk_id"],
                    ) == identity
                    for candidate in group
                )
            ]

        for query, group in zip(queries, groups):
            covered = any(
                (item["file_id"], item["chunk_id"]) in selected
                for item in group
            )

            if not covered and query not in self.missing_queries:
                self.missing_queries.append(query)

        return merged
