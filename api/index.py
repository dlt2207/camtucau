from flask import Flask, request, jsonify, make_response
from datetime import datetime, timezone
import os, smtplib, threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)

# Cấu hình SMTP Email (Lấy từ Vercel Environment Variables)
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
            msg["From"] = f"Hộp Thư Nhỏ <{SENDER_EMAIL}>"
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

# HTML NỘI DUNG ĐƯỢC NHÚNG TRỰC TIẾP TRÁNH MỌI LỖI TÌM FILE TRÊN VERCEL
HTML_CONTENT = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Một góc nhỏ • Chưa nói hết</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,600&family=Plus+Jakarta+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">
  
  <style>
    :root {
      --bg-sky: #090e15;
      --card-bg: rgba(15, 23, 42, 0.6);
      --card-border: rgba(255, 255, 255, 0.09);
      --text-main: #f8fafc;
      --text-sub: #94a3b8;
      --accent: #93c5fd;
      --font-serif: 'Cormorant Garamond', serif;
      --font-sans: 'Plus Jakarta Sans', sans-serif;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      user-select: none;
      -webkit-user-select: none;
      -webkit-touch-callout: none;
    }

    body {
      background: radial-gradient(circle at 50% 30%, #1e293b 0%, #0f172a 50%, var(--bg-sky) 100%);
      min-height: 100vh;
      font-family: var(--font-sans);
      color: var(--text-main);
      overflow: hidden;
      display: flex;
      justify-content: center;
      align-items: center;
      position: relative;
    }

    .spotlight {
      position: absolute;
      width: 620px;
      height: 620px;
      background: radial-gradient(circle, rgba(147, 197, 253, 0.14) 0%, rgba(56, 189, 248, 0.04) 40%, transparent 70%);
      border-radius: 50%;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      pointer-events: none;
      filter: blur(50px);
    }

    .star {
      position: absolute;
      background: rgba(255, 255, 255, 0.65);
      border-radius: 50%;
      pointer-events: none;
      animation: floatParticle 8s infinite linear;
    }

    @keyframes floatParticle {
      0% { transform: translateY(0) scale(0.8); opacity: 0; }
      50% { opacity: 0.8; }
      100% { transform: translateY(-120px) scale(1.2); opacity: 0; }
    }

    #scene-landing {
      position: absolute;
      z-index: 10;
      width: 90%;
      max-width: 480px;
      background: var(--card-bg);
      backdrop-filter: blur(24px);
      -webkit-backdrop-filter: blur(24px);
      border: 1px solid var(--card-border);
      border-radius: 24px;
      padding: 44px 34px;
      text-align: center;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.7);
      transition: opacity 1.2s cubic-bezier(0.4, 0, 0.2, 1), transform 1.2s cubic-bezier(0.4, 0, 0.2, 1);
    }

    #scene-landing.hide {
      opacity: 0;
      transform: translateY(-20px) scale(0.96);
      pointer-events: none;
    }

    .eyebrow {
      font-size: 0.82rem;
      letter-spacing: 0.2em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 14px;
      font-weight: 500;
    }

    .title {
      font-family: var(--font-serif);
      font-size: 2.1rem;
      font-weight: 600;
      color: #ffffff;
      margin-bottom: 16px;
      line-height: 1.3;
    }

    .description {
      font-size: 0.96rem;
      color: var(--text-sub);
      line-height: 1.7;
      margin-bottom: 32px;
      font-weight: 300;
    }

    .btn-open {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 13px 32px;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.2);
      border-radius: 40px;
      color: #ffffff;
      font-size: 0.96rem;
      font-weight: 500;
      font-family: var(--font-sans);
      cursor: pointer;
      transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }

    .btn-open:hover {
      background: rgba(255, 255, 255, 0.18);
      border-color: var(--accent);
      transform: translateY(-2px);
      box-shadow: 0 10px 25px rgba(147, 197, 253, 0.2);
    }

    #scene-story {
      position: absolute;
      inset: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      opacity: 0;
      pointer-events: none;
      transition: opacity 1s ease;
    }

    #scene-story.active {
      opacity: 1;
      pointer-events: auto;
    }

    .dialogue-box {
      min-height: 120px;
      max-width: 600px;
      width: 90%;
      text-align: center;
      margin-bottom: 25px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      z-index: 5;
    }

    .quote-text {
      font-family: var(--font-serif);
      font-size: 1.85rem;
      font-style: italic;
      color: #ffffff;
      line-height: 1.5;
      text-shadow: 0 2px 10px rgba(0,0,0,0.5);
    }

    .sub-narrative {
      font-size: 0.9rem;
      color: #94a3b8;
      margin-top: 14px;
      opacity: 0;
      transform: translateY(10px);
      transition: opacity 1.2s ease, transform 1.2s ease;
      font-style: italic;
    }

    .sub-narrative.show {
      opacity: 0.85;
      transform: translateY(0);
    }

    .stage-character {
      position: relative;
      width: 240px;
      height: 260px;
      transform: translateX(-120vw);
    }

    .stage-character.walk-in {
      animation: walkIntoCenter 4.2s cubic-bezier(0.25, 1, 0.35, 1) forwards;
    }

    @keyframes walkIntoCenter {
      0% { transform: translateX(-120vw); }
      35% { transform: translateX(-35vw) translateY(-8px); }
      60% { transform: translateX(-10vw) translateY(0px); }
      80% { transform: translateX(3vw) translateY(-4px); }
      100% { transform: translateX(0) translateY(0); }
    }

    .bunny-wrapper {
      position: relative;
      width: 100%;
      height: 100%;
    }

    .stage-character.walk-in .bunny-wrapper {
      animation: characterBreathe 3.6s ease-in-out infinite 4.2s;
    }

    @keyframes characterBreathe {
      0%, 100% { transform: translateY(0) scaleY(1); }
      50% { transform: translateY(-5px) scaleY(1.015); }
    }

    .bunny-svg {
      width: 100%;
      height: 100%;
      filter: drop-shadow(0 20px 30px rgba(0, 0, 0, 0.6));
    }

    .ear-left {
      transform-origin: 45px 75px;
      animation: earTwitchLeft 6s ease-in-out infinite;
    }

    .ear-right {
      transform-origin: 75px 75px;
      animation: earTwitchRight 7s ease-in-out infinite;
    }

    @keyframes earTwitchLeft {
      0%, 80%, 100% { transform: rotate(0deg); }
      85% { transform: rotate(-4deg); }
      90% { transform: rotate(1deg); }
    }

    @keyframes earTwitchRight {
      0%, 75%, 100% { transform: rotate(0deg); }
      82% { transform: rotate(5deg); }
      88% { transform: rotate(-2deg); }
    }

    .eye {
      transform-origin: center;
      animation: eyeBlink 5s infinite;
    }

    @keyframes eyeBlink {
      0%, 95%, 100% { transform: scaleY(1); }
      97% { transform: scaleY(0.1); }
    }

    .hydrangea-bouquet {
      transform-origin: 70px 145px;
      animation: flowerSway 3.6s ease-in-out infinite 4.2s;
    }

    @keyframes flowerSway {
      0%, 100% { transform: rotate(0deg); }
      50% { transform: rotate(-2.5deg); }
    }

    @media (max-width: 600px) {
      .title { font-size: 1.75rem; }
      .quote-text { font-size: 1.4rem; }
      .stage-character { width: 190px; height: 210px; }
    }
  </style>
</head>
<body oncontextmenu="return false;">

  <div class="spotlight"></div>
  <div id="stars-container"></div>

  <main id="scene-landing">
    <div class="eyebrow" id="lbl-eyebrow"></div>
    <h1 class="title" id="lbl-title"></h1>
    <p class="description" id="lbl-desc"></p>
    <button class="btn-open" id="btn-start" aria-label="Mở">
      <span id="lbl-btn"></span>
      <span>→</span>
    </button>
  </main>

  <section id="scene-story" aria-live="polite">
    <div class="dialogue-box">
      <p class="quote-text" id="typewriter-text"></p>
      <p class="sub-narrative" id="sub-narrative"></p>
    </div>

    <div class="stage-character" id="character">
      <div class="bunny-wrapper">
        <svg class="bunny-svg" viewBox="0 0 200 220" fill="none" xmlns="http://www.w3.org/2000/svg">
          <ellipse cx="100" cy="205" rx="55" ry="8" fill="rgba(0,0,0,0.35)" />
          <ellipse cx="68" cy="195" rx="16" ry="10" fill="#E8EEF5" />
          <ellipse cx="132" cy="195" rx="16" ry="10" fill="#E8EEF5" />

          <g class="ear-left">
            <path d="M45 78 C30 20, 52 5, 62 10 C72 15, 62 55, 55 78 Z" fill="#F4F8FC" stroke="#D1DEEB" stroke-width="1.5" />
            <path d="M47 70 C38 30, 52 20, 58 22 C62 26, 56 55, 52 70 Z" fill="#FAD2E1" opacity="0.65" />
          </g>

          <g class="ear-right">
            <path d="M75 78 C80 15, 102 5, 112 12 C120 20, 98 55, 85 78 Z" fill="#F4F8FC" stroke="#D1DEEB" stroke-width="1.5" />
            <path d="M80 70 C85 24, 100 18, 105 22 C108 28, 93 55, 87 70 Z" fill="#FAD2E1" opacity="0.65" />
          </g>

          <ellipse cx="100" cy="150" rx="46" ry="50" fill="#F8FAFD" />
          <path d="M100 115 C75 115, 62 135, 62 165 C62 192, 80 198, 100 198 C120 198, 138 192, 138 165 C138 135, 125 115, 100 115 Z" fill="#FFFFFF" />

          <circle cx="100" cy="92" r="34" fill="#FFFFFF" stroke="#E2ECF6" stroke-width="1" />
          <ellipse cx="88" cy="100" rx="6" ry="3.5" fill="#FFCCD5" opacity="0.65" />
          <ellipse cx="112" cy="100" rx="6" ry="3.5" fill="#FFCCD5" opacity="0.65" />

          <circle class="eye" cx="87" cy="88" r="3.4" fill="#2D3748" />
          <circle cx="88" cy="86.8" r="1.2" fill="#FFFFFF" />
          <circle class="eye" cx="113" cy="88" r="3.4" fill="#2D3748" />
          <circle cx="114" cy="86.8" r="1.2" fill="#FFFFFF" />

          <path d="M98 94 Q100 92 102 94 Q100 97 98 94 Z" fill="#F497AA" />
          <path d="M100 96 L100 99 M97 99 Q100 101 103 99" stroke="#718096" stroke-width="1.2" stroke-linecap="round" fill="none" />

          <g class="hydrangea-bouquet">
            <path d="M72 145 L62 172 M75 147 L70 174 M78 145 L78 172" stroke="#4A7C59" stroke-width="2.2" stroke-linecap="round" />
            <path d="M64 162 Q72 166 78 162 Q72 158 64 162 Z" fill="#E2E8F0" />
            <path d="M68 163 L60 174 M74 163 L79 175" stroke="#CBD5E1" stroke-width="1.5" stroke-linecap="round" />

            <circle cx="60" cy="132" r="9.5" fill="#70A8D6" />
            <circle cx="76" cy="126" r="10.5" fill="#89BDEB" />
            <circle cx="88" cy="135" r="9" fill="#6296C4" />
            <circle cx="74" cy="142" r="10" fill="#A3CDF5" />
            <circle cx="62" cy="144" r="8.5" fill="#5284B0" />
            <circle cx="75" cy="134" r="8" fill="#BFE0FA" />

            <circle cx="60" cy="132" r="1.8" fill="#FFFFFF" />
            <circle cx="76" cy="126" r="1.8" fill="#FFFFFF" />
            <circle cx="88" cy="135" r="1.8" fill="#FFFFFF" />
            <circle cx="74" cy="142" r="1.8" fill="#FFFFFF" />
            <circle cx="62" cy="144" r="1.8" fill="#FFFFFF" />
          </g>

          <ellipse cx="60" cy="145" rx="7" ry="11" transform="rotate(25 60 145)" fill="#FFFFFF" stroke="#E2ECF6" stroke-width="1" />
          <ellipse cx="94" cy="148" rx="7" ry="11" transform="rotate(-35 94 148)" fill="#FFFFFF" stroke="#E2ECF6" stroke-width="1" />
        </svg>
      </div>
    </div>
  </section>

  <script>
    document.addEventListener('keydown', function(e) {
      if (
        e.key === 'F12' ||
        (e.ctrlKey && e.shiftKey && (e.key === 'I' || e.key === 'C' || e.key === 'J')) ||
        (e.ctrlKey && e.key === 'u')
      ) {
        e.preventDefault();
        sendTracking("dev_inspect_attempt");
        return false;
      }
    });

    function _d(b64) {
      const bin = atob(b64);
      const bytes = Uint8Array.from(bin, c => c.charCodeAt(0));
      return new TextDecoder().decode(bytes);
    }

    const _c = {
      e: "beG7mXQgZ8OzYyBuZ+G7j2Mg4oCiIGNoxrBhIG7Ds2kgaOG6v3Q=",
      t: "Q8OzIG3hu5l0IGLDsyBob2EgxJFhbmcgY2jhu50gZW0u",
      d: "S2jDtG5nIHBo4bqjaSBt4buZdCBs4budaSBiw6BvIGNo4buvYS4gQ2jhu4kgbMOgIG3hu5l0IGPDuXUgY2h1eeG7h24gbmjhu4EsIMSRxrDhu6NjIGvhu4MgY2jhuq1tIHRow7RpLg==",
      b: "TeG7nyBjw6J1IGNodXnhu4du",
      q: "4oCcSG9hIGtow7RuZyBjw7MgdOG7mWksIG5nxrDhu51pIGPDsyB04buZaSwgaG9hIMSR4buDIG7Dom5nIG5pdS7igJ0=",
      s: "4oCUIGNow7ogdGjhu48gxJHhurd0IGLDsyBob2EgeHXhu5FuZywgcuG7k2kgbmfGsOG7m2MgbMOqbiBuaMOsbiBlbSDigJQ="
    };

    const urlParams = new URLSearchParams(window.location.search);
    const targetUser = urlParams.get("to") || urlParams.get("u") || urlParams.get("user") || "Người ấy";

    function sendTracking(type) {
      fetch("/api/event", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          type: type,
          user: targetUser
        })
      }).catch(() => {});
    }

    document.addEventListener("DOMContentLoaded", () => {
      sendTracking("page_loaded");

      document.getElementById("lbl-eyebrow").textContent = _d(_c.e);
      document.getElementById("lbl-title").textContent = _d(_c.t);
      document.getElementById("lbl-desc").textContent = _d(_c.d);
      document.getElementById("lbl-btn").textContent = _d(_c.b);

      const starsContainer = document.getElementById("stars-container");
      for (let i = 0; i < 18; i++) {
        const star = document.createElement("div");
        star.className = "star";
        star.style.width = `${Math.random() * 3 + 1.5}px`;
        star.style.height = star.style.width;
        star.style.top = `${Math.random() * 100}%`;
        star.style.left = `${Math.random() * 100}%`;
        star.style.animationDelay = `${Math.random() * 6}s`;
        star.style.animationDuration = `${Math.random() * 5 + 6}s`;
        starsContainer.appendChild(star);
      }

      const btnStart = document.getElementById("btn-start");
      const landing = document.getElementById("scene-landing");
      const story = document.getElementById("scene-story");
      const character = document.getElementById("character");
      const textEl = document.getElementById("typewriter-text");
      const subNarrative = document.getElementById("sub-narrative");
      const fullText = _d(_c.q);
      subNarrative.textContent = _d(_c.s);

      btnStart.addEventListener("click", () => {
        sendTracking("story_opened");
        landing.classList.add("hide");

        setTimeout(() => {
          landing.style.display = "none";
          story.classList.add("active");
          character.classList.add("walk-in");

          setTimeout(() => {
            let index = 0;
            const typingInterval = setInterval(() => {
              if (index < fullText.length) {
                textEl.textContent += fullText.charAt(index);
                index++;
              } else {
                clearInterval(typingInterval);
                sendTracking("story_text_finished");
                setTimeout(() => {
                  subNarrative.classList.add("show");
                }, 600);
              }
            }, 85);
          }, 2800);

        }, 1000);
      });

      window.addEventListener("beforeunload", () => {
        sendTracking("page_exit");
      });
    });
  </script>
</body>
</html>
"""

@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return resp

# Route gốc trả về thẳng trang web (Khắc phục 100% lỗi 404 Flask)
@app.route("/", methods=["GET"])
def home():
    resp = make_response(HTML_CONTENT)
    resp.headers["Content-Type"] = "text/html; charset=utf-8"
    return resp

# Route API Tracking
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
    <p><strong>👤 Đối tượng:</strong> <span style="color: #38bdf8; font-weight: bold;">{target_user}</span></p>
    <p><strong>🎯 Hành vi:</strong> {EVENT_TITLES[event_type]}</p>
    <p><strong>⏰ Thời gian:</strong> {time_str}</p>
    <p><strong>📍 IP:</strong> {client_ip}</p>
    <p><strong>📱 Thiết bị:</strong> {user_agent}</p>
    """

    send_email_async(subject, content)
    return jsonify({"ok": True})
