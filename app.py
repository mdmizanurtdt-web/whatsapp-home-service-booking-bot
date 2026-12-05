import csv
import os
import requests
from datetime import datetime
from flask import Flask, request
from config import SHEET_URL, SECRET, META_TOKEN, PHONE_NUMBER_ID, VERIFY_TOKEN

app = Flask(__name__)

FILE = "bookings.csv"
services = {"1": "Home Cleaning", "2": "Painting", "3": "Pest Control"}
sessions = {}  # each customer's current step, keyed by phone number

MENU = (
    "Hello! Welcome to Home Service Booking.\n"
    "Please reply with a number:\n"
    "1 - Home Cleaning\n"
    "2 - Painting\n"
    "3 - Pest Control"
)


def save_to_csv(row):
    new_file = not os.path.exists(FILE)
    with open(FILE, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["Timestamp", "Service", "Name", "Address", "Visit Time"])
        writer.writerow(row)


def save_to_sheet(row):
    data = {
        "secret": SECRET,
        "timestamp": row[0],
        "service": row[1],
        "name": row[2],
        "address": row[3],
        "visit_time": row[4],
    }
    try:
        r = requests.post(SHEET_URL, json=data, timeout=10)
        return r.status_code == 200 and r.text.strip() == "ok"
    except requests.RequestException:
        return False


def handle(user, text):
    text = text.strip()

    if text.lower() in ("hi", "hello"):
        sessions[user] = {"step": "service"}
        return MENU

    s = sessions.get(user)
    if s is None:
        return "Sorry, I did not understand. Please type 'hi' to start."

    step = s["step"]

    if step == "service":
        if text in services:
            s["service"] = services[text]
            s["step"] = "name"
            return "You chose " + s["service"] + ".\nWhat is your name?"
        return "Sorry, please reply with 1, 2 or 3."

    if step == "name":
        if text == "":
            return "Sorry, this cannot be empty. What is your name?"
        s["name"] = text
        s["step"] = "address"
        return "Thanks, " + text + "! What is your address?"

    if step == "address":
        if text == "":
            return "Sorry, this cannot be empty. What is your address?"
        s["address"] = text
        s["step"] = "visit_time"
        return "What is your preferred visit time? (example: Friday 3pm)"

    if step == "visit_time":
        if text == "":
            return "Sorry, this cannot be empty. What is your preferred visit time?"
        s["visit_time"] = text
        s["step"] = "confirm"
        return (
            "Please confirm your booking:\n"
            "Service: " + s["service"] + "\n"
            "Name: " + s["name"] + "\n"
            "Address: " + s["address"] + "\n"
            "Visit time: " + s["visit_time"] + "\n\n"
            "Reply yes to confirm or no to cancel."
        )

    if step == "confirm":
        answer = text.lower()
        if answer == "yes":
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            row = [now, s["service"], s["name"], s["address"], s["visit_time"]]
            save_to_csv(row)
            ok = save_to_sheet(row)
            del sessions[user]
            if ok:
                return "Your booking is confirmed and saved. Our team will contact you soon. Thank you!"
            return "Your booking is noted. Our team will contact you soon. Thank you!"
        if answer == "no":
            del sessions[user]
            return "Booking cancelled. Type 'hi' to start again."
        return "Please reply yes or no."

    return "Sorry, something went wrong. Please type 'hi' to start again."


def send_text(to, body):
    url = "https://graph.facebook.com/v25.0/" + PHONE_NUMBER_ID + "/messages"
    headers = {"Authorization": "Bearer " + META_TOKEN, "Content-Type": "application/json"}
    data = {"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": body}}
    try:
        r = requests.post(url, headers=headers, json=data, timeout=10)
        print("Send status:", r.status_code, r.text)
    except requests.RequestException as e:
        print("Send failed:", e)


def send_buttons(to):
    url = "https://graph.facebook.com/v25.0/" + PHONE_NUMBER_ID + "/messages"
    headers = {"Authorization": "Bearer " + META_TOKEN, "Content-Type": "application/json"}
    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": "Hello! Welcome to Home Service Booking.\nPlease choose a service:"},
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": "1", "title": "Home Cleaning"}},
                    {"type": "reply", "reply": {"id": "2", "title": "Painting"}},
                    {"type": "reply", "reply": {"id": "3", "title": "Pest Control"}},
                ]
            },
        },
    }
    try:
        r = requests.post(url, headers=headers, json=data, timeout=10)
        print("Buttons status:", r.status_code, r.text)
    except requests.RequestException as e:
        print("Buttons failed:", e)


@app.route("/webhook", methods=["GET"])
def verify():
    if request.args.get("hub.mode") == "subscribe" and request.args.get("hub.verify_token") == VERIFY_TOKEN:
        return request.args.get("hub.challenge", ""), 200
    return "Forbidden", 403


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    print("GOT:", data, flush=True)
    try:
        value = data["entry"][0]["changes"][0]["value"]
        messages = value.get("messages")
        if messages:
            msg = messages[0]
            user = msg["from"]
            mtype = msg.get("type")
            if mtype == "text":
                text = msg["text"]["body"]
            elif mtype == "interactive":
                text = msg["interactive"]["button_reply"]["id"]
            else:
                text = ""
            reply = handle(user, text)
            if reply == MENU:
                send_buttons(user)
            else:
                send_text(user, reply)
    except Exception as e:
        print("ERROR:", repr(e), flush=True)
    return "ok", 200


if __name__ == "__main__":
    app.run(port=5000)