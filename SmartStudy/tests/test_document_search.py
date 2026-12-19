"""Optional integration tests using an external PDF document."""

import os
from pathlib import Path

import pytest

from services.pdf_service import extract_pdf_text
from services.text_service import create_text_chunks
from services.rag_service import DocumentRetriever


@pytest.mark.skipif(
    os.getenv("SMARTSTUDY_RUN_LIVE_TESTS") != "1",
    reason="External PDF integration test; opt-in required",
)
def test_external_pdf_document_search():

    pdf_path = Path(
        os.getenv(
            "SMARTSTUDY_TEST_PDF",
            "MySQL Handbook.pdf",
        )
    )

    if not pdf_path.is_file():
        pytest.skip(
            f"External test PDF not available: {pdf_path}"
        )

    pdf_bytes = pdf_path.read_bytes()

    pdf_data = extract_pdf_text(pdf_bytes)

    assert pdf_data["pages"]

    chunks = create_text_chunks(pdf_data["pages"])

    assert chunks

    retriever = DocumentRetriever(chunks)

    questions = [
        "What is a primary key?",
        "What is database normalization?",
        "Explain foreign keys.",
        "What is the capital of France?",
    ]

    for question in questions:

        print(f"\nQuestion: {question}")

        results = retriever.search(
            question=question,
            top_k=3,
            min_score=0.15,
        )

        assert len(results) <= 3

        for result in results:

            assert result["page_number"] >= 1

            assert result["text"].strip()

            assert 0 < result["score"] <= 1.0

            print(
                f"Page {result['page_number']} | "
                f"Score: {result['score']:.4f}"
            )

            print(result["text"][:250])

    matching_pages = []

    for page in pdf_data["pages"]:

        text = page["text"].lower()

        if (
            "normalization" in text
            or "normalisation" in text
        ):
            matching_pages.append(
                page["page_number"]
            )

    print(
        "\nPages containing normalization terms:",
        matching_pages,
    )


if __name__ == "__main__":
    test_external_pdf_document_search()