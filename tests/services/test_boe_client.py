from unittest.mock import MagicMock
import requests

from services.boe_client import BOEClient


def test_obtener_articulos_boe_success():
    client = BOEClient()
    client.session = MagicMock()

    xml = """
    <root>
        <bloque id="a1">
            <url>https://boe.es/articulo1</url>
        </bloque>
        <bloque id="a2">
            <url>https://boe.es/articulo2</url>
        </bloque>
        <bloque id="c1">
            <url>https://boe.es/disposicion</url>
        </bloque>
        <bloque id="dadecimoctava">
            <url>https://boe.es/disposicion</url>
        </bloque>
    </root>
    """

    response = MagicMock()
    response.content = xml.encode()
    client.session.get.return_value = response

    result = client.obtener_articulos_boe()

    assert result == [
        "https://boe.es/articulo1",
        "https://boe.es/articulo2",
        "https://boe.es/disposicion"
    ]


def test_obtener_articulos_boe_empty():
    client = BOEClient()
    client.session = MagicMock()

    response = MagicMock()
    response.content = b"<root></root>"
    client.session.get.return_value = response

    result = client.obtener_articulos_boe()

    assert result == []


def test_obtener_articulos_boe_failure():
    client = BOEClient()
    client.session = MagicMock()
    client.session.get.side_effect = requests.RequestException("Connection error")

    result = client.obtener_articulos_boe()

    assert result == []


def test_obtener_articulos_boe_invalid_xml():
    client = BOEClient()
    client.session = MagicMock()

    response = MagicMock()
    response.content = b"<root><bloque>"
    client.session.get.return_value = response

    result = client.obtener_articulos_boe()

    assert result == []


def test_obtener_texto_articulo_success():
    client = BOEClient()
    client.session = MagicMock()

    xml = """
    <root>
        <bloque id="a1" titulo="Artículo 1" tipo="articulo">
            <version id_norma="BOE-A-2006-20764"
                     fecha_publicacion="2006-11-29"
                     fecha_vigencia="2007-01-01">
                <p>Texto del artículo.</p>
            </version>
        </bloque>
    </root>
    """

    response = MagicMock()
    response.content = xml.encode()
    client.session.get.return_value = response

    result = client.obtener_texto_articulo("https://boe.es/articulo1")

    assert result is not None
    assert result["article_id"] == "a1"
    assert result["law_id"] == "BOE-A-2006-20764"
    assert result["title"] == "Artículo 1"
    assert "Texto del artículo." in result["text"]


def test_obtener_texto_articulo_last_version():
    client = BOEClient()
    client.session = MagicMock()

    xml = """
    <root>
        <bloque id="a1">
            <version id_norma="version1">
                <p>Texto antiguo.</p>
            </version>
            <version id_norma="version2">
                <p>Texto actualizado.</p>
            </version>
        </bloque>
    </root>
    """

    response = MagicMock()
    response.content = xml.encode()
    client.session.get.return_value = response

    result = client.obtener_texto_articulo("https://boe.es/articulo1")

    assert result["law_id"] == "version2"
    assert "Texto actualizado." in result["text"]
    assert "Texto antiguo." not in result["text"]


def test_obtener_texto_articulo_without_block():
    client = BOEClient()
    client.session = MagicMock()

    response = MagicMock()
    response.content = b"<root></root>"
    client.session.get.return_value = response

    result = client.obtener_texto_articulo("https://boe.es/articulo1")

    assert result is None


def test_obtener_texto_articulo_without_versions():
    client = BOEClient()
    client.session = MagicMock()

    response = MagicMock()
    response.content = b'<root><bloque id="a1"/></root>'
    client.session.get.return_value = response

    result = client.obtener_texto_articulo("https://boe.es/articulo1")

    assert result is None


def test_obtener_texto_articulo_failure():
    client = BOEClient()
    client.session = MagicMock()
    client.session.get.side_effect = requests.RequestException("Connection error")

    result = client.obtener_texto_articulo("https://boe.es/articulo1")

    assert result is None