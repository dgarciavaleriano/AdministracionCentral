"""Evaluación del RAG: ¿la búsqueda encuentra el artículo de la Ley 35/2006 que
responde a cada pregunta?

Cada pregunta de evaluacion/preguntas.json lleva los artículos que la responden
(vacío si la ley no la responde). Para cada una pedimos al RAG los K fragmentos
más parecidos y miramos si entre ellos está el artículo correcto y en qué puesto.

Necesita Chroma levantada, la ley cargada con el artículo en los metadatos de
cada fragmento (`articulo`, por ejemplo "a19") y GOOGLE_API_KEY en el .env:

    uv run python src/evaluar.py
"""

import json
import time
from datetime import date
from pathlib import Path

K = 5

# La carpeta evaluacion/ está en la raíz del repo, al lado de src/.
CARPETA = Path(__file__).parent.parent / "evaluacion"


def recall_en_k(esperados, recuperados, k):
    """Parte de los artículos esperados que sale entre los k primeros (de 0 a 1)."""
    primeros = recuperados[:k]
    encontrados = 0
    for articulo in esperados:
        if articulo in primeros:
            encontrados += 1
    return encontrados / len(esperados)


def rango_reciproco(esperados, recuperados):
    """1 si el primer fragmento es de un artículo correcto, 1/2 si es el segundo,
    1/3 si es el tercero... y 0 si no sale ninguno. La media de esto es el MRR."""
    for puesto, articulo in enumerate(recuperados, start=1):
        if articulo in esperados:
            return 1 / puesto
    return 0


def media(valores):
    if not valores:
        return 0
    return sum(valores) / len(valores)


def buscar(rag, pregunta):
    """Devuelve el artículo de cada uno de los K fragmentos más cercanos, la
    distancia del primero (cuanto menor, más parecido) y lo que tardó."""
    inicio = time.perf_counter()
    resultados = rag.vector_store.similarity_search_with_score(pregunta, k=K)
    segundos = time.perf_counter() - inicio

    articulos = []
    distancias = []
    for fragmento, distancia in resultados:
        # "?" si el fragmento no lleva el metadato: así se ve en la tabla.
        articulos.append(fragmento.metadata.get("articulo", "?"))
        distancias.append(distancia)

    primera_distancia = None
    if distancias:
        primera_distancia = distancias[0]
    return articulos, primera_distancia, segundos


def main():
    # Se importa aquí y no arriba para que los tests de las métricas no
    # necesiten Chroma ni la clave de Google.
    from services.rag.rag_engine import RAGEngine

    preguntas = json.loads((CARPETA / "preguntas.json").read_text(encoding="utf-8"))
    rag = RAGEngine()

    recall_1 = []
    recall_3 = []
    recall_5 = []
    rangos = []
    distancias_con_respuesta = []
    distancias_fuera_de_tema = []
    latencias = []
    tabla = []  # una línea de la tabla por cada pregunta con respuesta

    for p in preguntas:
        articulos, distancia, segundos = buscar(rag, p["pregunta"])
        latencias.append(segundos)

        # Las preguntas que la ley no responde solo sirven para comparar distancias.
        if not p["articulos"]:
            distancias_fuera_de_tema.append(distancia)
            continue

        esperados = p["articulos"]
        rr = rango_reciproco(esperados, articulos)
        recall_1.append(recall_en_k(esperados, articulos, 1))
        recall_3.append(recall_en_k(esperados, articulos, 3))
        recall_5.append(recall_en_k(esperados, articulos, 5))
        rangos.append(rr)
        distancias_con_respuesta.append(distancia)
        tabla.append(f"| {p['pregunta']} | {', '.join(esperados)} | {', '.join(articulos)} | {round(rr, 2)} |")

    if None in distancias_con_respuesta:
        print("Chroma no ha devuelto nada para alguna pregunta: ¿está cargada la ley?")
        return

    hoy = date.today().strftime("%d-%m-%Y")
    lineas = [
        f"# Resultados de la evaluación ({hoy})",
        "",
        f"{len(tabla)} preguntas con respuesta y {len(distancias_fuera_de_tema)} fuera de tema, K = {K}.",
        "",
        "| Métrica | Valor |",
        "|---|---|",
        f"| recall@1 | {round(media(recall_1), 2)} |",
        f"| recall@3 | {round(media(recall_3), 2)} |",
        f"| recall@5 | {round(media(recall_5), 2)} |",
        f"| MRR | {round(media(rangos), 2)} |",
        f"| Distancia media del primer fragmento, preguntas con respuesta | {round(media(distancias_con_respuesta), 3)} |",
        f"| Distancia media del primer fragmento, preguntas fuera de tema | {round(media(distancias_fuera_de_tema), 3)} |",
        f"| Latencia media por búsqueda (s) | {round(media(latencias), 2)} |",
        f"| Latencia máxima (s) | {round(max(latencias), 2)} |",
        "",
        "## Pregunta a pregunta",
        "",
        "| Pregunta | Esperado | Recuperados (en orden) | RR |",
        "|---|---|---|---|",
    ]
    lineas = lineas + tabla

    informe = "\n".join(lineas) + "\n"
    (CARPETA / "resultados.md").write_text(informe, encoding="utf-8")
    print(informe)


if __name__ == "__main__":
    main()
