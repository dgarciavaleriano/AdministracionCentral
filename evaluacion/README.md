# Evaluación del RAG

Borrador del apartado h de la memoria.

## Qué medimos

Si la búsqueda del RAG encuentra el artículo de la Ley 35/2006 del IRPF que responde a cada pregunta. Es lo primero que hay que medir: si el fragmento correcto no llega al modelo, la respuesta no puede citarlo.

## Las preguntas

[preguntas.json](preguntas.json) tiene 34 preguntas:

- 30 como las que haría alguien con su declaración: sueldo, paro, despido, hijos, alquiler, planes de pensiones, venta de la vivienda, etc. Cada una lleva el artículo que la responde, comprobado en el texto consolidado del BOE (versión del 25-11-2026). Unas pocas llevan dos artículos, porque la respuesta está repartida.
- 4 que la ley no responde (IVA, DNI, vacaciones e impuesto de circulación). Sirven para ver si se distinguen de las demás por la distancia.

Los artículos se escriben con el id que usa la API del BOE (`a19`, `a81bis`...), el mismo que guarda el RAG en los metadatos de cada fragmento.

## Las métricas

- **recall@k**: parte de los artículos correctos que sale entre los k primeros fragmentos (k = 1, 3 y 5). Con un solo artículo esperado es 1 si sale y 0 si no.
- **MRR** (rango recíproco medio): 1 si el artículo correcto sale el primero, 1/2 si sale el segundo, 1/3 el tercero... y la media de todas las preguntas. Premia que salga arriba.
- **Distancia del primer fragmento**, con y sin respuesta. Si las preguntas fuera de tema quedan claramente más lejos, se puede fijar un umbral para que el asistente diga que no lo sabe.
- **Latencia**: lo que tarda cada búsqueda (calcular el embedding de la pregunta y consultar Chroma).

## Cómo se ejecuta

Con Chroma levantada, la ley cargada y `GOOGLE_API_KEY` en el `.env`:

```powershell
uv run python src/evaluar.py
```

Escribe los resultados en `resultados.md`.

## Límites

- Solo evalúa la búsqueda, no la respuesta del modelo. El siguiente paso sería comprobar que responde citando el artículo y que dice que no lo sabe en las preguntas fuera de tema.
- Son 30 preguntas escritas por nosotros: sirven para comparar configuraciones (tamaño del fragmento, número de fragmentos), no como una medida absoluta.
