import os
import atexit
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
import weaviate
import anthropic
from sentence_transformers import SentenceTransformer
from cargar import load_documents
import numpy as np
from rank_bm25 import BM25Okapi

load_dotenv()

app = Flask(
    __name__, template_folder="../templates", static_folder="../static"
)  # para que se encuentre el FrontEnd
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# conecta a la base en el docker
client = weaviate.connect_to_local()
# carga el sentence
model = SentenceTransformer("all-MiniLM-L6-v2")
# para conectarse con claude
client_anthropic = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/load", methods=["POST"])
def load():
    if "file" not in request.files:
        return jsonify({"error": "No se envío ningún archivo "}), 400

    file = request.files["file"]

    if not file.filename.endswith(".txt"):
        return jsonify({"error": "Solo se aceptan archivos .txt"}), 400

    filepath = f"uploads/{file.filename}"
    file.save(filepath)

    load_documents(filepath, client, model)

    return jsonify({"message": "Libro cargado correctamente!!"})


@app.route("/ask", methods=["GET"])
def ask():
    question = request.args.get("q")

    if not question:
        return jsonify({"error": "No se envio ninguna pregunta"}), 400

    question_vector = np.array(model.encode(question).tolist())
    coleccion = client.collections.get("Libro")

    # Traer todos los chunks con sus vectores
    todos = coleccion.query.fetch_objects(limit=2000, include_vector=True)

    textos = [obj.properties["texto"] for obj in todos.objects]
    fuentes = [obj.properties.get("fuente", "desconocido") for obj in todos.objects]

    # Similitud semantica (vectores)
    scores_semanticos = []
    for obj in todos.objects:
        vector = np.array(obj.vector["default"])
        similitud = np.dot(question_vector, vector) / (
            np.linalg.norm(question_vector) * np.linalg.norm(vector)
        )
        scores_semanticos.append(similitud)

    # Similitud por keywords (BM25)
    tokenized_corpus = [texto.lower().split() for texto in textos]
    bm25 = BM25Okapi(tokenized_corpus)
    scores_bm25 = bm25.get_scores(question.lower().split())

    # Normalizar scores entre 0 y 1
    def normalizar(scores):
        min_s = min(scores)
        max_s = max(scores)
        if max_s == min_s:
            return [0.5] * len(scores)
        return [(s - min_s) / (max_s - min_s) for s in scores]

    sem_norm = normalizar(scores_semanticos)
    bm25_norm = normalizar(scores_bm25)

    # Combinar scores (alpha controla el balance: 0.5 = igual peso)
    alpha = 0.5
    scores_hybrid = [
        alpha * sem + (1 - alpha) * bm25 for sem, bm25 in zip(sem_norm, bm25_norm)
    ]

    # Agrupar por fuente y tomar los 3 mejores de cada libro
    chunks_por_fuente = {}
    for i, obj in enumerate(todos.objects):
        fuente = fuentes[i]
        if fuente not in chunks_por_fuente:
            chunks_por_fuente[fuente] = []
        chunks_por_fuente[fuente].append((scores_hybrid[i], textos[i]))

    context_parts = []
    for fuente, chunks in chunks_por_fuente.items():
        chunks.sort(key=lambda x: x[0], reverse=True)
        for score, texto in chunks[:3]:
            context_parts.append(f"[Fuente: {fuente}]\n{texto}")

    context = "\n\n".join(context_parts)

    system_prompt = """Eres un asistente literario que ayuda a las personas a 
    entender y explorar los libros que han cargado. 
    Responde basándote en el contexto proporcionado de los libros cargados.
    Puedes hacer inferencias razonables y comparaciones entre los libros si el 
    contexto lo permite. Si se te pregunta de dónde viene la información, 
    menciona el nombre del libro. Si definitivamente no hay información relevante 
    en el contexto, indícalo claramente pero de forma amable."""

    response = client_anthropic.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": f"Contexto:\n{context}\n\nPregunta: {question}",
            }
        ],
    )

    return jsonify({"answer": response.content[0].text})


if __name__ == "__main__":
    app.run(port=8090, debug=True)

atexit.register(client.close)
