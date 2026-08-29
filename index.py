from flask import Flask, request, jsonify
from datetime import datetime, timezone
import os, smtplib, threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)

SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 465))
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "")
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD", "")
RECEIVER_EMAIL = os.environ.get("RECEIVER_EMAIL", "")

EVENT_TITLES = {
    "page_loaded": "🔔 Người ấy vừa bấm mở link!",
    "story_opened": "📖 Người ấy đã bấm 'Mở câu chuyện' và xem thỏ bước ra",
    "story_text_finished": "✨ Người ấy đã đọc xong câu thoại!",
    "page_exit": "🚪 Người ấy đã đóng trang web",
    "dev_inspect_attempt": "⚠️ Phát hiện hành vi cố gắng F12 / Inspect code!"
}

def send_email_async(subject, content):
    if not (SENDER_EMAIL and SENDER_PASSWORD and RECEIVER_EMAIL):
        return

    def _send():
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"Thông Báo <{SENDER_EMAIL}>"
            msg["To"] = RECEIVER_EMAIL

            html = f"""
            <div style="font-family: Arial, sans-serif; padding: 18px; background: #0f172a; color: #f8fafc; border-radius: 10px; max-width: 480px;">
                <h3 style="color: #93c5fd; margin-bottom: 12px;">{subject}</h3>
                <div style="background: rgba(255,255,255,0.06); padding: 14px; border-radius: 8px; font-size: 14px; line-height: 1.6;">
                    {content}
                </div>
            </div>
            """
            msg.attach(MIMEText(html, "html", "utf-8"))

            with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout=10) as server:
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
        except Exception as err:
            print(f"[Email Error] {err}")

    threading.Thread(target=_send, daemon=True).start()

@app.route("/api/event", methods=["POST"])
def track():
    data = request.get_json(silent=True) or {}
    event_type = str(data.get("type", ""))
    target_user = str(data.get("user", "Khách truy cập"))[:50]

    if event_type not in EVENT_TITLES:
        return jsonify({"ok": False}), 400

    client_ip = request.headers.get("x-forwarded-for", request.remote_addr or "Unknown").split(",")[0].strip()
    user_agent = request.headers.get("user-agent", "Unknown Device")
    time_str = datetime.now(timezone.utc).strftime("%H:%M:%S - %d/%m/%Y (UTC)")

    subject = f"[{target_user}] {EVENT_TITLES[event_type]}"
    content = f"""
    <p><strong>👤 Đối tượng:</strong> <span style="color: #38bdf8;">{target_user}</span></p>
    <p><strong>🎯 Hành vi:</strong> {EVENT_TITLES[event_type]}</p>
    <p><strong>⏰ Thời gian:</strong> {time_str}</p>
    <p><strong>📍 IP:</strong> {client_ip}</p>
    <p><strong>📱 Thiết bị:</strong> {user_agent}</p>
    """

    send_email_async(subject, content)
    return jsonify({"ok": True})
