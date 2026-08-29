from flask import Flask, request, jsonify, make_response
from datetime import datetime, timezone
import os, smtplib, threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)

# Cấu hình biến môi trường gửi Mail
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

# TOÀN BỘ GIAO DIỆN & DIỄN HOẠT VECTOR CHUYÊN SÂU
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
      --sky-top: #1a162b;
      --sky-mid: #382744;
      --sky-bottom: #66435a;
      --ground-far: #1f363d;
      --ground-near: #13242a;
      --card-bg: rgba(26, 22, 43, 0.65);
      --card-border: rgba(255, 255, 255, 0.12);
      --text-main: #fdfbf7;
      --text-sub: #cbd5e1;
      --accent: #fbcfe8;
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
      background: linear-gradient(180deg, var(--sky-top) 0%, var(--sky-mid) 45%, var(--sky-bottom) 75%, var(--ground-far) 85%, var(--ground-near) 100%);
      min-height: 100vh;
      font-family: var(--font-sans);
      color: var(--text-main);
      overflow: hidden;
      display: flex;
      justify-content: center;
      align-items: center;
      position: relative;
    }

    /* BẦU TRỜI & ĐỒI CỎ NGHỆ THUẬT */
    .moon {
      position: absolute;
      top: 12%;
      right: 18%;
      width: 68px;
      height: 68px;
      border-radius: 50%;
      box-shadow: -8px 8px 0 2px #fff3d1, -8px 8px 25px rgba(255, 243, 209, 0.4);
      opacity: 0.85;
      pointer-events: none;
    }

    .stars-layer {
      position: absolute;
      inset: 0;
      pointer-events: none;
    }

    .star {
      position: absolute;
      background: #ffffff;
      border-radius: 50%;
      opacity: 0.6;
      animation: twinkle 4s infinite ease-in-out;
    }

    @keyframes twinkle {
      0%, 100% { opacity: 0.3; transform: scale(0.8); }
      50% { opacity: 0.9; transform: scale(1.2); }
    }

    .hill-far {
      position: absolute;
      bottom: 0;
      left: -10%;
      width: 120%;
      height: 160px;
      background: radial-gradient(ellipse at center top, #233b43 0%, var(--ground-far) 70%);
      border-radius: 50% 50% 0 0 / 100% 100% 0 0;
      opacity: 0.9;
      pointer-events: none;
    }

    .hill-near {
      position: absolute;
      bottom: -30px;
      left: -5%;
      width: 110%;
      height: 140px;
      background: radial-gradient(ellipse at center top, #182e36 0%, var(--ground-near) 80%);
      border-radius: 50% 50% 0 0 / 100% 100% 0 0;
      pointer-events: none;
      box-shadow: 0 -10px 30px rgba(0,0,0,0.5);
    }

    .soft-glow {
      position: absolute;
      width: 500px;
      height: 400px;
      background: radial-gradient(circle, rgba(251, 207, 232, 0.15) 0%, rgba(244, 114, 182, 0.05) 50%, transparent 80%);
      border-radius: 50%;
      bottom: 60px;
      left: 50%;
      transform: translateX(-50%);
      pointer-events: none;
      filter: blur(40px);
    }

    /* MÀN 1: CARD MỞ ĐẦU */
    #scene-landing {
      position: absolute;
      z-index: 20;
      width: 90%;
      max-width: 480px;
      background: var(--card-bg);
      backdrop-filter: blur(20px);
      -webkit-backdrop-filter: blur(20px);
      border: 1px solid var(--card-border);
      border-radius: 24px;
      padding: 44px 34px;
      text-align: center;
      box-shadow: 0 25px 50px -10px rgba(0, 0, 0, 0.65);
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
      font-size: 2.15rem;
      font-weight: 600;
      color: #ffffff;
      margin-bottom: 16px;
      line-height: 1.3;
    }

    .description {
      font-size: 0.96rem;
      color: var(--text-sub);
      line-height: 1.75;
      margin-bottom: 32px;
      font-weight: 300;
    }

    .btn-open {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 13px 34px;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.22);
      border-radius: 40px;
      color: #ffffff;
      font-size: 0.96rem;
      font-weight: 500;
      font-family: var(--font-sans);
      cursor: pointer;
      transition: all 0.3s ease;
    }

    .btn-open:hover {
      background: rgba(255, 255, 255, 0.2);
      border-color: var(--accent);
      transform: translateY(-2px);
      box-shadow: 0 10px 25px rgba(251, 207, 232, 0.25);
    }

    /* MÀN 2: CHÚ THỎ & CÂU CHUYỆN */
    #scene-story {
      position: absolute;
      inset: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-end;
      padding-bottom: 75px;
      opacity: 0;
      pointer-events: none;
      transition: opacity 1.2s ease;
      z-index: 10;
    }

    #scene-story.active {
      opacity: 1;
      pointer-events: auto;
    }

    .dialogue-box {
      position: absolute;
      top: 18%;
      max-width: 600px;
      width: 90%;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      z-index: 15;
    }

    .quote-text {
      font-family: var(--font-serif);
      font-size: 1.95rem;
      font-style: italic;
      color: #ffffff;
      line-height: 1.5;
      text-shadow: 0 4px 15px rgba(0,0,0,0.6);
      min-height: 2.2em;
    }

    .sub-narrative {
      font-size: 0.92rem;
      color: #cbd5e1;
      margin-top: 14px;
      opacity: 0;
      transform: translateY(10px);
      transition: opacity 1.4s ease, transform 1.4s ease;
      font-style: italic;
    }

    .sub-narrative.show {
      opacity: 0.9;
      transform: translateY(0);
    }

    /* KHUNG THỎ DI CHUYỂN TỪ TRÁI VÀO GIỮA VÀ CÁC PHA DIỄN HOẠT */
    .stage-character {
      position: relative;
      width: 240px;
      height: 270px;
      transform: translateX(-120vw);
    }

    /* 1. Đi chậm rãi, ngập ngừng, e sợ từ bên trái vào giữa */
    .stage-character.play-acting {
      animation: timidWalkIn 6.0s cubic-bezier(0.3, 0, 0.2, 1) forwards;
    }

    @keyframes timidWalkIn {
      0% {
        transform: translateX(-120vw) translateY(0);
      }
      25% {
        transform: translateX(-65vw) translateY(-4px); /* bước ngập ngừng */
      }
      45% {
        transform: translateX(-35vw) translateY(0);
      }
      70% {
        transform: translateX(-10vw) translateY(-4px);
      }
      85% {
        transform: translateX(2vw) translateY(0); /* hơi nhón chân dè chừng */
      }
      100% {
        transform: translateX(0) translateY(0);
      }
    }

    /* CHUYỂN ĐỘNG PHÂN TẦNG: CÚI ĐẦU SÂU -> NÂNG HOA -> NGƯỚC MẮT */
    .bunny-rig-body {
      transform-origin: 100px 200px;
    }

    .stage-character.play-acting .bunny-rig-body {
      animation: deepBowAndHold 11s ease-in-out forwards;
    }

    @keyframes deepBowAndHold {
      0%, 50% { transform: translateY(0) rotate(0deg); }
      60% { transform: translateY(8px) rotate(8deg); } /* Cúi người tạ lỗi */
      72% { transform: translateY(12px) rotate(12deg); } /* Cúi sâu nhất */
      84% { transform: translateY(4px) rotate(2deg); } /* Hơi nâng người dậy */
      100% { transform: translateY(0) rotate(0deg); }
    }

    /* ĐẦU THỎ & TAI CỤP BUỒN */
    .bunny-rig-head {
      transform-origin: 100px 105px;
    }

    .stage-character.play-acting .bunny-rig-head {
      animation: headSadActing 11s ease-in-out forwards;
    }

    @keyframes headSadActing {
      0%, 50% { transform: rotate(0deg); }
      62% { transform: translateY(6px) rotate(15deg); } /* Cúi gập đầu tạ lỗi */
      75% { transform: translateY(8px) rotate(18deg); }
      86% { transform: translateY(2px) rotate(-4deg); } /* Khẽ ngước lên */
      100% { transform: translateY(0) rotate(-2deg); } /* Ngước nhìn người ấy */
    }

    .ear-left {
      transform-origin: 50px 75px;
      animation: earSadDroopLeft 7s ease-in-out infinite;
    }

    .ear-right {
      transform-origin: 75px 75px;
      animation: earSadDroopRight 8s ease-in-out infinite;
    }

    @keyframes earSadDroopLeft {
      0%, 100% { transform: rotate(-8deg); }
      50% { transform: rotate(-14deg); }
    }

    @keyframes earSadDroopRight {
      0%, 100% { transform: rotate(8deg); }
      50% { transform: rotate(15deg); }
    }

    /* ĐÔI TAY RUN RUN NÂNG BÓ HOA */
    .bunny-rig-arms {
      transform-origin: 75px 150px;
    }

    .stage-character.play-acting .bunny-rig-arms {
      animation: raiseHydrangea 11s ease-in-out forwards;
    }

    @keyframes raiseHydrangea {
      0%, 65% { transform: translateY(0) scale(1); }
      75% { transform: translateY(-4px) scale(1.02); }
      88% { transform: translateY(-12px) translateX(4px) scale(1.06); } /* Dâng nhẹ bó hoa lên */
      100% { transform: translateY(-10px) translateX(3px) scale(1.05); }
    }

    /* CHỚP MẮT ĐƯỢM BUỒN & NHỊP THỞ VỀ SAU */
    .eye {
      transform-origin: center;
      animation: sadBlink 5.5s infinite;
    }

    @keyframes sadBlink {
      0%, 94%, 100% { transform: scaleY(1); }
      96% { transform: scaleY(0.1); }
    }

    .stage-character.play-acting .stage-breathe {
      animation: gentleBreathe 4s ease-in-out infinite 11s;
    }

    @keyframes gentleBreathe {
      0%, 100% { transform: translateY(0); }
      50% { transform: translateY(-3px); }
    }

    @media (max-width: 600px) {
      .title { font-size: 1.8rem; }
      .quote-text { font-size: 1.45rem; }
      .stage-character { width: 200px; height: 230px; }
      #scene-story { padding-bottom: 60px; }
    }
  </style>
</head>
<body oncontextmenu="return false;">

  <!-- Bầu trời, trăng và đồi cỏ hoàng hôn -->
  <div class="moon"></div>
  <div class="stars-layer" id="stars-layer"></div>
  <div class="hill-far"></div>
  <div class="hill-near"></div>
  <div class="soft-glow"></div>

  <!-- Màn 1: Card mở đầu -->
  <main id="scene-landing">
    <div class="eyebrow" id="lbl-eyebrow"></div>
    <h1 class="title" id="lbl-title"></h1>
    <p class="description" id="lbl-desc"></p>
    <button class="btn-open" id="btn-start" aria-label="Mở">
      <span id="lbl-btn"></span>
      <span>→</span>
    </button>
  </main>

  <!-- Màn 2: Cảnh thỏ và câu chuyện -->
  <section id="scene-story" aria-live="polite">
    <div class="dialogue-box">
      <p class="quote-text" id="typewriter-text"></p>
      <p class="sub-narrative" id="sub-narrative"></p>
    </div>

    <div class="stage-character" id="character">
      <div class="stage-breathe" style="width:100%; height:100%;">
        <svg class="bunny-svg" viewBox="0 0 200 230" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%; height:100%; filter: drop-shadow(0 15px 25px rgba(0,0,0,0.5));">
          
          <!-- Bóng đổ mặt đất -->
          <ellipse cx="100" cy="210" rx="58" ry="9" fill="rgba(0,0,0,0.35)" />

          <!-- CỤM THÂN VÀ CHÂN -->
          <g class="bunny-rig-body">
            <!-- Đôi bàn chân ngồi e ấp -->
            <ellipse cx="68" cy="202" rx="16" ry="9" fill="#E8EEF5" />
            <ellipse cx="132" cy="202" rx="16" ry="9" fill="#E8EEF5" />

            <!-- Thân thỏ -->
            <ellipse cx="100" cy="155" rx="46" ry="48" fill="#F4F8FC" />
            <path d="M100 120 C76 120, 64 140, 64 168 C64 195, 80 202, 100 202 C120 202, 136 195, 136 168 C136 140, 124 120, 100 120 Z" fill="#FFFFFF" />
          </g>

          <!-- CỤM ĐẦU, TAI VÀ BIỂU CẢM ĐƯỢM BUỒN -->
          <g class="bunny-rig-head">
            <!-- Tai trái cụp buồn -->
            <g class="ear-left">
              <path d="M48 80 C26 25, 48 8, 58 14 C68 20, 60 60, 56 80 Z" fill="#F4F8FC" stroke="#D3E0EA" stroke-width="1.5" />
              <path d="M49 72 C35 30, 48 20, 54 22 C58 26, 54 55, 52 72 Z" fill="#FBCFE8" opacity="0.65" />
            </g>

            <!-- Tai phải cụp buồn -->
            <g class="ear-right">
              <path d="M74 80 C82 18, 105 10, 114 18 C122 26, 100 62, 86 80 Z" fill="#F4F8FC" stroke="#D3E0EA" stroke-width="1.5" />
              <path d="M80 72 C86 26, 102 22, 106 26 C108 32, 94 56, 88 72 Z" fill="#FBCFE8" opacity="0.65" />
            </g>

            <!-- Đầu tròn -->
            <circle cx="100" cy="95" r="34" fill="#FFFFFF" stroke="#E2ECF6" stroke-width="1.2" />

            <!-- Má hồng phớt nhẹ -->
            <ellipse cx="86" cy="104" rx="7" ry="4" fill="#FDA4AF" opacity="0.55" />
            <ellipse cx="114" cy="104" rx="7" ry="4" fill="#FDA4AF" opacity="0.55" />

            <!-- Đôi mắt đượm buồn có tuyến lệ long lanh -->
            <g>
              <ellipse class="eye" cx="87" cy="91" rx="3.6" ry="4.2" fill="#1E293B" />
              <circle cx="88.2" cy="89.5" r="1.4" fill="#FFFFFF" />
              <circle cx="86" cy="92.5" r="0.8" fill="#FFFFFF" opacity="0.8" />
              <!-- Tuyến lệ buồn -->
              <ellipse cx="87" cy="95.5" rx="1.8" ry="0.9" fill="#93C5FD" opacity="0.75" />

              <ellipse class="eye" cx="113" cy="91" rx="3.6" ry="4.2" fill="#1E293B" />
              <circle cx="114.2" cy="89.5" r="1.4" fill="#FFFFFF" />
              <circle cx="112" cy="92.5" r="0.8" fill="#FFFFFF" opacity="0.8" />
              <ellipse cx="113" cy="95.5" rx="1.8" ry="0.9" fill="#93C5FD" opacity="0.75" />
            </g>

            <!-- Mũi nhỏ và khóe miệng buồn -->
            <path d="M98 97 Q100 95 102 97 Q100 100 98 97 Z" fill="#F472B6" />
            <path d="M100 99 L100 102 M97 104 Q100 101.5 103 104" stroke="#64748B" stroke-width="1.2" stroke-linecap="round" fill="none" />
          </g>

          <!-- CỤM TAY & BÓ HOA CẨM TÚ CẦU NÂNG LÊN -->
          <g class="bunny-rig-arms">
            <!-- Cuống hoa & Nơ buộc -->
            <path d="M72 144 L60 174 M75 146 L68 176 M78 144 L76 174" stroke="#4B7A5D" stroke-width="2.2" stroke-linecap="round" />
            <path d="M63 164 Q72 168 80 164 Q72 160 63 164 Z" fill="#F1F5F9" />
            <path d="M68 165 L58 178 M75 165 L81 179" stroke="#CBD5E1" stroke-width="1.6" stroke-linecap="round" />

            <!-- Cụm hoa cẩm tú cầu xanh pastel cánh tầng -->
            <circle cx="58" cy="130" r="9.5" fill="#6BA3D6" />
            <circle cx="76" cy="122" r="11" fill="#88BCED" />
            <circle cx="90" cy="132" r="9" fill="#5F97CA" />
            <circle cx="74" cy="140" r="10.5" fill="#A2CCF4" />
            <circle cx="60" cy="142" r="8.5" fill="#5285B4" />
            <circle cx="76" cy="131" r="8.5" fill="#C2E0FB" />

            <circle cx="58" cy="130" r="1.8" fill="#FFFFFF" />
            <circle cx="76" cy="122" r="2" fill="#FFFFFF" />
            <circle cx="90" cy="132" r="1.8" fill="#FFFFFF" />
            <circle cx="74" cy="140" r="2" fill="#FFFFFF" />
            <circle cx="60" cy="142" r="1.6" fill="#FFFFFF" />

            <!-- Đôi tay ôm dâng bó hoa -->
            <ellipse cx="58" cy="144" rx="7.5" ry="12" transform="rotate(28 58 144)" fill="#FFFFFF" stroke="#DCE8F3" stroke-width="1.2" />
            <ellipse cx="95" cy="147" rx="7.5" ry="12" transform="rotate(-38 95 147)" fill="#FFFFFF" stroke="#DCE8F3" stroke-width="1.2" />
          </g>

        </svg>
      </div>
    </div>
  </section>

  <script>
    // Chặn F12 & phím tắt DevTools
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

    // Giải mã Base64 Unicode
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

      // Tạo sao đêm lấp lánh trên nền trời
      const starsLayer = document.getElementById("stars-layer");
      for (let i = 0; i < 25; i++) {
        const star = document.createElement("div");
        star.className = "star";
        star.style.width = `${Math.random() * 2.5 + 1.2}px`;
        star.style.height = star.style.width;
        star.style.top = `${Math.random() * 55}%`;
        star.style.left = `${Math.random() * 100}%`;
        star.style.animationDelay = `${Math.random() * 4}s`;
        star.style.animationDuration = `${Math.random() * 3 + 3}s`;
        starsLayer.appendChild(star);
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

          // Bắt đầu chuỗi diễn hoạt rụt rè bước vào -> cúi đầu -> nâng hoa
          character.classList.add("play-acting");

          // Gõ chữ đúng thời điểm thỏ ngước mắt nhìn lên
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
                }, 800);
              }
            }, 85);
          }, 6500);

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

@app.route("/", methods=["GET"])
def home():
    resp = make_response(HTML_CONTENT)
    resp.headers["Content-Type"] = "text/html; charset=utf-8"
    return resp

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
