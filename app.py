import os
import threading
import requests
from flask import Flask, request

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
PUBLIC_URL = os.environ.get("PUBLIC_URL")

# Saldo sementara V1
balances = {}


def telegram_api(method, data=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    response = requests.post(
        url,
        json=data or {},
        timeout=30
    )
    return response.json()


def send_message(chat_id, text):
    telegram_api(
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": text
        }
    )


def handle_update(update):
    message = update.get("message")

    if not message:
        return

    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()

    if chat_id not in balances:
        balances[chat_id] = 0

    if text == "/start":
        send_message(
            chat_id,
            """👋 Selamat datang di NAWA CREATIVE AI™

Creative AI • Visual • Music • Automation

Ubah ide menjadi karya dengan kekuatan AI.

💳 Saldo kamu: 0 kredit

🎨 /image
💳 /saldo
💰 /topup
📜 /history
ℹ️ /help

NAWA CREATIVE AI™"""
        )

    elif text == "/saldo":
        send_message(
            chat_id,
            f"""💳 SALDO KREDIT

Saldo kamu: {balances[chat_id]} kredit"""
        )

    elif text == "/image":
        send_message(
            chat_id,
            """🎨 NAWA AI IMAGE

Fitur Image Generation sedang dipersiapkan.

Pada tahap berikutnya kamu akan bisa mengirim prompt dan mendapatkan gambar AI."""
        )

    elif text == "/topup":
        send_message(
            chat_id,
            """💰 TOP UP KREDIT

Sistem top up sedang dipersiapkan.

Paket kredit akan tersedia setelah sistem pembayaran V1 selesai."""
        )

    elif text == "/history":
        send_message(
            chat_id,
            "📜 Riwayat penggunaan belum tersedia pada V1."
        )

    elif text == "/help":
        send_message(
            chat_id,
            """ℹ️ BANTUAN

/start — Mulai bot
/image — Generate AI Image
/saldo — Cek saldo kredit
/topup — Isi kredit
/history — Riwayat penggunaan
/help — Bantuan"""
        )

    else:
        send_message(
            chat_id,
            "🤖 Perintah belum tersedia.\n\nKetik /help untuk melihat menu."
        )


@app.route("/")
def home():
    return "NAWA CREATIVE AI™ BOT is running."


@app.route("/telegram/webhook", methods=["POST"])
def telegram_webhook():
    update = request.get_json(silent=True)

    if update:
        threading.Thread(
            target=handle_update,
            args=(update,),
            daemon=True
        ).start()

    return "OK", 200

@app.route("/healthz")
def healthz():
    return "OK", 200
def set_webhook():
    if not BOT_TOKEN or not PUBLIC_URL:
        print("BOT_TOKEN atau PUBLIC_URL belum tersedia.")
        return

    webhook_url = f"{PUBLIC_URL.rstrip('/')}/telegram/webhook"

    result = telegram_api(
        "setWebhook",
        {
            "url": webhook_url
        }
    )

    print("Webhook:", result)


if __name__ == "__main__":
    set_webhook()

    port = int(os.environ.get("PORT", 10000))

    app.run(
        host="0.0.0.0",
        port=port
    )
