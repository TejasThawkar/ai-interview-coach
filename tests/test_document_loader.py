
from pathlib import Path

from src.rag.document_loader import load_document


def test_load_txt(tmp_path: Path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Java is a programming language.", encoding="utf-8")

    pages = load_document(file_path)

    assert len(pages) == 1
    assert pages[0]["text"] == "Java is a programming language."
    assert pages[0]["source"] == "sample.txt"
    assert pages[0]["page_number"] is None


def test_load_markdown(tmp_path: Path):
    file_path = tmp_path / "sample.md"
    file_path.write_text("# Java\n\nJava supports OOP.", encoding="utf-8")

    pages = load_document(file_path)

    assert len(pages) == 1
    assert "# Java" in pages[0]["text"]


def test_reject_unsupported_file(tmp_path: Path):
    file_path = tmp_path / "sample.docx"
    file_path.write_text("Sample", encoding="utf-8")

    try:
        load_document(file_path)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert "Unsupported file type" in str(error)
