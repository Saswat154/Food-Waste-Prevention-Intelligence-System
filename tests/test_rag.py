from rag.ingestion import chunk_text


def test_chunk_text():
    text = "Food safety guidelines require dairy to be stored below 4 degrees Celsius. " * 20
    chunks = chunk_text(text, chunk_size=200, overlap=20)
    assert len(chunks) > 1
    assert all(len(c) <= 200 for c in chunks)
