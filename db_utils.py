
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()


def get_db_connection():
    """Establishes a secure connection to TiDB Cloud."""
    try:
        connection = mysql.connector.connect(
            host=os.environ.get("DB_HOST"),
            port=int(os.environ.get("DB_PORT", 4000)),
            user=os.environ.get("DB_USER"),
            password=os.environ.get("DB_PASSWORD"),
            database=os.environ.get("DB_NAME"),

            # Secure TLS connection
            ssl_ca=os.environ.get("DB_SSL_CA"),
            ssl_verify_cert=True,
            ssl_verify_identity=True,

            connection_timeout=15
        )

        if connection.is_connected():
            print("Successfully connected to TiDB Cloud!")
            return connection

    except Error as e:
        print(f"Database connection error: {e}")

    return None


def find_answer_in_knowledge_base(message):
    """Searches the knowledge_base table for a matching answer."""
    connection = get_db_connection()

    if not connection:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        message = message.strip().lower()

        cursor.execute(
            "SELECT question, answer FROM knowledge_base"
        )

        rows = cursor.fetchall()

        for row in rows:
            db_question = row["question"].strip().lower()

            if message == db_question:
                return row["answer"]

        return None

    except Error as e:
        print(f"Error searching knowledge base: {e}")
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()


def save_message(user_message, bot_response):
    """Stores the user message and bot response in the messages table."""
    connection = get_db_connection()

    if not connection:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO messages (user_message, bot_response)
            VALUES (%s, %s)
        """

        cursor.execute(query, (user_message, bot_response))
        connection.commit()

        return True

    except Error as e:
        print(f"Error saving message: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
