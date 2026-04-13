// default port 5000
const FLASK_API_URL = 'http://127.0.0.1:5000';
let activeDocument = null;

const fileInput = document.getElementById('file-input');
const uploadStatus = document.getElementById('upload-status');
const activeDocLabel = document.getElementById('active-doc');
const docList = document.getElementById('doc-list');
const emptyState = document.getElementById('empty-state');

const chatInput = document.getElementById('chat-input');
const btnSend = document.getElementById('btn-send');
const messagesDiv = document.getElementById('messages');


fileInput.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    uploadStatus.textContent = 'Enviando al Gateway...';
    uploadStatus.style.color = '#3b82f6'; // Azul

    const formData = new FormData();
    formData.append('file', file);

    try {
        
        const response = await fetch(`${FLASK_API_URL}/upload`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`Error en el servidor: ${response.status}`);
        }
        
        activeDocument = file.name;
        activeDocLabel.textContent = activeDocument;
        uploadStatus.textContent = '¡Vectorizado con éxito!';
        uploadStatus.style.color = '#10b981'; // Verde

        if (emptyState) emptyState.style.display = 'none';
        const li = document.createElement('li');
        li.textContent = file.name;
        li.classList.add('active'); 
        docList.appendChild(li);

        appendMessage(`He procesado y guardado "${file.name}" en la base de datos vectorial. ¿Qué te gustaría consultar?`, 'bot');
        
        // Borrar status luego de 3 segundos
        setTimeout(() => { uploadStatus.textContent = ''; }, 3000);

    } catch (error) {
        console.error(error);
        uploadStatus.textContent = 'Error al procesar el archivo.';
        uploadStatus.style.color = '#ef4444'; // Rojo
    }
});

async function sendMessage() {
    const text = chatInput.value.trim();
    if (!text) return;

    if (!activeDocument) {
        alert('Debes subir un documento antes de consultar.');
        return;
    }

    appendMessage(text, 'user');
    chatInput.value = '';

    try {
        const response = await fetch(`${FLASK_API_URL}/query`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question: text, document: activeDocument })
        });
        
        if (!response.ok) {
            throw new Error(`Error en el servidor: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Revisar que flask devuelva answer
        appendMessage(data.answer, 'bot');

    } catch (error) {
        console.error(error);
        appendMessage('Lo siento, hubo un error al conectar con el Orquestador RAG o el Motor de inferencia.', 'bot');
    }
}

btnSend.addEventListener('click', sendMessage);
chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});

function appendMessage(text, role) {
    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message', role);
    
    // Imagen del bot
    const avatarDiv = document.createElement('div');
    avatarDiv.classList.add('avatar');
    avatarDiv.textContent = role === 'bot' ? '🤖' : '👤';

    const bubbleDiv = document.createElement('div');
    bubbleDiv.classList.add('bubble');
    bubbleDiv.textContent = text;

    msgDiv.appendChild(avatarDiv);
    msgDiv.appendChild(bubbleDiv);
    
    messagesDiv.appendChild(msgDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}