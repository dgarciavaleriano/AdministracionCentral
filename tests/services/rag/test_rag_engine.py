from unittest.mock import MagicMock

from services.rag.rag_engine import RAGEngine


def test_process_boe_articles_success():
    rag = RAGEngine.__new__(RAGEngine)
    rag.vector_store = MagicMock()

    article = {
        "article_id": "a1",
        "law_id": "BOE-A-2006-20764",
        "publication_date": "2006-11-29",
        "validity_date": "2007-01-01",
        "title": "Artículo 1",
        "type": "articulo",
        "text": "Texto de prueba del artículo."
    }

    result = rag.process_boe_articles(article)

    assert result == 1
    rag.vector_store._collection.upsert.assert_called_once()

    call_args = rag.vector_store._collection.upsert.call_args.kwargs

    assert call_args["ids"] == ["a1_BOE-A-2006-20764_0"]
    assert "Texto de prueba del artículo." in call_args["documents"][0]
    assert call_args["metadatas"][0]["article_id"] == "a1"


def test_process_boe_articles_without_text():
    rag = RAGEngine.__new__(RAGEngine)
    rag.vector_store = MagicMock()

    article = {
        "article_id": "a1",
        "law_id": "BOE-A-2006-20764",
        "text": ""
    }

    result = rag.process_boe_articles(article)

    assert result == 0
    rag.vector_store._collection.upsert.assert_not_called()


def test_process_boe_articles_without_article():
    rag = RAGEngine.__new__(RAGEngine)
    rag.vector_store = MagicMock()

    result = rag.process_boe_articles(None)

    assert result == 0
    rag.vector_store._collection.upsert.assert_not_called()


def test_process_boe_articles_multiple_chunks():
    rag = RAGEngine.__new__(RAGEngine)
    rag.vector_store = MagicMock()

    article = {
        "article_id": "a1",
        "law_id": "BOE-A-2006-20764",
        "text": "Texto de prueba. " * 300
    }

    result = rag.process_boe_articles(article)

    call_args = rag.vector_store._collection.upsert.call_args.kwargs

    assert result > 1
    assert len(call_args["ids"]) == result
    assert len(set(call_args["ids"])) == result
    assert len(call_args["documents"]) == result
    assert len(call_args["metadatas"]) == result


def test_process_boe_articles_metadata():
    rag = RAGEngine.__new__(RAGEngine)
    rag.vector_store = MagicMock()

    article = {
        "article_id": "a1",
        "law_id": "BOE-A-2006-20764",
        "publication_date": None,
        "validity_date": None,
        "title": None,
        "type": None,
        "text": "Texto de prueba."
    }

    rag.process_boe_articles(article)

    call_args = rag.vector_store._collection.upsert.call_args.kwargs
    metadata = call_args["metadatas"][0]

    assert metadata["publication_date"] == ""
    assert metadata["validity_date"] == ""
    assert metadata["title"] == ""
    assert metadata["type"] == ""