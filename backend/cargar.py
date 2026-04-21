# importa dependecias
import os
import weaviate
from sentence_transformers import SentenceTransformer
from weaviate.classes.config import Configure, Property, DataType
from dotenv import load_dotenv

# carga el .env
load_dotenv()

WEAVIATE_URL = os.getenv("WEAVIATE_URL")


# Function para crear los chunks
def chunk_text(text, chunk_size=350, overlap=40):
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def crear_coleccion(client):
    if not client.collections.exists("Libro"):
        client.collections.create(
            name="Libro",
            vectorizer_config=Configure.Vectorizer.none(),
            properties=[
                Property(name="texto", data_type=DataType.TEXT),
                Property(name="fuente", data_type=DataType.TEXT),
                Property(name="indice", data_type=DataType.INT),
            ],
        )


def load_documents(filepath, client, model):
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    nombre_libro = os.path.basename(filepath)
    chunks = chunk_text(text)
    crear_coleccion(client)
    coleccion = client.collections.get("Libro")

    for i, chunk in enumerate(chunks):
        vector = model.encode(chunk).tolist()
        coleccion.data.insert(
            properties={"texto": chunk, "indice": i, "fuente": nombre_libro},
            vector=vector,
        )
        print(f"chunk {i+1}/{len(chunks)} guardado - fuente: {nombre_libro}")

    print(f"carga completa: {len(chunks)} chunks guardados de {nombre_libro}")


###pruebas
"""
texto_prueba = "palabra " * 800
chunks = chunk_text(texto_prueba)
print(f"total chunks: {len(chunks)}")
print(f"Palabras en chunk 1: {len(chunks[0].split())}")
print(f"Palabras en chunk 2: {len(chunks[1].split())}")
print(f"Palabras en chunk 2: {len(chunks[2].split())}")

print("Weaviate conectado: ", client.is_ready())
print("Modelo cargado:  ", model)
client.close()


load_documents("uploads/Orgullo y Prejuicio Ingles.txt")


client.close()
"""
