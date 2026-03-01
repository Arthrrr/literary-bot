# Literary Bot

A conversational bot that answers questions based exclusively on the content
of the TXT books uploaded by the user.

## Technologies
- **Backend:** Python + Flask
- **Vector Database:** Weaviate (Docker)
- **LLM:** Claude Haiku (Anthropic)
- **Frontend:** HTML + CSS + JavaScript

## Prerequisites
- Python 3.10+
- Docker Desktop installed and running 
- API key

## Installation 

1. Clone the respository
   git clone <url>
   cd literacy bot

2. Install dependencies 
   pip install -r requirements.txt --upgrade

3. Set up environment variables
   Create a .env File with:
   API_KEY=your_api_key

4. Start Weaviate
   docker -compose up -d

5. Start the Flask server
   python backend-flask_app.py

6. Open in browser
   http://localhost:8090

## Usage
1. Upload a .txt file 
2. Wait for the upload confirmation
3. type your questions in the chat
4. The bot will give answers based only on the uploaded book content 

## Project Structure
```
literary-bot/
├── backend/
│   ├── cargar.py
│   └── flask_app.py
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── app.js
├── uploads/
├── docker-compose.yml
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```