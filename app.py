from flask import Flask, render_template, request, jsonify
from chatbot_engine import get_response

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    user_query = request.json.get('query', '')
    result = get_response(user_query)
    # result is now a dict: { text, charts, dashboard }
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)