# Home Service Booking Bot (Demo)

A WhatsApp chatbot that takes home-service bookings and saves them to a Google Sheet automatically.
Built as a portfolio project with Python, Flask and the Meta WhatsApp Cloud API.

## What it does
1. Customer sends `hi`
2. Bot shows 3 services as tap buttons: **Home Cleaning**, **Painting**, **Pest Control**
3. Bot asks for **name**, **address** and **preferred visit time**
4. Bot shows a summary and asks the customer to reply **yes** or **no**
5. On **yes**, the booking is saved as a timestamped row in Google Sheets (and a local CSV backup)
6. Invalid input never crashes the bot; it replies with a helpful message

![Conversation flow](conversation_flow.png)

## Tech stack
- Python 3 and Flask (webhook server)
- Meta WhatsApp Cloud API (text and interactive reply buttons)
- Google Apps Script web app (writes rows to Google Sheets, protected by a shared secret)
- ngrok (public HTTPS URL for local development)

## How it works
```
WhatsApp user -> Meta Cloud API -> POST /webhook (Flask) -> state machine per user
                                                         -> Google Apps Script -> Google Sheet
```
Each user has a small session (service -> name -> address -> visit time -> confirm).
The Apps Script endpoint rejects any request that does not include the correct secret.

## Setup
1. Install dependencies: `pip install flask requests`
2. Copy `config.example.py` to `config.py` and fill in your own values
3. Deploy the Google Apps Script web app (see `apps_script.gs`) and paste its `/exec` URL into `config.py`
4. Run the server: `python app.py`
5. Expose it: `ngrok http 5000`
6. In Meta App Dashboard > WhatsApp > Configuration, set the Callback URL to `https://<your-ngrok-domain>/webhook`, use your verify token, and subscribe to the `messages` field

## Security notes
- `config.py` (tokens and secrets) is git-ignored and never committed
- Use a System User token (does not expire daily) instead of the temporary test token
- Rotate the Apps Script secret if it is ever exposed

## Demo
Add your demo video link here.

## Possible improvements
- Host on Render/Railway instead of ngrok
- Read the service list from a Google Sheet tab so it can be edited without code
- Send booking notifications to the business owner
- Add Bangla language support

## Author
Md Mizanur Rahman Talukder
