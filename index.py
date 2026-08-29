import os, json, time, hashlib
from datetime import datetime, timezone
from urllib.parse import urlparse

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "")
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
OWNER_EMAIL = os.getenv("OWNER_EMAIL", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", "onboarding@resend.dev")
UPSTASH_URL = os.getenv("UPSTASH_REDIS_REST_URL", "")
UPSTASH_TOKEN = os.getenv("UPSTASH_REDIS_REST_TOKEN", "")

def now():
    return datetime.now(timezone.utc).isoformat()

def client_ip(request: Request):
    forwarded = request.headers.get("x-forwarded-for", "")
    return (forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "unknown"))

def ip_hash(ip):
    salt=os.getenv("IP_HASH_SALT","change-this-salt")
    return hashlib.sha256((salt+ip).encode()).hexdigest()[:16]

def upstash(command):
    if not UPSTASH_URL or not UPSTASH_TOKEN:
        return None
    import urllib.request
    req=urllib.request.Request(UPSTASH_URL, data=json.dumps(command).encode(), method="POST",
        headers={"Authorization":f"Bearer {UPSTASH_TOKEN}","Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=4) as r:
            return json.loads(r.read().decode())
    except Exception:
        return None

def save_event(event):
    sid=event.get("session_id","unknown")
    key=f"apology:event:{int(time.time()*1000)}:{sid}"
    upstash(["SETEX", key, 60*60*24*30, json.dumps(event, ensure_ascii=False)])
    upstash(["LPUSH", f"apology:session:{sid}", json.dumps(event, ensure_ascii=False)])
    upstash(["EXPIRE", f"apology:session:{sid}", 60*60*24*30])

def send_email(event):
    if not (RESEND_API_KEY and OWNER_EMAIL):
        return False
    import urllib.request
    label={
        "link_opened":"Mở link",
        "story_started":"Bắt đầu câu chuyện",
        "story_text_completed":"Đã xem hết lời thoại",
        "story_replayed":"Xem lại đoạn mở đầu",
        "page_closed":"Rời trang"
    }.get(event.get("event"), event.get("event","Sự kiện"))
    sid=event.get("session_id","unknown")
    html=f"""<div style="font-family:Arial,sans-serif;line-height:1.6">
      <h2>🌿 Website xin lỗi — có hoạt động mới</h2>
      <p><b>Sự kiện:</b> {label}</p>
      <p><b>Thời gian UTC:</b> {event.get("at",now())}</p>
      <p><b>Session:</b> {sid}</p>
      <p><b>Tiến độ:</b> {event.get("progress","—")}</p>
      <p><b>IP hash:</b> {event.get("ip_hash","—")}</p>
      <hr><small>Thông báo tự động từ hệ thống website.</small>
    </div>"""
    body={"from":FROM_EMAIL,"to":[OWNER_EMAIL],"subject":f"🌿 Website: {label}",
          "html":html}
    req=urllib.request.Request("https://api.resend.com/emails",data=json.dumps(body).encode(),
        headers={"Authorization":f"Bearer {RESEND_API_KEY}","Content-Type":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=7):
            return True
    except Exception:
        return False

@app.get("/api/health")
def health():
    return {"ok":True,"storage":bool(UPSTASH_URL and UPSTASH_TOKEN),"email":bool(RESEND_API_KEY and OWNER_EMAIL)}

@app.post("/api/track")
async def track(request: Request):
    try:
        data=await request.json()
    except Exception:
        return JSONResponse({"ok":False,"error":"invalid_json"},status_code=400)
    event=str(data.get("event","unknown"))[:64]
    if event not in {"link_opened","story_started","story_text_completed","story_replayed","page_closed"}:
        return JSONResponse({"ok":False,"error":"event_not_allowed"},status_code=400)
    data["event"]=event
    data["at"]=data.get("at") or now()
    data["ip_hash"]=ip_hash(client_ip(request))
    data["ua"]=request.headers.get("user-agent","")[:220]
    save_event(data)
    # Email on important milestones, not every page heartbeat.
    if event in {"link_opened","story_started","story_text_completed"}:
        send_email(data)
    return {"ok":True}

@app.get("/api/admin/session/{session_id}")
async def admin_session(session_id: str, request: Request):
    if not ADMIN_TOKEN or request.headers.get("x-admin-token") != ADMIN_TOKEN:
        return JSONResponse({"error":"unauthorized"},status_code=401)
    raw=upstash(["LRANGE",f"apology:session:{session_id}",0,200])
    items=[]
    if raw and raw.get("result"):
        for x in raw["result"]:
            try: items.append(json.loads(x))
            except: pass
    return {"session_id":session_id,"events":items}
