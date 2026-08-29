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
    "page_loaded": "🔔 Người ấy vừa bấm mở liên kết!",
    "story_opened": "📖 Người ấy đã bấm 'Mở câu chuyện' và xem thỏ bước ra",
    "story_text_finished": "✨ Người ấy đã đọc xong toàn bộ câu thoại!",
    "page_exit": "🚪 Người ấy đã thoát / đóng trang web",
    "dev_inspect_attempt": "⚠️ Phát hiện hành vi cố gắng F12 / Inspect mã nguồn!"
}

def send_email_async(subject, content):
    if not (SENDER_EMAIL and SENDER_PASSWORD and RECEIVER_EMAIL):
        return

    def _send():
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"Hộp Thư Nhỏ <{SENDER_EMAIL}>"
            msg["To"] = RECEIVER_EMAIL

            html_body = f"""
            <div style="font-family: Arial, sans-serif; padding: 20px; background: #0f172a; color: #f8fafc; border-radius: 12px; max-width: 500px;">
                <h2 style="color: #93c5fd; margin-bottom: 16px;">{subject}</h2>
                <div style="background: rgba(255,255,255,0.05); padding: 15px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.1); line-height: 1.6;">
                    {content}
                </div>
                <p style="font-size: 12px; color: #64748b; margin-top: 15px;">Thông báo tự động từ Website Xin Lỗi.</p>
            </div>
            """
            msg.attach(MIMEText(html_body, "html", "utf-8"))

            with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout=10) as server:
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
        except Exception as e:
            print(f"[Email Error] {e}")

    threading.Thread(target=_send, daemon=True).start()

@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return resp

@app.route("/api/event", methods=["POST"])
def track_event():
    data = request.get_json(silent=True) or {}
    event_type = str(data.get("type", ""))
    target_user = str(data.get("user", "Khách truy cập (Ẩn danh)"))[:50]
    
    if event_type not in EVENT_TITLES:
        return jsonify({"ok": False}), 400

    client_ip = request.headers.get("x-forwarded-for", request.remote_addr or "Unknown").split(",")[0].strip()
    user_agent = request.headers.get("user-agent", "Unknown Device")
    time_str = datetime.now(timezone.utc).strftime("%H:%M:%S - %d/%m/%Y (UTC)")

    subject = f"[{target_user}] {EVENT_TITLES[event_type]}"
    content = f"""
    <p><strong>👤 Đối tượng:</strong> <span style="color: #38bdf8; font-weight: bold;">{target_user}</span></p>
    <p><strong>🎯 Hành vi:</strong> {EVENT_TITLES[event_type]}</p>
    <p><strong>⏰ Thời gian:</strong> {time_str}</p>
    <p><strong>📍 Địa chỉ IP:</strong> {client_ip}</p>
    <p><strong>📱 Thiết bị:</strong> <span style="font-size: 13px; color: #cbd5e1;">{user_agent}</span></p>
    """

    send_email_async(subject, content)
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
