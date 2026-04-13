#importa dependecias 
import os
import weaviate
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

#carga el .env
load_dotenv()

WEAVIATE_URL = os.getenv("WEAVIATE_URL")

#conecta a la base en el docker
client = weaviate.connect_to_local()
#carga el sentence 
model =  SentenceTransformer("all-MiniLM-L6-v2")

#Funcion para crear los chunks
def chunk_text(text, chunk_size = 350, overlap = 40):
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

def crear_coleccion():
    #para no crear colecciones repetidas
    if client.collections.exists("Libro"):
        client.collections.delete("Libro")
    
    client.collections.create(
        name = "Libro", 
        vectorizer_config = weaviate.classes.config.Configure.Vectorizer.none()
    )

def load_documents(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()
    
    chunks = chunk_text(text)

    crear_coleccion()

    coleccion = client.collections.get("Libro")
    
    for i, chunk in enumerate(chunks):
        vector = model.encode(chunk).tolist() # convierte el chunk en un vector
        coleccion.data.insert( 
            properties={"texto": chunk, "indice": i},
            vector = vector
        ) #guarda el chunk y el vector en la base  
        print(f"chunk {i+1}/{len(chunks)} guardado")
    
    print(f"carga completa:  {len(chunks)} chunks guardados" )

###pruebas
'''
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
'''

client.close()
