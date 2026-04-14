import os 
import atexit
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
import weaviate
import anthropic
from sentence_transformers import SentenceTransformer 
from cargar import load_documents

load_dotenv()

app = Flask(__name__, template_folder = "../templates", static_folder = "../static") #para que se encuentre el FrontEnd
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

#conecta a la base en el docker
client = weaviate.connect_to_local()
#carga el sentence 
model =  SentenceTransformer("all-MiniLM-L6-v2")
#para conectarse con claude
client_anthropic = anthropic.Anthropic(api_key = ANTHROPIC_API_KEY )

@app.route("/")

def index():
    return render_template("index.html")

@app.route("/load", methods = ["POST"])
def load():
    if "file" not in request.files:
        return jsonify({"error": "No se envío ningún archivo "}), 400
    
    file = request.files["file"]

    if not file.filename.endswith(".txt"):
        return jsonify({"error": "Solo se aceptan archivos .txt"}), 400
    
    filepath = f"uploads/{file.filename}"
    file.save(filepath)

    load_documents(filepath, client, model)

    return jsonify({"message":  "Libro cargado correctamente!!"})

@app.route("/ask", methods = ["GET"])
def ask():
    question = request.args.get("q")

    if not question:
        return jsonify({"error": "No se envió ninguna pregunta"}), 400
    
    
    question_vector = model.encode(question).tolist() #para vectorizar la pregunta 

    coleccion = client.collections.get("Libro")
    results = coleccion.query.near_vector(
        near_vector=question_vector, 
        limit = 10
    ) #se ejecuta el algoritmo para buscar los chunks relevantes a la pregunta

    context = "\n\n".join([obj.properties["texto"] for obj in results.objects]) #con los chunks que se recuperen, crea el contexto

    #Prompt para la LLM
    system_prompt = """ Eres un asistente literario encargado de ayudar a las personas a entender mejor los libros que leen.
    Responde UNICAMENTE basandote en el siguiente contexto extraido de los libros cargados.
    Si la information no esta en el contexto, responde EXACTAMENTE: 'No encontré information sobre eso en el libro cargado.'
    No uses conocimiento externo bajo ninguna circunstancia""" 

    #Llamar a la LLM
    response = client_anthropic.messages.create(
        model = "claude-haiku-4-5-20251001",
        max_tokens = 1024,
        system = system_prompt,
        messages = [{
            "role": "user",
            "content": f"Contexto: \n{context}\n\nPregunta: {question}"
        }]
    )

    return jsonify({"answer": response.content[0].text})

if __name__=="__main__":
    app.run(port=8090, debug=True)







atexit.register(client.close)