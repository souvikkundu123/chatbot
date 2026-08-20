from flask import Flask, render_template, request, jsonify
from google import genai
from dotenv import load_dotenv
import os


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()


# ============================================================
# GEMINI API KEY
# ============================================================

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is not found in .env file")


client = genai.Client(api_key=API_KEY)

app = Flask(__name__)


# ============================================================
# TOOL 1 — ADD NUMBERS
# ============================================================

def add_numbers(a: float, b: float) -> dict:

    print("\n🔧 TOOL CALLED: add_numbers")

    result = a + b

    return {
        "operation": "addition",
        "a": a,
        "b": b,
        "result": result
    }


# ============================================================
# TOOL 2 — PRODUCT INFO
# ============================================================

def product_info(product_name: str) -> dict:

    print(f"\n🔧 TOOL CALLED: product_info ({product_name})")

    products = {
        "iphone 15": {
            "name": "iPhone 15",
            "category": "Smartphone",
            "price": 69999,
            "currency": "INR"
        },

        "samsung s24": {
            "name": "Samsung Galaxy S24",
            "category": "Smartphone",
            "price": 74999,
            "currency": "INR"
        },

        "macbook air": {
            "name": "MacBook Air",
            "category": "Laptop",
            "price": 99999,
            "currency": "INR"
        }
    }

    product = products.get(product_name.lower())

    if product:
        return product

    return {
        "error": f"Product '{product_name}' not found."
    }


# ============================================================
# REGISTER TOOLS
# ============================================================

tools = [
    add_numbers,
    product_info
]


# ============================================================
# CHAT SESSION
# ============================================================

chat = client.chats.create(

    model="gemini-3.6-flash",

    config={
        "tools": tools,

        "system_instruction": """
        You are a helpful AI assistant.

        Rules:

        1. Use add_numbers when the user asks you
           to add numbers.

        2. Use product_info when the user asks about
           product information.

        3. For normal questions, answer normally.

        4. Never invent product information.

        5. Be concise and friendly.
        """
    }
)


# ============================================================
# HOME ROUTE
# ============================================================

@app.route("/")
def home():

    return render_template("index.html")


# ============================================================
# CHAT API
# ============================================================

@app.route("/chat", methods=["POST"])
def chat_api():

    try:

        data = request.get_json()

        user_message = data.get("message")

        if not user_message:

            return jsonify({
                "reply": "Please enter a message."
            })

        print("\n👤 USER:", user_message)

        response = chat.send_message(user_message)

        print("🤖 GEMINI:", response.text)

        return jsonify({
            "reply": response.text
        })

    except Exception as e:

        print("\n❌ ERROR:", str(e))

        return jsonify({
            "reply": f"Error: {str(e)}"
        }), 500


# ============================================================
# START FLASK
# ============================================================

if __name__ == "__main__":

    print("===================================")
    print("   Agentic AI Started")
    print("===================================")
    print("Open: http://127.0.0.1:5000")

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=True
    )