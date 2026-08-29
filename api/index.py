from flask import Flask, request, jsonify, make_response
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
    "story_opened": "📖 Người ấy đã bấm 'Mở câu chuyện' và xem thỏ ló đầu bước ra",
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

    /* MÀN 1: LANDING */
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
      top: 14%;
      left: 50%;
      transform: translateX(-50%);
      max-width: 620px;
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
      .dialogue-box { top: 10%; }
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
    // PROCEDURAL ACTING ENGINE (LÓ ĐẦU -> BƯỚC NGHIÊNG -> CÚI ĐẦU -> NÂNG HOA)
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

    let isStoryStarted = false;
    let animTime = 0;

    let rabbit = {
      x: -60,
      bodyY: 0,
      viewAngle: 0, // 0: nhìn nghiêng theo chiều đi, 1: nhìn thẳng người xem
      bodyScaleX: 0.65, // góc nhìn nghiêng ban đầu
      headTilt: 0, // nghiêng đầu tò mò / e sợ
      spinePitch: 0, // gập người cúi đầu
      headPitch: 0,
      ear1Angle: 0,
      ear2Angle: 0,
      foot1: 0,
      foot2: 0,
      handsForward: 0, // dâng hoa ra phía trước
      handsY: 0,
      eyeBlink: 1,
      breath: 0
    };

    function lerp(a, b, t) { return a + (b - a) * t; }

    function render() {
      ctx.clearRect(0, 0, width, height);

      // Bầu trời & Trăng
      let skyGrad = ctx.createLinearGradient(0, 0, 0, height);
      skyGrad.addColorStop(0, "#120e24");
      skyGrad.addColorStop(0.45, "#2a1e3b");
      skyGrad.addColorStop(0.72, "#583852");
      skyGrad.addColorStop(0.85, "#1b333a");
      skyGrad.addColorStop(1, "#0d1f24");
      ctx.fillStyle = skyGrad;
      ctx.fillRect(0, 0, width, height);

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

      // Đom đóm
      fireflies.forEach(f => {
        f.x += f.vx; f.y += f.vy; f.a += 0.03;
        if(f.x < 0) f.x = width; if(f.x > width) f.x = 0;
        if(f.y < 0) f.y = height * 0.8; if(f.y > height * 0.8) f.y = 0;
        let alpha = (Math.sin(f.a) + 1) * 0.4 + 0.2;
        ctx.fillStyle = `rgba(254, 240, 138, ${alpha})`;
        ctx.shadowColor = "rgba(254, 240, 138, 0.8)";
        ctx.shadowBlur = 10;
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.shadowBlur = 0;
      });

      // Đồi cỏ
      ctx.fillStyle = "#16282e";
      ctx.beginPath();
      ctx.ellipse(width * 0.3, groundY + 40, width * 0.7, 90, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#0e1d22";
      ctx.beginPath();
      ctx.ellipse(width * 0.65, groundY + 60, width * 0.8, 100, 0, 0, Math.PI * 2);
      ctx.fill();

      // ==========================================
      // KỊCH BẢN DIỄN XUẤT CHI TIẾT (TIMELINE)
      // ==========================================
      if (isStoryStarted) {
        animTime += 0.016;

        // 1. PHA LÓ ĐẦU & NGHIÊNG ĐẦU NGÓ (0s - 3.5s)
        if (animTime < 3.5) {
          if (animTime < 1.5) {
            // Ló nhẹ nửa đầu ra rìa
            rabbit.x = lerp(-60, 45, (animTime / 1.5));
            rabbit.headTilt = 0.05;
            rabbit.viewAngle = 1; // ngó xem
          } else if (animTime < 2.5) {
            // Nghiêng hẳn đầu sang một bên tò mò/e sợ
            rabbit.x = 45;
            rabbit.headTilt = lerp(rabbit.headTilt, 0.35, 0.08);
            rabbit.ear1Angle = 0.2;
            rabbit.ear2Angle = 0.4;
          } else {
            // Quay đầu thẳng lại chuẩn bị bước
            rabbit.headTilt = lerp(rabbit.headTilt, 0, 0.1);
            rabbit.viewAngle = lerp(rabbit.viewAngle, 0, 0.1);
          }
        }
        // 2. PHA BƯỚC ĐI THẬT CHẬM NHÌN THEO HƯỚNG ĐI (3.5s - 10.0s)
        else if (animTime < 10.0) {
          let walkT = (animTime - 3.5) / 6.5;
          rabbit.x = lerp(45, width * 0.5, walkT);
          rabbit.bodyScaleX = 0.68; // góc nghiêng bước đi

          let walkCycle = animTime * 4.5;
          rabbit.bodyY = Math.abs(Math.sin(walkCycle)) * -4;
          rabbit.foot1 = Math.sin(walkCycle) * 9;
          rabbit.foot2 = -Math.sin(walkCycle) * 9;
          rabbit.ear1Angle = -0.15 + Math.sin(walkCycle) * 0.05;
          rabbit.ear2Angle = -0.05 + Math.sin(walkCycle) * 0.05;

          // NGOẢNH MẶT NHÌN NGƯỜI XEM ĐÚNG 2 LẦN
          if ((animTime > 5.0 && animTime < 6.2) || (animTime > 7.8 && animTime < 9.0)) {
            rabbit.viewAngle = lerp(rabbit.viewAngle, 1, 0.1); // ngoảnh sang
            rabbit.headTilt = -0.12;
          } else {
            rabbit.viewAngle = lerp(rabbit.viewAngle, 0, 0.08); // nhìn về phía trước
            rabbit.headTilt = 0.08;
          }
        }
        // 3. ĐẾN GIỮA & XOAY MẶT ĐỐI DIỆN NGƯỜI XEM (10.0s - 12.0s)
        else if (animTime < 12.0) {
          rabbit.x = lerp(rabbit.x, width * 0.5, 0.1);
          rabbit.foot1 = lerp(rabbit.foot1, 0, 0.1);
          rabbit.foot2 = lerp(rabbit.foot2, 0, 0.1);
          rabbit.bodyScaleX = lerp(rabbit.bodyScaleX, 1.0, 0.08); // Xoay cả người ra chính diện
          rabbit.viewAngle = lerp(rabbit.viewAngle, 1.0, 0.1);
          rabbit.headTilt = lerp(rabbit.headTilt, 0, 0.1);
          rabbit.bodyY = lerp(rabbit.bodyY, 0, 0.1);
        }
        // 4. CÚI ĐẦU THẬT SÂU & TAY ĐƯA HOA VỀ PHÍA TRƯỚC (12.0s - 15.0s)
        else if (animTime < 15.0) {
          // Thỏ gập người cúi sâu
          rabbit.spinePitch = lerp(rabbit.spinePitch, 0.38, 0.05);
          rabbit.headPitch = lerp(rabbit.headPitch, 0.55, 0.05); // mặt cúi gập hẳn xuống
          rabbit.ear1Angle = lerp(rabbit.ear1Angle, -0.4, 0.05);
          rabbit.ear2Angle = lerp(rabbit.ear2Angle, 0.4, 0.05);

          // Hai tay từ từ đưa bó hoa về phía trước, ở vị trí thấp không che mặt
          rabbit.handsForward = lerp(rabbit.handsForward, 1.0, 0.04);
          rabbit.handsY = lerp(rabbit.handsY, 14, 0.04); // hạ thấp hoa
        }
        // 5. GIỮ NGUYÊN TƯ THẾ CÚI ĐẦU & THỞ RUN NHẸ (15.0s+)
        else {
          rabbit.breath = Math.sin(animTime * 2.2) * 1.8;
          rabbit.bodyY = rabbit.breath;
        }

        // Chớp mắt
        if (Math.sin(animTime * 2) > 0.96) {
          rabbit.eyeBlink = 0.1;
        } else {
          rabbit.eyeBlink = lerp(rabbit.eyeBlink, 1, 0.25);
        }
      }

      // ==========================================
      // RENDER XƯƠNG THỎ THEO GÓC NHÌN BIẾN THIÊN
      // ==========================================
      if (rabbit.x > -80) {
        ctx.save();
        ctx.translate(rabbit.x, groundY + rabbit.bodyY);

        // Bóng đổ
        ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
        ctx.beginPath();
        ctx.ellipse(0, 0, 48 * rabbit.bodyScaleX + 8, 9, 0, 0, Math.PI * 2);
        ctx.fill();

        // 2 Bàn Chân
        ctx.fillStyle = "#E4ECF4";
        ctx.beginPath();
        if (rabbit.viewAngle < 0.5) {
          // Chân bước nghiêng
          ctx.ellipse(-14 + rabbit.foot1, -4, 12, 7, -0.1, 0, Math.PI * 2);
          ctx.ellipse(14 + rabbit.foot2, -4, 12, 7, 0.1, 0, Math.PI * 2);
        } else {
          // Chân chính diện
          ctx.ellipse(-24 * rabbit.bodyScaleX, -4, 13, 8, -0.1, 0, Math.PI * 2);
          ctx.ellipse(24 * rabbit.bodyScaleX, -4, 13, 8, 0.1, 0, Math.PI * 2);
        }
        ctx.fill();

        // THÂN & CỘT SỐNG
        ctx.save();
        ctx.rotate(rabbit.spinePitch);

        ctx.fillStyle = "#F8FAFD";
        ctx.beginPath();
        ctx.ellipse(0, -42, 36 * rabbit.bodyScaleX, 42, 0, 0, Math.PI * 2);
        ctx.fill();

        // Bụng
        ctx.fillStyle = "#FFFFFF";
        ctx.beginPath();
        let bellyOffX = (1 - rabbit.viewAngle) * 12; // dời bụng khi nhìn nghiêng
        ctx.ellipse(bellyOffX, -38, 28 * rabbit.bodyScaleX, 34, 0, 0, Math.PI * 2);
        ctx.fill();

        // ĐẦU & TAI
        ctx.save();
        ctx.translate(0, -78);
        ctx.rotate(rabbit.headTilt + rabbit.headPitch);

        // Tai Trái
        ctx.save();
        ctx.translate(-14 * rabbit.bodyScaleX, -16);
        ctx.rotate(rabbit.ear1Angle);
        ctx.fillStyle = "#F2F6FA";
        ctx.strokeStyle = "#D1DEEB";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.ellipse(0, -32, 10, 36, -0.06, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#FBCFE8";
        ctx.beginPath();
        ctx.ellipse(0, -30, 5.5, 24, -0.06, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Tai Phải
        ctx.save();
        ctx.translate(14 * rabbit.bodyScaleX, -16);
        ctx.rotate(rabbit.ear2Angle);
        ctx.fillStyle = "#F2F6FA";
        ctx.strokeStyle = "#D1DEEB";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.ellipse(0, -32, 10, 36, 0.06, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#FBCFE8";
        ctx.beginPath();
        ctx.ellipse(0, -30, 5.5, 24, 0.06, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Mặt thỏ
        ctx.fillStyle = "#FFFFFF";
        ctx.strokeStyle = "#E2ECF6";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.ellipse(0, 0, 30 * rabbit.bodyScaleX + 4, 30, 0, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();

        // MẮT & MẶT THEO GÓC NHÌN
        ctx.save();
        ctx.scale(1, rabbit.eyeBlink);

        if (rabbit.viewAngle < 0.5) {
          // Nhìn nghiêng theo hướng đi
          ctx.fillStyle = "#1E293B";
          ctx.beginPath();
          ctx.ellipse(14, -2, 3.5, 4.2, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = "#FFFFFF";
          ctx.beginPath();
          ctx.arc(15.2, -3.8, 1.3, 0, Math.PI * 2);
          ctx.fill();

          // Mũi nghiêng
          ctx.fillStyle = "#F472B6";
          ctx.beginPath();
          ctx.arc(26 * rabbit.bodyScaleX, 2, 2.5, 0, Math.PI * 2);
          ctx.fill();
        } else {
          // Nhìn chính diện (hoặc khi cúi đầu nhìn xuống)
          let eyeOffY = rabbit.headPitch * 8; // mắt cụp theo hướng cúi
          ctx.fillStyle = "#1E293B";
          ctx.beginPath();
          ctx.ellipse(-11 * rabbit.bodyScaleX, -2 + eyeOffY, 3.5, 4.5, 0, 0, Math.PI * 2);
          ctx.ellipse(11 * rabbit.bodyScaleX, -2 + eyeOffY, 3.5, 4.5, 0, 0, Math.PI * 2);
          ctx.fill();

          ctx.fillStyle = "#FFFFFF";
          ctx.beginPath();
          ctx.arc(-9.5 * rabbit.bodyScaleX, -4 + eyeOffY, 1.4, 0, Math.PI * 2);
          ctx.arc(12.5 * rabbit.bodyScaleX, -4 + eyeOffY, 1.4, 0, Math.PI * 2);
          ctx.fill();

          // Má hồng
          ctx.fillStyle = "rgba(253, 164, 175, 0.55)";
          ctx.beginPath();
          ctx.ellipse(-14 * rabbit.bodyScaleX, 8, 5.5, 3, 0, 0, Math.PI * 2);
          ctx.ellipse(14 * rabbit.bodyScaleX, 8, 5.5, 3, 0, 0, Math.PI * 2);
          ctx.fill();

          // Mũi & Miệng
          ctx.fillStyle = "#F472B6";
          ctx.beginPath();
          ctx.ellipse(0, 3 + eyeOffY, 2.4, 1.6, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "#64748B";
          ctx.lineWidth = 1.1;
          ctx.beginPath();
          ctx.moveTo(-2.5, 7 + eyeOffY);
          ctx.quadraticCurveTo(0, 5 + eyeOffY, 2.5, 7 + eyeOffY);
          ctx.stroke();
        }
        ctx.restore();

        ctx.restore(); // Hết Đầu

        // TAY VÀ BÓ HOA (DÂNG RA PHÍA TRƯỚC THẤP HƠN ĐẦU, KHÔNG CHE MẶT)
        ctx.save();
        let handExtendX = rabbit.handsForward * 32; // vươn dài ra phía trước
        ctx.translate(handExtendX, -28 + rabbit.handsY);

        // Bó hoa cẩm tú cầu
        ctx.save();
        ctx.translate(0, -6);

        // Cuống hoa chĩa về phía trước
        ctx.strokeStyle = "#4B7A5D";
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(0, 6); ctx.lineTo(-12, 28);
        ctx.moveTo(3, 8); ctx.lineTo(-4, 30);
        ctx.moveTo(6, 6); ctx.lineTo(4, 28);
        ctx.stroke();

        ctx.fillStyle = "#F1F5F9";
        ctx.beginPath();
        ctx.ellipse(-4, 20, 7, 3.5, -0.2, 0, Math.PI * 2);
        ctx.fill();

        // Cụm hoa tú cầu
        const blooms = [
          {x: -12, y: -6, r: 9.5, c: "#6BA3D6"},
          {x: 4, y: -14, r: 11, c: "#88BCED"},
          {x: 16, y: -4, r: 9, c: "#5F97CA"},
          {x: 2, y: 4, r: 10.5, c: "#A2CCF4"},
          {x: -10, y: 6, r: 8.5, c: "#5285B4"},
          {x: 2, y: -5, r: 8.5, c: "#C2E0FB"}
        ];
        blooms.forEach(b => {
          ctx.fillStyle = b.c;
          ctx.beginPath();
          ctx.arc(b.x, b.y, b.r, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = "#FFFFFF";
          ctx.beginPath();
          ctx.arc(b.x, b.y, 1.5, 0, Math.PI * 2);
          ctx.fill();
        });
        ctx.restore();

        // 2 Cánh tay vươn ra nâng hoa
        ctx.fillStyle = "#FFFFFF";
        ctx.strokeStyle = "#DCE8F3";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.ellipse(-16, 2, 6.5, 12, 0.4 + rabbit.handsForward * 0.3, 0, Math.PI * 2);
        ctx.ellipse(12, 2, 6.5, 12, -0.4 - rabbit.handsForward * 0.3, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();

        ctx.restore(); // Hết Tay & Hoa

        ctx.restore(); // Hết Thân
        ctx.restore(); // Hết Toàn Bộ Thỏ
      }

      requestAnimationFrame(render);
    }
    requestAnimationFrame(render);

    // ==========================================
    // KHỞI ĐỘNG CÂU CHUYỆN
    // ==========================================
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

        setTimeout(() => {
          landing.style.display = "none";
          isStoryStarted = true;

          // Đúng mốc thỏ đã cúi đầu sâu và đưa hoa ra trước (~14s), bắt đầu gõ lời thoại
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
          }, 13800);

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
