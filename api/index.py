from flask import Flask, request, jsonify, make_response
from datetime import datetime, timezone
import os, smtplib, threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)

# Cấu hình SMTP
SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 465))
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "")
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD", "")
RECEIVER_EMAIL = os.environ.get("RECEIVER_EMAIL", "")

EVENT_TITLES = {
    "page_loaded": "🔔 Người ấy vừa bấm mở link!",
    "story_opened": "📖 Người ấy đã bấm 'Mở câu chuyện' và xem hoạt ảnh thỏ bước ra",
    "story_text_finished": "✨ Người ấy đã đọc xong toàn bộ câu thoại!",
    "page_exit": "🚪 Người ấy đã thoát trang web",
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

# FRONTEND SỬ DỤNG CANVAS SKELETAL RENDERING THEO PHONG CÁCH UNITY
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

    body, html {
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: #0d1117;
      font-family: var(--font-sans);
      color: var(--text-main);
    }

    #unity-canvas {
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      z-index: 1;
    }

    /* MÀN 1: CARD LANDING */
    #scene-landing {
      position: absolute;
      z-index: 20;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      width: 90%;
      max-width: 480px;
      background: rgba(22, 27, 46, 0.65);
      backdrop-filter: blur(24px);
      -webkit-backdrop-filter: blur(24px);
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-radius: 24px;
      padding: 44px 34px;
      text-align: center;
      box-shadow: 0 25px 50px -10px rgba(0, 0, 0, 0.75);
      transition: opacity 1.2s cubic-bezier(0.4, 0, 0.2, 1), transform 1.2s cubic-bezier(0.4, 0, 0.2, 1);
    }

    #scene-landing.hide {
      opacity: 0;
      transform: translate(-50%, -55%) scale(0.96);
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

    /* VÙNG DIALOGUE */
    .dialogue-box {
      position: absolute;
      top: 15%;
      left: 50%;
      transform: translateX(-50%);
      max-width: 600px;
      width: 90%;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      z-index: 10;
      pointer-events: none;
    }

    .quote-text {
      font-family: var(--font-serif);
      font-size: 2.1rem;
      font-style: italic;
      color: #ffffff;
      line-height: 1.5;
      text-shadow: 0 4px 20px rgba(0,0,0,0.8);
      min-height: 2.2em;
    }

    .sub-narrative {
      font-size: 0.95rem;
      color: #cbd5e1;
      margin-top: 14px;
      opacity: 0;
      transform: translateY(10px);
      transition: opacity 1.5s ease, transform 1.5s ease;
      font-style: italic;
      text-shadow: 0 2px 10px rgba(0,0,0,0.6);
    }

    .sub-narrative.show {
      opacity: 0.95;
      transform: translateY(0);
    }

    @media (max-width: 600px) {
      .title { font-size: 1.8rem; }
      .quote-text { font-size: 1.45rem; }
      .dialogue-box { top: 12%; }
    }
  </style>
</head>
<body oncontextmenu="return false;">

  <canvas id="unity-canvas"></canvas>

  <main id="scene-landing">
    <div class="eyebrow" id="lbl-eyebrow"></div>
    <h1 class="title" id="lbl-title"></h1>
    <p class="description" id="lbl-desc"></p>
    <button class="btn-open" id="btn-start" aria-label="Mở">
      <span id="lbl-btn"></span>
      <span>→</span>
    </button>
  </main>

  <div class="dialogue-box">
    <p class="quote-text" id="typewriter-text"></p>
    <p class="sub-narrative" id="sub-narrative"></p>
  </div>

  <script>
    // CHỐNG F12 / INSPECT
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

    // ==========================================================
    // PROCEDURAL SKELETAL ANIMATION ENGINE (UNITY STYLE)
    // ==========================================================
    const canvas = document.getElementById("unity-canvas");
    const ctx = canvas.getContext("2d");

    let width, height, groundY;
    function resize() {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
      groundY = height * 0.82;
    }
    window.addEventListener("resize", resize);
    resize();

    // Hạt đom đóm & Sao nền
    const fireflies = [];
    for(let i=0; i<25; i++) {
      fireflies.push({
        x: Math.random() * width,
        y: Math.random() * height * 0.8,
        r: Math.random() * 2 + 1.2,
        vx: (Math.random() - 0.5) * 0.4,
        vy: (Math.random() - 0.5) * 0.3,
        a: Math.random() * Math.PI * 2
      });
    }

    // Trạng thái diễn hoạt (State Machine)
    let isStoryStarted = false;
    let animTime = 0;
    let rabbit = {
      x: -150,
      targetX: 0,
      bodyY: 0,
      spineAngle: 0,
      headAngle: 0,
      earLeftAngle: -0.1,
      earRightAngle: 0.1,
      handsY: 0,
      handsAngle: 0,
      leftFootY: 0,
      rightFootY: 0,
      eyeSadScale: 1,
      eyeBlink: 1,
      tearsOpacity: 0,
      breath: 0
    };

    function startRabbitSequence() {
      isStoryStarted = true;
      rabbit.targetX = width * 0.5;
    }

    // Easing hàm toán học (Unity Mathf.SmoothStep)
    function lerp(a, b, t) { return a + (b - a) * t; }
    function clamp(val, min, max) { return Math.max(min, Math.min(max, val)); }

    // RENDER VÒNG LẶP CHÍNH (60 FPS)
    function render() {
      ctx.clearRect(0, 0, width, height);

      // 1. Vẽ Bầu trời Hoàng hôn (Twilight Sky Gradient)
      let skyGrad = ctx.createLinearGradient(0, 0, 0, height);
      skyGrad.addColorStop(0, "#120e24");
      skyGrad.addColorStop(0.45, "#2a1e3b");
      skyGrad.addColorStop(0.72, "#583852");
      skyGrad.addColorStop(0.85, "#1b333a");
      skyGrad.addColorStop(1, "#0d1f24");
      ctx.fillStyle = skyGrad;
      ctx.fillRect(0, 0, width, height);

      // Trăng khuyết mờ ảo
      ctx.save();
      ctx.fillStyle = "rgba(255, 245, 215, 0.85)";
      ctx.shadowColor = "rgba(255, 245, 215, 0.4)";
      ctx.shadowBlur = 25;
      ctx.beginPath();
      ctx.arc(width * 0.82, height * 0.18, 30, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalCompositeOperation = 'destination-out';
      ctx.beginPath();
      ctx.arc(width * 0.82 - 10, height * 0.18 - 4, 26, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      // Đom đóm bay lượn
      fireflies.forEach(f => {
        f.x += f.vx;
        f.y += f.vy;
        f.a += 0.03;
        if(f.x < 0) f.x = width;
        if(f.x > width) f.x = 0;
        if(f.y < 0) f.y = height * 0.8;
        if(f.y > height * 0.8) f.y = 0;
        let alpha = (Math.sin(f.a) + 1) * 0.4 + 0.2;
        ctx.fillStyle = `rgba(254, 240, 138, ${alpha})`;
        ctx.shadowColor = "rgba(254, 240, 138, 0.8)";
        ctx.shadowBlur = 10;
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.shadowBlur = 0;
      });

      // 2. Vẽ Đồi cỏ xa và gần
      ctx.fillStyle = "#16282e";
      ctx.beginPath();
      ctx.ellipse(width * 0.3, groundY + 40, width * 0.7, 90, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#0e1d22";
      ctx.beginPath();
      ctx.ellipse(width * 0.65, groundY + 60, width * 0.8, 100, 0, 0, Math.PI * 2);
      ctx.fill();

      // 3. DIỄN HOẠT LOGIC NHÂN VẬT THỎ (SKELETAL ACTING)
      if (isStoryStarted) {
        animTime += 0.016; // 60fps delta

        // --- GIAI ĐOẠN 1: BƯỚC VÀO RỤT RÈ (0s -> 6s) ---
        if (animTime < 6.0) {
          let progress = animTime / 6.0;
          let easeWalk = Math.pow(progress, 0.8);
          rabbit.x = lerp(-150, rabbit.targetX, easeWalk);

          // Nhấc chân IK và nhấp nhô trọng tâm
          let walkCycle = animTime * 6;
          rabbit.bodyY = Math.abs(Math.sin(walkCycle)) * -6;
          rabbit.leftFootY = Math.sin(walkCycle) * 7;
          rabbit.rightFootY = -Math.sin(walkCycle) * 7;
          rabbit.spineAngle = Math.sin(walkCycle * 0.5) * 0.05 + 0.05;
          rabbit.earLeftAngle = -0.15 + Math.sin(walkCycle) * 0.08;
          rabbit.earRightAngle = 0.15 - Math.sin(walkCycle) * 0.08;
        } 
        // --- GIAI ĐOẠN 2: DỪNG LẠI & CÚI ĐẦU SÂU TẠ LỖI (6s -> 9s) ---
        else if (animTime < 9.0) {
          let bowT = (animTime - 6.0) / 3.0;
          rabbit.leftFootY = lerp(rabbit.leftFootY, 0, 0.1);
          rabbit.rightFootY = lerp(rabbit.rightFootY, 0, 0.1);
          rabbit.bodyY = lerp(rabbit.bodyY, 8, 0.06);

          // Xương lưng và đầu cúi gập sâu
          rabbit.spineAngle = lerp(rabbit.spineAngle, 0.28, 0.06);
          rabbit.headAngle = lerp(rabbit.headAngle, 0.38, 0.06);
          rabbit.earLeftAngle = lerp(rabbit.earLeftAngle, -0.32, 0.06);
          rabbit.earRightAngle = lerp(rabbit.earRightAngle, 0.32, 0.06);
          rabbit.handsY = lerp(rabbit.handsY, 6, 0.06);
        } 
        // --- GIAI ĐOẠN 3: HAI TAY RUN RUN NÂNG HOA LÊN (9s -> 11.5s) ---
        else if (animTime < 11.5) {
          let raiseT = (animTime - 9.0) / 2.5;
          rabbit.bodyY = lerp(rabbit.bodyY, 2, 0.05);
          rabbit.spineAngle = lerp(rabbit.spineAngle, 0.08, 0.05);
          rabbit.headAngle = lerp(rabbit.headAngle, 0.12, 0.05);

          // Dâng bó cẩm tú cầu lên cao & run nhẹ
          let jitter = Math.sin(animTime * 30) * 0.8;
          rabbit.handsY = lerp(rabbit.handsY, -18 + jitter, 0.06);
          rabbit.handsAngle = lerp(rabbit.handsAngle, -0.15, 0.06);
          rabbit.tearsOpacity = lerp(rabbit.tearsOpacity, 0.8, 0.05);
        } 
        // --- GIAI ĐOẠN 4: NGƯỚC MẮT NHÌN LÊN & THỞ NHẸ (11.5s+) ---
        else {
          rabbit.breath = Math.sin(animTime * 2) * 2;
          rabbit.bodyY = rabbit.breath;
          rabbit.spineAngle = lerp(rabbit.spineAngle, 0, 0.05);
          rabbit.headAngle = lerp(rabbit.headAngle, -0.08, 0.05); // Ngước lên
          rabbit.earLeftAngle = lerp(rabbit.earLeftAngle, -0.18 + Math.sin(animTime * 1.5) * 0.03, 0.05);
          rabbit.earRightAngle = lerp(rabbit.earRightAngle, 0.18 - Math.sin(animTime * 1.5) * 0.03, 0.05);
          rabbit.handsY = -15 + rabbit.breath * 0.5;
        }

        // Chớp mắt ngẫu nhiên
        if (Math.sin(animTime * 2.5) > 0.96) {
          rabbit.eyeBlink = 0.1;
        } else {
          rabbit.eyeBlink = lerp(rabbit.eyeBlink, 1, 0.25);
        }
      }

      // 4. RENDER KHUNG XƯƠNG CHÚ THỎ (SKELETAL CANVAS DRAW)
      if (rabbit.x > -120) {
        ctx.save();
        ctx.translate(rabbit.x, groundY + rabbit.bodyY);

        // Bóng đổ theo nhịp thở & di chuyển
        ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
        ctx.beginPath();
        ctx.ellipse(0, 0, 52 + rabbit.bodyY * 0.5, 9, 0, 0, Math.PI * 2);
        ctx.fill();

        // Bàn chân sau/ngồi
        ctx.fillStyle = "#E4ECF4";
        ctx.beginPath();
        ctx.ellipse(-26, -4 + rabbit.leftFootY, 14, 8, -0.1, 0, Math.PI * 2);
        ctx.ellipse(26, -4 + rabbit.rightFootY, 14, 8, 0.1, 0, Math.PI * 2);
        ctx.fill();

        // Xương Cột Sống (Spine & Thân)
        ctx.save();
        ctx.rotate(rabbit.spineAngle);

        ctx.fillStyle = "#F8FAFD";
        ctx.beginPath();
        ctx.ellipse(0, -42, 38, 42, 0, 0, Math.PI * 2);
        ctx.fill();

        // Bụng trắng mềm
        ctx.fillStyle = "#FFFFFF";
        ctx.beginPath();
        ctx.ellipse(0, -38, 30, 34, 0, 0, Math.PI * 2);
        ctx.fill();

        // Xương Cổ & Đầu
        ctx.save();
        ctx.translate(0, -78);
        ctx.rotate(rabbit.headAngle);

        // Tai trái cụp buồn
        ctx.save();
        ctx.translate(-16, -18);
        ctx.rotate(rabbit.earLeftAngle);
        ctx.fillStyle = "#F2F6FA";
        ctx.strokeStyle = "#D1DEEB";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.ellipse(0, -34, 11, 38, -0.08, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = "#FBCFE8";
        ctx.beginPath();
        ctx.ellipse(0, -32, 6, 26, -0.08, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Tai phải cụp buồn
        ctx.save();
        ctx.translate(16, -18);
        ctx.rotate(rabbit.earRightAngle);
        ctx.fillStyle = "#F2F6FA";
        ctx.strokeStyle = "#D1DEEB";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.ellipse(0, -34, 11, 38, 0.08, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = "#FBCFE8";
        ctx.beginPath();
        ctx.ellipse(0, -32, 6, 26, 0.08, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Đầu thỏ
        ctx.fillStyle = "#FFFFFF";
        ctx.strokeStyle = "#E2ECF6";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.arc(0, 0, 32, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // Má hồng
        ctx.fillStyle = "rgba(253, 164, 175, 0.55)";
        ctx.beginPath();
        ctx.ellipse(-14, 8, 6, 3.5, 0, 0, Math.PI * 2);
        ctx.ellipse(14, 8, 6, 3.5, 0, 0, Math.PI * 2);
        ctx.fill();

        // Mắt đượm buồn có chớp mắt (Skeletal Eye)
        ctx.save();
        ctx.scale(1, rabbit.eyeBlink);

        // Mắt trái
        ctx.fillStyle = "#1E293B";
        ctx.beginPath();
        ctx.ellipse(-12, -2, 3.5, 4.5, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#FFFFFF";
        ctx.beginPath();
        ctx.arc(-10.5, -4, 1.4, 0, Math.PI * 2);
        ctx.arc(-13, 0, 0.8, 0, Math.PI * 2);
        ctx.fill();

        // Mắt phải
        ctx.fillStyle = "#1E293B";
        ctx.beginPath();
        ctx.ellipse(12, -2, 3.5, 4.5, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#FFFFFF";
        ctx.beginPath();
        ctx.arc(13.5, -4, 1.4, 0, Math.PI * 2);
        ctx.arc(11, 0, 0.8, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Giọt lệ long lanh
        if (rabbit.tearsOpacity > 0) {
          ctx.fillStyle = `rgba(147, 197, 253, ${rabbit.tearsOpacity})`;
          ctx.beginPath();
          ctx.ellipse(-12, 4, 1.8, 1, 0, 0, Math.PI * 2);
          ctx.ellipse(12, 4, 1.8, 1, 0, 0, Math.PI * 2);
          ctx.fill();
        }

        // Mũi & Miệng buồn
        ctx.fillStyle = "#F472B6";
        ctx.beginPath();
        ctx.ellipse(0, 3, 2.5, 1.6, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "#64748B";
        ctx.lineWidth = 1.2;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(-3, 8);
        ctx.quadraticCurveTo(0, 5.5, 3, 8);
        ctx.stroke();

        ctx.restore(); // Hết Đầu

        // CÁNH TAY & BÓ HOA CẨM TÚ CẦU (NÂNG LÊN THEO XƯƠNG TAY)
        ctx.save();
        ctx.translate(0, -32 + rabbit.handsY);
        ctx.rotate(rabbit.handsAngle);

        // Bó hoa cẩm tú cầu xanh
        ctx.save();
        ctx.translate(-2, -18);

        // Cuống & Nơ
        ctx.strokeStyle = "#4B7A5D";
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(0, 10); ctx.lineTo(-6, 32);
        ctx.moveTo(2, 12); ctx.lineTo(2, 34);
        ctx.moveTo(4, 10); ctx.lineTo(8, 32);
        ctx.stroke();

        ctx.fillStyle = "#F1F5F9";
        ctx.beginPath();
        ctx.ellipse(0, 24, 8, 4, 0, 0, Math.PI * 2);
        ctx.fill();

        // Cụm hoa tú cầu xanh pastel xếp lớp
        const flowerBlobs = [
          {x: -12, y: -8, r: 10, c: "#6BA3D6"},
          {x: 6, y: -16, r: 11.5, c: "#88BCED"},
          {x: 18, y: -6, r: 9.5, c: "#5F97CA"},
          {x: 3, y: 3, r: 11, c: "#A2CCF4"},
          {x: -10, y: 6, r: 9, c: "#5285B4"},
          {x: 4, y: -7, r: 9, c: "#C2E0FB"}
        ];
        flowerBlobs.forEach(b => {
          ctx.fillStyle = b.c;
          ctx.beginPath();
          ctx.arc(b.x, b.y, b.r, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = "#FFFFFF";
          ctx.beginPath();
          ctx.arc(b.x, b.y, 1.6, 0, Math.PI * 2);
          ctx.fill();
        });
        ctx.restore();

        // Đôi tay ôm dâng
        ctx.fillStyle = "#FFFFFF";
        ctx.strokeStyle = "#DCE8F3";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.ellipse(-18, -4, 7, 11, 0.5, 0, Math.PI * 2);
        ctx.ellipse(18, -4, 7, 11, -0.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        ctx.restore(); // Hết Tay & Hoa

        ctx.restore(); // Hết Thân
        ctx.restore(); // Hết Toàn Bộ Thỏ
      }

      requestAnimationFrame(render);
    }
    requestAnimationFrame(render);

    // ==========================================================
    // KHỞI ĐỘNG CÂU CHUYỆN & TYPING DIALOGUE
    // ==========================================================
    document.addEventListener("DOMContentLoaded", () => {
      sendTracking("page_loaded");

      document.getElementById("lbl-eyebrow").textContent = _d(_c.e);
      document.getElementById("lbl-title").textContent = _d(_c.t);
      document.getElementById("lbl-desc").textContent = _d(_c.d);
      document.getElementById("lbl-btn").textContent = _d(_c.b);

      const btnStart = document.getElementById("btn-start");
      const landing = document.getElementById("scene-landing");
      const textEl = document.getElementById("typewriter-text");
      const subNarrative = document.getElementById("sub-narrative");
      const fullText = _d(_c.q);
      subNarrative.textContent = _d(_c.s);

      btnStart.addEventListener("click", () => {
        sendTracking("story_opened");
        landing.classList.add("hide");

        // Bắt đầu chuỗi diễn hoạt xương của thỏ
        setTimeout(() => {
          landing.style.display = "none";
          startRabbitSequence();

          // Khi thỏ hoàn thành pha cúi đầu và dâng hoa (sau ~10s), bắt đầu gõ lời thoại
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
          }, 9500);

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
