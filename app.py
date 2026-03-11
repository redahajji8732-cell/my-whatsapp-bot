import os
from flask import Flask, request, jsonify
import google.generativeai as genai
import requests

app = Flask(__name__)

# --- CONFIGURATION ---
GEMINI_API_KEY = "PASTE_YOUR_GEMINI_KEY_HERE"
ACCESS_TOKEN = "PASTE_YOUR_META_PERMANENT_TOKEN_HERE"
PHONE_NUMBER_ID = "PASTE_YOUR_PHONE_NUMBER_ID_HERE"
VERIFY_TOKEN = "reda_bot_123" # You can change this to any password

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    # Meta verifies your server with a GET request
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Failed validation", 403

    # Handle incoming messages with POST
    data = request.get_json()
    try:
        # Extract the message text and sender number
        entry = data['entry'][0]['changes'][0]['value']
        if 'messages' in entry:
            message = entry['messages'][0]
            user_number = message['from']
            user_text = message['text']['body']

            # Send text to Gemini AI
            response = model.generate_content(user_text)
            ai_reply = response.text

            # Send AI reply back to WhatsApp
            send_url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
            headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
            json_data = {
                "messaging_product": "whatsapp",
                "to": user_number,
                "type": "text",
                "text": {"body": ai_reply}
            }
            requests.post(send_url, json=json_data, headers=headers)
            
    except Exception as e:
        print(f"Error: {e}")

    return "OK", 200

if __name__ == "__main__":
    app.run(port=5000)
