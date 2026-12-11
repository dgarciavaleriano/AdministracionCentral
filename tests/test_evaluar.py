"""Tests de las métricas de la evaluación del RAG. No llaman a ninguna API."""

import json

from evaluar import CARPETA, rango_reciproco, recall_en_k


def test_recall_en_k_solo_mira_los_k_primeros():
    recuperados = ["a17", "a19", "a7"]
    assert recall_en_k(["a19"], recuperados, 1) == 0
    assert recall_en_k(["a19"], recuperados, 3) == 1


def test_recall_en_k_con_dos_articulos_esperados():
    assert recall_en_k(["a25", "a46"], ["a25", "a7", "a33"], 3) == 0.5


def test_rango_reciproco_segun_el_puesto():
    assert rango_reciproco(["a19"], ["a19", "a17"]) == 1
    assert rango_reciproco(["a19"], ["a17", "a7", "a19"]) == 1 / 3
    assert rango_reciproco(["a19"], ["a17", "a7"]) == 0


def test_las_preguntas_tienen_el_formato_correcto():
    preguntas = json.loads((CARPETA / "preguntas.json").read_text(encoding="utf-8"))
    assert len(preguntas) > 0
    for p in preguntas:
        assert p["pregunta"].strip()
        assert isinstance(p["articulos"], list)
