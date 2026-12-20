import uuid
from unittest.mock import MagicMock, patch
from api.controllers.documents import DocumentsController
from storage.entities.document import Document


def test_controller_create_document():
    mock_repo = MagicMock()
    controller = DocumentsController(db=MagicMock())
    controller.document_repository = mock_repo

    user_id = uuid.uuid4()
    file_name = "a.txt"
    file_content = b"content"

    expected_document = Document(user_id=user_id, file_name=file_name, file_content=file_content)
    mock_repo.create.return_value = expected_document

    result = controller.create_document(user_id, file_name, file_content)

    assert result == expected_document
    mock_repo.create.assert_called_once()


def test_controller_get_document():
    mock_repo = MagicMock()
    controller = DocumentsController(db=MagicMock())
    controller.document_repository = mock_repo

    id = uuid.uuid4()
    user_id = uuid.uuid4()
    file_name = "a.txt"
    file_content = b"content"

    expected_document = Document(user_id=user_id, file_name=file_name, file_content=file_content)
    mock_repo.get.return_value = expected_document

    result = controller.get_document(id)

    assert result == expected_document
    mock_repo.get.assert_called_once_with(id)


def test_controller_update_document():
    mock_repo = MagicMock()
    controller = DocumentsController(db=MagicMock())
    controller.document_repository = mock_repo

    id = uuid.uuid4()
    user_id = uuid.uuid4()
    file_name = "a.txt"
    file_content = b"content"

    expected_document = Document(user_id=user_id, file_name=file_name, file_content=file_content)
    mock_repo.update.return_value = expected_document

    result = controller.update_document(id, user_id, file_name, file_content)

    assert result == expected_document
    mock_repo.update.assert_called_once()


def test_controller_delete_document():
    mock_repo = MagicMock()
    controller = DocumentsController(db=MagicMock())
    controller.document_repository = mock_repo

    id = uuid.uuid4()
    mock_repo.delete.return_value = True

    result = controller.delete_document(id)

    assert result is True
    mock_repo.delete.assert_called_once_with(id)


def test_controller_get_documents_by_user_id():
    mock_repo = MagicMock()
    controller = DocumentsController(db=MagicMock())
    controller.document_repository = mock_repo

    user_id = uuid.uuid4()
    mock_repo.get_by_user_id.return_value = []

    result = controller.get_documents_by_user_id(user_id)

    assert result == []
    mock_repo.get_by_user_id.assert_called_once_with(user_id)

def test_controller_sync_boe_articulos_legislacion():
    with patch("api.controllers.documents.BOEClient") as mock_boe, \
         patch("api.controllers.documents.RAGEngine") as mock_rag:

        controller = DocumentsController(db=MagicMock())

        mock_boe.return_value.obtener_articulos_boe.return_value = [
            "url1",
            "url2"
        ]

        mock_boe.return_value.obtener_texto_articulo.side_effect = [
            {"article_id": "a1"},
            {"article_id": "a2"}
        ]

        mock_rag.return_value.process_boe_articles.side_effect = [3, 2]

        result = controller.sync_boe_articulos_legislacion()

        assert result == 5
        mock_boe.return_value.obtener_articulos_boe.assert_called_once()
        assert mock_boe.return_value.obtener_texto_articulo.call_count == 2
        assert mock_rag.return_value.process_boe_articles.call_count == 2

def test_controller_sync_boe_articulos_legislacion_without_articles():
    with patch("api.controllers.documents.BOEClient") as mock_boe, \
         patch("api.controllers.documents.RAGEngine") as mock_rag:

        controller = DocumentsController(db=MagicMock())

        mock_boe.return_value.obtener_articulos_boe.return_value = []

        result = controller.sync_boe_articulos_legislacion()

        assert result == 0
        mock_boe.return_value.obtener_articulos_boe.assert_called_once()
        mock_rag.return_value.process_boe_articles.assert_not_called()

def test_controller_sync_boe_articulos_legislacion_article_not_found():
    with patch("api.controllers.documents.BOEClient") as mock_boe, \
         patch("api.controllers.documents.RAGEngine") as mock_rag:

        controller = DocumentsController(db=MagicMock())

        mock_boe.return_value.obtener_articulos_boe.return_value = [
            "url1",
            "url2"
        ]

        mock_boe.return_value.obtener_texto_articulo.side_effect = [
            None,
            {"article_id": "a2"}
        ]

        mock_rag.return_value.process_boe_articles.return_value = 2

        result = controller.sync_boe_articulos_legislacion()

        assert result == 2
        assert mock_boe.return_value.obtener_texto_articulo.call_count == 2
        mock_rag.return_value.process_boe_articles.assert_called_once()

def test_controller_sync_boe_articulos_legislacion_without_chunks():
    with patch("api.controllers.documents.BOEClient") as mock_boe, \
         patch("api.controllers.documents.RAGEngine") as mock_rag:

        controller = DocumentsController(db=MagicMock())

        mock_boe.return_value.obtener_articulos_boe.return_value = ["url1"]

        mock_boe.return_value.obtener_texto_articulo.return_value = {
            "article_id": "a1"
        }

        mock_rag.return_value.process_boe_articles.return_value = 0

        result = controller.sync_boe_articulos_legislacion()

        assert result == 0
        mock_rag.return_value.process_boe_articles.assert_called_once()

def test_controller_sync_boe_articulos_legislacion_processes_all_articles():
    with patch("api.controllers.documents.BOEClient") as mock_boe, \
         patch("api.controllers.documents.RAGEngine") as mock_rag:

        controller = DocumentsController(db=MagicMock())

        mock_boe.return_value.obtener_articulos_boe.return_value = [
            "url1",
            "url2",
            "url3"
        ]

        mock_boe.return_value.obtener_texto_articulo.return_value = {
            "article_id": "a1"
        }

        mock_rag.return_value.process_boe_articles.return_value = 1

        result = controller.sync_boe_articulos_legislacion()

        assert result == 3
        assert mock_boe.return_value.obtener_texto_articulo.call_count == 3
        assert mock_rag.return_value.process_boe_articles.call_count == 3
