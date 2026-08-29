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

    /* DIALOGUE */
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
      x: -120,          // Vị trí gốc của toàn thân (nấp ngoài màn hình)
      bodyY: 0,
      turnAmount: 0,    // 0: Nghiêng 100% sang phải, 1: Quay thẳng mặt người xem
      headPeekX: 0,     // Độ vươn dài của đầu khi thò đầu dòm
      headTiltZ: 0,     // Nghiêng đầu dòm
      headBowX: 0,      // Cúi gập đầu nhìn xuống đất
      footL: 0,
      footR: 0,
      handsExtend: 0,   // Dâng hoa ra phía trước
      handsDropY: 0,
      eyeBlink: 1,
      earSwing: 0
    };

    function lerp(a, b, t) { return a + (b - a) * t; }

    function render() {
      ctx.clearRect(0, 0, width, height);

      // Bầu trời
      let skyGrad = ctx.createLinearGradient(0, 0, 0, height);
      skyGrad.addColorStop(0, "#120e24");
      skyGrad.addColorStop(0.45, "#2a1e3b");
      skyGrad.addColorStop(0.72, "#583852");
      skyGrad.addColorStop(0.85, "#1b333a");
      skyGrad.addColorStop(1, "#0d1f24");
      ctx.fillStyle = skyGrad;
      ctx.fillRect(0, 0, width, height);

      // Trăng khuyết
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

      // ==========================================================
      // TIMELINE DIỄN XUẤT CHUẨN XÁC
      // ==========================================================
      if (isStoryStarted) {
        animTime += 0.016;

        // 1. PHA 1: NẤP KÍN 100% THÂN & CHỈ THÒ ĐẦU DÒM (0s -> 3.5s)
        if (animTime < 3.5) {
          rabbit.x = -80; // Thân giấu kín bên ngoài màn hình
          rabbit.turnAmount = 0.15; // Hướng nghiêng
          
          if (animTime < 1.4) {
            // Vươn đầu nhô qua rìa
            let t = animTime / 1.4;
            rabbit.headPeekX = lerp(0, 105, t);
            rabbit.headTiltZ = 0.08;
          } else if (animTime < 2.6) {
            // Nghiêng hẳn đầu sang một bên tò mò
            rabbit.headPeekX = 105;
            rabbit.headTiltZ = lerp(rabbit.headTiltZ, 0.45, 0.08);
          } else {
            // Thu đầu nhẹ lại chuẩn bị bước ra
            rabbit.headTiltZ = lerp(rabbit.headTiltZ, 0.05, 0.1);
          }
        }
        // 2. PHA 2: BƯỚC ĐI NGHIÊNG ĐỒNG BỘ TOÀN THÂN (3.5s -> 10.0s)
        else if (animTime < 10.0) {
          let walkT = (animTime - 3.5) / 6.5;
          rabbit.headPeekX = lerp(rabbit.headPeekX, 0, 0.1); // Đầu gắn liền lại thân
          rabbit.x = lerp(-80, width * 0.5, walkT);

          // Nhịp bước chân & thân nhấp nhô
          let cycle = animTime * 4.8;
          rabbit.bodyY = Math.abs(Math.sin(cycle)) * -4.5;
          rabbit.footL = Math.sin(cycle) * 11;
          rabbit.footR = -Math.sin(cycle) * 11;
          rabbit.earSwing = Math.sin(cycle) * 0.08;

          // NGOẢNH MẶT NHÌN NGƯỜI XEM (mốc ~5.2s-6.3s & ~7.8s-8.9s)
          if ((animTime > 5.2 && animTime < 6.3) || (animTime > 7.8 && animTime < 8.9)) {
            rabbit.turnAmount = lerp(rabbit.turnAmount, 0.85, 0.09); // Xoay cả thân & đầu nhìn ra
            rabbit.headTiltZ = -0.1;
          } else {
            rabbit.turnAmount = lerp(rabbit.turnAmount, 0.0, 0.08); // Nhìn nghiêng theo hướng đi
            rabbit.headTiltZ = 0.05;
          }
        }
        // 3. PHA 3: RA GIỮA & XOAY NGƯỜI RA CHÍNH DIỆN (10.0s -> 11.8s)
        else if (animTime < 11.8) {
          rabbit.x = lerp(rabbit.x, width * 0.5, 0.1);
          rabbit.turnAmount = lerp(rabbit.turnAmount, 1.0, 0.08); // Quay 100% chính diện
          rabbit.headTiltZ = lerp(rabbit.headTiltZ, 0.0, 0.1);
          rabbit.footL = lerp(rabbit.footL, 0, 0.1);
          rabbit.footR = lerp(rabbit.footR, 0, 0.1);
          rabbit.bodyY = lerp(rabbit.bodyY, 0, 0.1);
        }
        // 4. PHA 4: CÚI GẬP ĐẦU NHÌN XUỐNG ĐẤT & DÂNG HOA RA PHÍA TRƯỚC (11.8s -> 14.5s)
        else if (animTime < 14.5) {
          // Đầu và cột sống gập xuống nhìn thẳng đất
          rabbit.headBowX = lerp(rabbit.headBowX, 1.0, 0.04);
          // Hai tay vươn dài dâng hoa ra trước ở tầm thấp
          rabbit.handsExtend = lerp(rabbit.handsExtend, 1.0, 0.04);
          rabbit.handsDropY = lerp(rabbit.handsDropY, 16, 0.04);
        }
        // 5. PHA 5: DUY TRÌ TƯ THẾ CÚI ĐẦU & THỞ NHẸ (14.5s+)
        else {
          rabbit.bodyY = Math.sin(animTime * 2.2) * 1.5;
        }

        // Chớp mắt
        if (Math.sin(animTime * 2.5) > 0.96) {
          rabbit.eyeBlink = 0.1;
        } else {
          rabbit.eyeBlink = lerp(rabbit.eyeBlink, 1, 0.25);
        }
      }

      // ==========================================================
      // RENDER NHÂN VẬT THỎ VỚI KHỚP NỐI ĐỒNG BỘ
      // ==========================================================
      if (rabbit.x > -160 || rabbit.headPeekX > 0) {
        ctx.save();
        ctx.translate(rabbit.x, groundY + rabbit.bodyY);

        let turn = rabbit.turnAmount; // 0 (Nghiêng) -> 1 (Chính diện)
        let bow = rabbit.headBowX;    // 0 (Thẳng) -> 1 (Cúi gập nhìn đất)

        // 1. Bóng đổ
        ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
        ctx.beginPath();
        let shadowW = lerp(32, 48, turn) + bow * 6;
        ctx.ellipse(0, 0, shadowW, 8.5, 0, 0, Math.PI * 2);
        ctx.fill();

        // 2. Chân thỏ (Đi nghiêng hoặc Đứng chính diện)
        ctx.fillStyle = "#E4ECF4";
        ctx.beginPath();
        if (turn < 0.5) {
          // Hai chân bước dọc theo chiều đi
          ctx.ellipse(-12 + rabbit.footL, -4, 11, 6.5, 0, 0, Math.PI * 2);
          ctx.ellipse(12 + rabbit.footR, -4, 11, 6.5, 0, 0, Math.PI * 2);
        } else {
          // Hai chân đứng song song chính diện
          ctx.ellipse(-20 * turn, -4, 12, 7.5, -0.1, 0, Math.PI * 2);
          ctx.ellipse(20 * turn, -4, 12, 7.5, 0.1, 0, Math.PI * 2);
        }
        ctx.fill();

        // 3. Thân người (Đồng bộ góc xoay)
        ctx.save();
        let bodyW = lerp(26, 36, turn);
        let bodyH = lerp(40, 34, bow); // ép người khi cúi
        ctx.fillStyle = "#F8FAFD";
        ctx.beginPath();
        ctx.ellipse(0, -36 + bow * 6, bodyW, bodyH, 0, 0, Math.PI * 2);
        ctx.fill();

        // Bụng
        ctx.fillStyle = "#FFFFFF";
        ctx.beginPath();
        let bellyX = lerp(10, 0, turn);
        ctx.ellipse(bellyX, -34 + bow * 6, bodyW * 0.75, bodyH * 0.75, 0, 0, Math.PI * 2);
        ctx.fill();

        // 4. ĐẦU THỎ (Có cơ chế vươn dòm & cúi nhìn đất)
        ctx.save();
        let headBaseX = rabbit.headPeekX; // Khi thò đầu từ rìa
        let headBaseY = lerp(-72, -56, bow); // Hạ thấp đầu khi cúi nhìn đất
        ctx.translate(headBaseX, headBaseY);
        ctx.rotate(rabbit.headTiltZ);

        // Hai tai (Cụp rủ theo góc cúi)
        let earSpread = lerp(12, 18, turn);
        let earDroop = lerp(0.1, 0.45, bow) + rabbit.earSwing;

        // Tai trái
        ctx.save();
        ctx.translate(-earSpread * (1 - bow * 0.3), -16);
        ctx.rotate(-earDroop);
        ctx.fillStyle = "#F2F6FA";
        ctx.strokeStyle = "#D1DEEB";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.ellipse(0, -30, 9.5, 34, -0.05, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#FBCFE8";
        ctx.beginPath();
        ctx.ellipse(0, -28, 5, 22, -0.05, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Tai phải
        ctx.save();
        ctx.translate(earSpread * (1 - bow * 0.3), -16);
        ctx.rotate(earDroop);
        ctx.fillStyle = "#F2F6FA";
        ctx.strokeStyle = "#D1DEEB";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.ellipse(0, -30, 9.5, 34, 0.05, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#FBCFE8";
        ctx.beginPath();
        ctx.ellipse(0, -28, 5, 22, 0.05, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Khối đầu tròn
        ctx.fillStyle = "#FFFFFF";
        ctx.strokeStyle = "#E2ECF6";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        let headRadiusW = lerp(26, 30, turn);
        ctx.ellipse(0, 0, headRadiusW, 28, 0, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();

        // GƯƠNG MẶT (CHUYỂN ĐỔI THEO GÓC NHÌN & KHI CÚI ĐẦU NHÌN XUỐNG ĐẤT)
        if (bow > 0.85) {
          // KHI CÚI GẬP ĐẦU NHÌN XUỐNG ĐẤT: Mặt giấu xuống dưới, chỉ thấy đỉnh đầu & chỏm lông
          ctx.fillStyle = "#E8EEF5";
          ctx.beginPath();
          ctx.ellipse(0, -6, 12, 6, 0, 0, Math.PI * 2);
          ctx.fill();
        } else {
          // KHI NGÓ HOẶC BƯỚC ĐI
          ctx.save();
          ctx.scale(1, rabbit.eyeBlink);

          if (turn < 0.4) {
            // Mắt & mũi theo góc nghiêng
            ctx.fillStyle = "#1E293B";
            ctx.beginPath();
            ctx.ellipse(12, -2, 3.4, 4.2, 0, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = "#FFFFFF";
            ctx.beginPath();
            ctx.arc(13.2, -3.6, 1.2, 0, Math.PI * 2);
            ctx.fill();

            // Mũi nghiêng
            ctx.fillStyle = "#F472B6";
            ctx.beginPath();
            ctx.arc(24, 2, 2.4, 0, Math.PI * 2);
            ctx.fill();
          } else {
            // Mắt & mũi chính diện
            let eyeX = lerp(8, 11, turn);
            ctx.fillStyle = "#1E293B";
            ctx.beginPath();
            ctx.ellipse(-eyeX, -2, 3.4, 4.3, 0, 0, Math.PI * 2);
            ctx.ellipse(eyeX, -2, 3.4, 4.3, 0, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#FFFFFF";
            ctx.beginPath();
            ctx.arc(-eyeX + 1.2, -3.6, 1.3, 0, Math.PI * 2);
            ctx.arc(eyeX + 1.2, -3.6, 1.3, 0, Math.PI * 2);
            ctx.fill();

            // Má hồng
            ctx.fillStyle = "rgba(253, 164, 175, 0.55)";
            ctx.beginPath();
            ctx.ellipse(-eyeX - 3, 7, 5, 3, 0, 0, Math.PI * 2);
            ctx.ellipse(eyeX + 3, 7, 5, 3, 0, 0, Math.PI * 2);
            ctx.fill();

            // Mũi & miệng
            ctx.fillStyle = "#F472B6";
            ctx.beginPath();
            ctx.ellipse(0, 3, 2.3, 1.5, 0, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#64748B";
            ctx.lineWidth = 1.1;
            ctx.beginPath();
            ctx.moveTo(-2.5, 7);
            ctx.quadraticCurveTo(0, 5, 2.5, 7);
            ctx.stroke();
          }
          ctx.restore();
        }

        ctx.restore(); // Hết Đầu

        // 5. HAI CÁNH TAY VÀ BÓ HOA CẨM TÚ CẦU (ĐỒNG BỘ GÓC BƯỚC & DÂNG HOA RA TRƯỚC)
        ctx.save();
        let armBaseX = lerp(16, 0, turn) + rabbit.handsExtend * 26; // Dâng dài ra phía trước
        let armBaseY = -28 + rabbit.handsDropY; // Hạ thấp ngang bụng/ngực khi cúi đầu
        ctx.translate(armBaseX, armBaseY);

        // Bó hoa cẩm tú cầu
        ctx.save();
        ctx.translate(0, -6);

        // Cuống & nơ
        ctx.strokeStyle = "#4B7A5D";
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(0, 6); ctx.lineTo(-10, 26);
        ctx.moveTo(3, 8); ctx.lineTo(-2, 28);
        ctx.moveTo(6, 6); ctx.lineTo(6, 26);
        ctx.stroke();

        ctx.fillStyle = "#F1F5F9";
        ctx.beginPath();
        ctx.ellipse(-2, 18, 6.5, 3.5, 0, 0, Math.PI * 2);
        ctx.fill();

        // Cụm hoa tú cầu xanh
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

        // Cánh tay ôm nâng hoa
        ctx.fillStyle = "#FFFFFF";
        ctx.strokeStyle = "#DCE8F3";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        if (turn < 0.4) {
          // Tay ôm hoa nhìn nghiêng
          ctx.ellipse(-6, 2, 6, 11, 0.35, 0, Math.PI * 2);
          ctx.ellipse(8, 2, 6, 11, -0.35, 0, Math.PI * 2);
        } else {
          // Hai tay dâng hoa chính diện
          ctx.ellipse(-15, 2, 6, 11, 0.4 + rabbit.handsExtend * 0.25, 0, Math.PI * 2);
          ctx.ellipse(15, 2, 6, 11, -0.4 - rabbit.handsExtend * 0.25, 0, Math.PI * 2);
        }
        ctx.fill(); ctx.stroke();

        ctx.restore(); // Hết Tay & Hoa

        ctx.restore(); // Hết Thân
        ctx.restore(); // Hết Toàn Bộ Thỏ
      }

      requestAnimationFrame(render);
    }
    requestAnimationFrame(render);

    // KHỞI ĐỘNG CÂU CHUYỆN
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

          // Đúng mốc thỏ đã cúi đầu nhìn đất & đưa hoa ra phía trước (~14s)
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
          }, 14000);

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
