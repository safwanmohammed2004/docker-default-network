
from flask import Flask, request, redirect, render_template_string
import mysql.connector
import os

app = Flask(__name__)

# MySQL configuration
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE")
    )


# Create messages table
def create_table():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INT AUTO_INCREMENT PRIMARY KEY,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    cursor.close()
    connection.close()


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":
        message = request.form.get("message", "").strip()

        if message:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute(
                "INSERT INTO messages (message) VALUES (%s)",
                (message,)
            )

            connection.commit()
            cursor.close()
            connection.close()

        return redirect("/")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM messages ORDER BY id DESC")
    messages = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Docker Message App</title>
        <style>
            body {
                font-family: Arial;
                background: #f4f4f4;
                text-align: center;
                padding: 40px;
            }

            .container {
                background: white;
                padding: 25px;
                max-width: 600px;
                margin: auto;
                border-radius: 10px;
            }

            input {
                padding: 12px;
                width: 65%;
            }

            button {
                padding: 12px;
                background: #2563eb;
                color: white;
                border: none;
                cursor: pointer;
            }

            .message {
                background: #eeeeee;
                padding: 12px;
                margin: 10px;
                border-radius: 5px;
                text-align: left;
                overflow-wrap: anywhere;
            }
        </style>
    </head>

    <body>
        <div class="container">

            <h1>Docker Message Application</h1>

            <h3>Store Your Messages in MySQL</h3>

            <form method="POST">
                <input
                    type="text"
                    name="message"
                    placeholder="Enter your message..."
                    required
                >
                <button type="submit">Save</button>
            </form>

            <h2>Stored Messages</h2>

            {% for msg in messages %}
                <div class="message">
                    <strong>#{{ msg.id }}</strong>
                    {{ msg.message }}
                    <br>
                    <small>{{ msg.created_at }}</small>
                </div>
            {% else %}
                <p>No messages stored yet.</p>
            {% endfor %}

        </div>
    </body>
    </html>
    """, messages=messages)


if __name__ == "__main__":
    create_table()
    app.run(host="0.0.0.0", port=5000)
