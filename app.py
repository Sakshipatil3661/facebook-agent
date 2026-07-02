from flask import Flask, request
from search import search
import requests
import json

app = Flask(__name__)

VERIFY_TOKEN = "My_Token"

PAGE_ACCESS_TOKEN = "EAAWiBrJeoWcBRZBzvVXXSVeHsgnXGIghm8amZACB7n2dxBnKk9LzDbydjdXAeZCkZAvTLYojSRlnlZBaZCYd1vkq6JksHFROeZBC9uY4VemMu3ZBOSG44wI3exnZCvExsr3YPaPimVmkjfddMxUKUP88BnXtV5ZBB7RbBTfKdnG7CRT52vdFRff9oZBdTc0frrXiq8i9IhwFwZDZD"

LLAMA_URL = "http://127.0.0.1:8080/completion"


@app.route("/")
def home():
    return "Messenger AI Assistant Running"


# -----------------------------
# Facebook Verification
# -----------------------------
@app.route("/webhook", methods=["GET"])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200

    return "Verification Failed", 403


# -----------------------------
# AI Response
# -----------------------------
def ask_llama(question):

    company_info = search(question)

    prompt = f"""
You are the official AI Assistant of NeuralStream AgentiX Pvt Ltd.

Answer ONLY using the company information below.

If the answer is not available, reply exactly:

------------------------------

Company Information:

{company_info}

Question:
{question}

Answer:
"""

    payload = {
        "prompt": prompt,
        "n_predict": 120,
        "temperature": 0.2,
        "stop": [
            "Question:",
            "User:"
        ]
    }

    try:

        response = requests.post(
            LLAMA_URL,
            json=payload,
            timeout=60
        )

        print("\nStatus Code:", response.status_code)
        print("\nRaw Response:")
        print(response.text)

        data = response.json()

        # Different llama.cpp versions return different keys

        if "content" in data:
            return data["content"].strip()

        if "response" in data:
            return data["response"].strip()

        if "choices" in data:
            return data["choices"][0]["text"].strip()

        if "completion" in data:
            return data["completion"].strip()

        print("Unknown Response:", data)

        return "Sorry, I couldn't generate a reply."

    except Exception as e:
        print("Exception:", e)
        return "Sorry, I couldn't generate a reply."


# -----------------------------
# Send Messenger Reply
# -----------------------------
def send_message(recipient_id, message):

    url = "https://graph.facebook.com/v23.0/me/messages"

    body = {
        "recipient": {
            "id": recipient_id
        },
        "message": {
            "text": message
        }
    }

    response = requests.post(
        url,
        params={
            "access_token": PAGE_ACCESS_TOKEN
        },
        json=body
    )

    print("\nFacebook Status:", response.status_code)
    print(response.text)


# -----------------------------
# Webhook
# -----------------------------
@app.route("/webhook", methods=["POST"])
def webhook():

    data = request.get_json()

    print(json.dumps(data, indent=4))

    if data.get("object") == "page":

        for entry in data["entry"]:

            for event in entry["messaging"]:

                if "message" not in event:
                    continue

                sender_id = event["sender"]["id"]

                user_message = event["message"].get("text", "")

                print("\nUSER:", user_message)

                ai_reply = ask_llama(user_message)

                print("\nAI:", ai_reply)

                send_message(sender_id, ai_reply)

    return "EVENT_RECEIVED", 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )