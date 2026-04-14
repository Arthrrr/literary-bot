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

2. Create and activate virtual environment
   python -m venv venv
   source venv/bin/activate #MacOS/Linux
   venv\Scripts\activate #Windows

3. Install dependencies
   pip install -r requirements.txt

4. Set up environment variables
   cp .env.example .env
   Open env. and add your Anthropic API KEY
5. Start Weaviate
   docker -compose up -d
   Verify Weaviate is running:
   http://localhost:8080/v1/meta

6. Start the Flask server
   python backend-flask_app.py

7. Open in browser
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
