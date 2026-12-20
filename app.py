
import os
import requests

from dotenv import load_dotenv
load_dotenv()

from flask_cors import CORS
from flask import Flask, request, jsonify

from werkzeug.security import generate_password_hash, check_password_hash

from db_utils import (
    find_answer_in_knowledge_base,
    save_message,
    get_db_connection
)

app = Flask(__name__)
CORS(app)


# ---------------- HOME ROUTE ---------------- #

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'message': 'Aquaculture Chatbot API is running!'
    }), 200


# ---------------- CHAT ROUTE ---------------- #

@app.route('/chat', methods=['POST'])
def chat():

    data = request.get_json(silent=True)

    if not data or 'message' not in data:
        return jsonify({
            'error': 'Missing "message" in JSON body'
        }), 400

    user_message = data['message']

    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify({
            'error': 'Message must be a non-empty string'
        }), 400

    user_message = user_message.strip()

    # First search the TiDB knowledge base
    answer = find_answer_in_knowledge_base(user_message)

    # If no database answer, use Ollama through Cloudflare
    if not answer:

        ollama_prompt = f"""
You are an aquaculture chatbot.

Rules:
1. Answer only aquaculture and fish farming questions.
2. Keep answers short and simple.
3. Never generate Chinese or other languages.
4. Never generate extra instructions.
5. If the question is NOT related to aquaculture or fish farming,
ALWAYS reply with EXACTLY this sentence and nothing else:
"I am an aquaculture specialist so ask me aquaculture related questions."

User question:
{user_message}
"""

        proxy_url = os.getenv("OLLAMA_PROXY_URL")
        proxy_token = os.getenv("OLLAMA_PROXY_TOKEN")

        if not proxy_url or not proxy_token:
            return jsonify({
                'error': 'AI service configuration is missing'
            }), 503

        try:
            response = requests.post(
                proxy_url,
                headers={
                    "Authorization": f"Bearer {proxy_token}"
                },
                json={
                    "model": "phi3",
                    "prompt": ollama_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.2
                    }
                },
                timeout=150
            )

            response.raise_for_status()

            result = response.json()
            answer = result.get("response")

            if not answer:
                return jsonify({
                    'error': 'No response received from Ollama'
                }), 502

        except (requests.exceptions.RequestException, ValueError):
            return jsonify({
                'error': 'Unable to connect to the AI service'
            }), 502

    # Save conversation in TiDB
    save_message(user_message, answer)

    return jsonify({
        'response': answer
    }), 200


# ---------------- SIGNUP ROUTE ---------------- #

@app.route('/signup', methods=['POST'])
def signup():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            'error': 'Invalid JSON request'
        }), 400

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({
            'error': 'Username, email and password are required'
        }), 400

    hashed_password = generate_password_hash(password)

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if not connection:
            raise Exception("Database connection failed")

        cursor = connection.cursor()

        query = "SELECT * FROM users WHERE email = %s"
        cursor.execute(query, (email,))

        existing_user = cursor.fetchone()

        if existing_user:
            return jsonify({
                'message': 'Email already exists'
            }), 400

        insert_query = """
        INSERT INTO users (username, email, password)
        VALUES (%s, %s, %s)
        """

        values = (username, email, hashed_password)

        cursor.execute(insert_query, values)
        connection.commit()

        return jsonify({
            'message': 'User registered successfully'
        }), 201

    except Exception:
        if connection:
            connection.rollback()

        return jsonify({
            'error': 'Unable to register user'
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ---------------- LOGIN ROUTE ---------------- #

@app.route('/login', methods=['POST'])
def login():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            'error': 'Invalid JSON request'
        }), 400

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({
            'error': 'Email and password are required'
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if not connection:
            raise Exception("Database connection failed")

        cursor = connection.cursor(dictionary=True)

        query = "SELECT * FROM users WHERE email = %s"
        cursor.execute(query, (email,))

        user = cursor.fetchone()

        if user and check_password_hash(user['password'], password):
            return jsonify({
                'message': 'Login successful'
            }), 200

        return jsonify({
            'message': 'Invalid email or password'
        }), 401

    except Exception:
        return jsonify({
            'error': 'Unable to login'
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ---------------- APPLICATION START ---------------- #

if __name__ == '__main__':
    app.run(debug=False, port=5000)
