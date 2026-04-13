from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

# Endpoints: @app.route('/upload') y @app.route('/query')