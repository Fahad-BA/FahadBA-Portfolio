#!/usr/bin/env python3
import json, os, secrets, hashlib, hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).parent
DATA = BASE / "data.json"
CONFIG = BASE / "admin-config.json"
PAGE = BASE / "fahadba-new.html"

DEFAULT = {
 "projects": [
  {"name":"Qattah","tag":"React · PWA","biz":"Group dining without the awkward arithmetic — everyone pays exactly for what they ordered, tax and tip allocated fairly, in Arabic.","tech":"React PWA with item-level cost allocation engine, full RTL layout and installable offline-friendly shell.","url":"https://q.fhidan.com"},
  {"name":"RAB — Read and Burn","tag":"Node.js · Privacy","biz":"Share a file, then watch it disappear. For documents that should not live forever.","tech":"Node.js, privacy-first: expiring signed links, scheduled destruction, manual burn, minimal retention.","url":"https://rab.fhidan.com"},
  {"name":"AMA — Ask Me Anything","tag":"Q&A Platform","biz":"A public front door for questions, with curated answers published directly to X.","tech":"Self-hosted Q&A platform with clean submission flow and direct X publishing pipeline.","url":""},
  {"name":"Easy Wa.me","tag":"Web Tool","biz":"Message any number without saving it first — one field, one tap, straight into WhatsApp.","tech":"Lightweight wa.me deep-link generator with instant validation. Zero accounts, zero storage.","url":"https://wa.fhidan.com"},
  {"name":"CoolDL Bot","tag":"Telegram Bot","biz":"Send a link, receive the video — media from almost any platform, inside Telegram.","tech":"Telegram bot with managed download queue, per-job state tracking and resilient retries, 24/7 on a home server.","url":"https://t.me/cooldlbot"},
  {"name":"AIDB — AI Dashboard","tag":"React · Supabase","biz":"One pane of glass for a fleet of AI agents — autonomous work stays observable and accountable.","tech":"React over Supabase real-time subscriptions, vibe-coded and self-hosted for full data control.","url":"https://github.com/Fahad-BA/AIDashboard"},
  {"name":"Solophone","tag":"HTML5 · Canvas","biz":"Broadcast-quality promo posters for the SOLOPHONE podcast — what needed a designer now takes a minute.","tech":"Pure HTML5/CSS3/JS canvas tooling: dynamic layout, live preview, one-click export.","url":"https://fhidan.com/solophone"},
  {"name":"Todo PWA","tag":"React · Express","biz":"Minimalist Notion-style tasks with subtasks and colour-coded categories, synced everywhere.","tech":"Vite + React client, Express back-end, cross-device sync, installable PWA.","url":"https://github.com/Fahad-BA/todo-tanstack"},
  {"name":"WC 2026 Bot","tag":"Telegram Bot","biz":"Live World Cup 2026 coverage in Arabic — goals, cards, lineups and full-time summaries.","tech":"Event-driven Telegram bot, Arabic localisation, timezone-aware fixture scheduling.","url":"https://github.com/Fahad-BA/wc-2026-telegram-bot-v2"},
  {"name":"TAD — TikTok Account Details","tag":"React · Vite PWA","biz":"Any TikTok account's real stats, privacy status and country — bilingual and honest about sources.","tech":"React/Vite PWA, two-step RapidAPI flow with public-source fallbacks.","url":"https://tad.fhidan.com"}
 ],
 "certs": [
  {"name":"CSM","desc":"Certified Scrum Master — Scrum Alliance.","url":"https://fahadba.com/files/CSM.pdf"},
  {"name":"PMI-PBA","desc":"Professional in Business Analysis training.","url":"https://fahadba.com/files/PMI-PBA.pdf"},
  {"name":"UX / UI","desc":"User experience & interface design — Koenig Solutions.","url":"https://fahadba.com/files/UX-UI.pdf"},
  {"name":"Prompt Engineering","desc":"AI prompt engineering — SDAIA.","url":"https://fahadba.com/files/PromptEngineering.pdf"}
 ],
 "jobs": [
  {"when":"2022 — Now","title":"IT Business Analysis Specialist","org":"Saudi Credit Information Company (SIMAH)","desc":"Requirements analysis, API integrations, documentation (ABRs, SRSs, SDDs), stakeholder alignment, and process/system improvements."},
  {"when":"2022","title":"Computer Engineer","org":"Ejada","desc":"Supported backend operations for SADAD, incident resolution, and availability for critical services."},
  {"when":"2022","title":"Technical Support Engineer","org":"Alshaya Retail Company","desc":"Prepared and configured PoS systems for Starbucks branches across KSA to ensure seamless deployment."}
 ]
}
DEFAULT["site"] = {
 "name_first":"Fahad","name_last":"Alhuqaili","eyebrow":"IT Business Analyst — SIMAH, Riyadh",
 "lede":"I turn ambiguous business problems into systems that ship. Requirements analysis, API integrations and agile delivery at Saudi Arabia's credit bureau — and, after hours, products I design, build and host myself.",
 "meta_current":"IT Business Analysis Specialist, SIMAH","meta_certified":"Scrum Master (CSM)",
 "meta_focus":"Requirements · Systems Design · AI Agents","meta_based":"Riyadh, Saudi Arabia",
 "resume_url":"https://fahadba.com/files/Resume.pdf","linkedin_url":"https://www.linkedin.com/in/fahad-alhuqaili",
 "projects_url":"https://fhidan.com/projects","footer":"© 2026 Fahad & Agents 😀","location":"Riyadh, KSA",
 "marquee":"Business Analysis,System Analysis,Agile / Scrum,API Design,Process Automation,AI Agents"
}
DEFAULT["skills"] = [{"name":x} for x in ["System Analysis","Business Analysis","Agile / Scrum","Process Automation","Requirements & Documentation","Stakeholder Management","AI Prompt Engineering","Vibe-coding","AI Agents"]]
DEFAULT["education"] = [
 {"name":"BSc Information System Engineering","desc":"Applied Engineering College · 2019–2022 · GPA 4.32/5. Systems analysis, databases, software engineering, applied systems design capstone."},
 {"name":"Diploma, Computer Programming","desc":"Technical & Vocational Training Corporation · 2016–2018 · GPA 4.04/5. Programming fundamentals, databases, application development."}
]
SITE_FIELDS = ["name_first","name_last","eyebrow","lede","meta_current","meta_certified","meta_focus","meta_based","resume_url","linkedin_url","projects_url","footer","location","marquee"]
FIELDS = {"skills":["name"],"education":["name","desc"],"projects":["name","tag","biz","tech","url"],"certs":["name","desc","url"],"jobs":["when","title","org","desc"]}
SESSIONS = set()

def load():
    if DATA.exists():
        d = json.loads(DATA.read_text())
        for k, v in DEFAULT.items():
            d.setdefault(k, json.loads(json.dumps(v)))
        return d
    DATA.write_text(json.dumps(DEFAULT, ensure_ascii=False, indent=1))
    return json.loads(json.dumps(DEFAULT))

def save(d):
    DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1))

def hash_pw(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 200000).hex()

ADMIN_HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Admin — FahadBA</title><style>
:root{--paper:#f2efe9;--ink:#141310;--muted:#6f6a60;--line:#d8d2c4;--accent:#b34724;--card:#faf8f3}
*{box-sizing:border-box;margin:0}body{background:var(--paper);color:var(--ink);font-family:-apple-system,Helvetica,Arial,sans-serif}
.wrap{max-width:880px;margin:0 auto;padding:0 20px 70px}
header{display:flex;justify-content:space-between;align-items:center;padding:22px 0;border-bottom:2px solid var(--ink)}
header b{letter-spacing:.14em;text-transform:uppercase;font-size:14px}
button{background:var(--ink);color:var(--paper);border:2px solid var(--ink);padding:11px 20px;font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;cursor:pointer;min-height:44px}
button:hover{background:var(--accent);border-color:var(--accent)}
button.ghost{background:none;color:var(--ink)}button.danger{background:none;color:var(--accent);border-color:var(--accent)}
button.danger:hover{background:var(--accent);color:#fff}
.tabs{display:flex;gap:10px;margin:28px 0;flex-wrap:wrap}
.tabs button{background:none;color:var(--ink)}.tabs button.on{background:var(--ink);color:var(--paper)}
.item{background:var(--card);border:1px solid var(--line);padding:20px;margin-bottom:14px}
.item h3{font-size:18px;margin-bottom:6px}.item p{color:var(--muted);font-size:14px;line-height:1.55}
.row{display:flex;gap:10px;margin-top:14px;flex-wrap:wrap}
form{background:var(--card);border:2px solid var(--ink);padding:24px;margin:22px 0}
label{display:block;font-size:11px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin:16px 0 7px}
input,textarea{width:100%;padding:13px;border:1px solid var(--line);background:#fff;font-size:16px;font-family:inherit}
textarea{min-height:84px;resize:vertical}
#login{max-width:420px;margin:12vh auto}
.msg{padding:14px 18px;margin:18px 0;font-size:14px;display:none}
.msg.ok{background:#e3efe0;border:1px solid #9db894}.msg.err{background:#f6e0d8;border:1px solid #d29a84}
</style></head><body><div class="wrap">
<div id="login"><header><b>FahadBA Admin</b></header>
<form id="setupForm" style="display:none"><h2>Create admin account</h2>
<label>Username</label><input id="su" autocomplete="username">
<label>Password</label><input id="sp" type="password" autocomplete="new-password">
<div class="row"><button>Create &amp; Sign In</button></div></form>
<form id="loginForm" style="display:none"><h2>Sign in</h2>
<label>Username</label><input id="lu" autocomplete="username">
<label>Password</label><input id="lp" type="password" autocomplete="current-password">
<div class="row"><button>Sign In</button></div></form>
<div class="msg" id="lmsg"></div></div>

<div id="app" style="display:none">
<header><b>FahadBA Admin</b><span><a href="https://fahadba.com/new" style="color:var(--accent);font-size:12px;font-weight:700;letter-spacing:.12em">VIEW PAGE ↗</a>
<button class="ghost" onclick="logout()" style="margin-left:14px">Logout</button></span></header>
<div class="tabs">
<button data-t="projects" class="on">Projects</button>
<button data-t="certs">Certificates</button>
<button data-t="jobs">Experience</button>
<button data-t="skills">Skills</button>
<button data-t="education">Education</button>
<button data-t="site">Site Content</button>
</div>
<button onclick="openForm()">+ Add New</button>
<div class="msg" id="msg"></div>
<form id="editForm" style="display:none"><h2 id="formTitle"></h2><div id="fields"></div>
<div class="row"><button type="submit">Save</button><button type="button" class="ghost" onclick="closeForm()">Cancel</button></div></form>
<div id="list" style="margin-top:22px"></div>
</div></div>
<script>
const SITE_FIELDS=[["name_first","First name"],["name_last","Last name"],["eyebrow","Eyebrow line"],["lede","Main description"],["meta_current","Meta: Currently"],["meta_certified","Meta: Certified"],["meta_focus","Meta: Focus"],["meta_based","Meta: Based in"],["resume_url","Résumé URL"],["linkedin_url","LinkedIn URL"],["projects_url","Projects URL"],["footer","Footer copyright"],["location","Footer location"],["marquee","Marquee items (comma separated)"]];
const FIELDS={skills:[["name","Skill"]],education:[["name","Degree"],["desc","Description"]],projects:[["name","Name"],["tag","Tag / Stack"],["biz","Business description"],["tech","Technical description"],["url","URL (optional)"]],
certs:[["name","Name"],["desc","Description"],["url","Certificate URL"]],
jobs:[["when","Period (e.g. 2022 — Now)"],["title","Job title"],["org","Organisation"],["desc","Description"]]};
let tab="projects",data={},editIdx=-1;
const $=id=>document.getElementById(id);
function msg(t,ok=true){const m=$("msg");m.textContent=t;m.className="msg "+(ok?"ok":"err");m.style.display="block";setTimeout(()=>m.style.display="none",3500)}
async function api(path,opts={}){const r=await fetch(path,{headers:{"Content-Type":"application/json"},...opts});const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.error||r.status);return j}
async function boot(){
 const s=await api("/api/status");
 if(s.authed){showApp()}
 else if(!s.configured){$("setupForm").style.display="block"}
 else{$("loginForm").style.display="block"}
}
$("setupForm").onsubmit=async e=>{e.preventDefault();try{await api("/api/setup",{method:"POST",body:JSON.stringify({username:$("su").value,password:$("sp").value})});showApp()}catch(err){lmsg(err.message)}};
$("loginForm").onsubmit=async e=>{e.preventDefault();try{await api("/api/login",{method:"POST",body:JSON.stringify({username:$("lu").value,password:$("lp").value})});showApp()}catch(err){lmsg(err.message)}};
function lmsg(t){const m=$("lmsg");m.textContent=t;m.className="msg err";m.style.display="block"}
async function logout(){await api("/api/logout",{method:"POST"});location.reload()}
async function showApp(){$("login").style.display="none";$("app").style.display="block";data=await api("/api/data");render()}
document.querySelectorAll(".tabs button").forEach(b=>b.onclick=()=>{tab=b.dataset.t;document.querySelectorAll(".tabs button").forEach(x=>x.classList.toggle("on",x===b));closeForm();
 document.querySelector("button[onclick='openForm()']").style.display=tab==="site"?"none":"";
 if(tab==="site")renderSite();else render()});
function renderSite(){
 $("list").innerHTML=`<form id="siteForm"><h2>Site Content</h2>`+SITE_FIELDS.map(([k,label])=>
  `<label>${label}</label>`+(k==="lede"?`<textarea id="s_${k}">${esc(data.site[k])}</textarea>`:`<input id="s_${k}" value="${esc(data.site[k])}">`)).join("")+
  `<div class="row"><button type="submit">Save All</button></div></form>`;
 $("siteForm").onsubmit=async e=>{e.preventDefault();const body={};SITE_FIELDS.forEach(([k])=>body[k]=$("s_"+k).value.trim());
  try{data=await api("/api/site",{method:"PUT",body:JSON.stringify(body)});msg("Saved — live on the page now.")}catch(err){msg(err.message,false)}};
}
function titleOf(it){return it.name||it.title||"(untitled)"}
function render(){
 $("list").innerHTML=data[tab].map((it,i)=>`<div class="item"><h3>${esc(titleOf(it))}</h3><p>${esc(it.biz||it.desc||"")}</p>
 <div class="row"><button class="ghost" onclick="openForm(${i})">Edit</button>
 <button class="ghost" onclick="move(${i},-1)">↑</button><button class="ghost" onclick="move(${i},1)">↓</button>
 <button class="danger" onclick="del(${i})">Delete</button></div></div>`).join("")||"<p>No items yet.</p>";
}
function esc(s){return String(s||"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
function openForm(i=-1){editIdx=i;$("formTitle").textContent=(i<0?"Add ":"Edit ")+tab.slice(0,-1);
 $("fields").innerHTML=FIELDS[tab].map(([k,label])=>`<label>${label}</label>`+
  (k==="biz"||k==="tech"||k==="desc"?`<textarea id="f_${k}">${esc(i>=0?data[tab][i][k]:"")}</textarea>`
   :`<input id="f_${k}" value="${esc(i>=0?data[tab][i][k]:"")}">`)).join("");
 $("editForm").style.display="block";$("editForm").scrollIntoView({behavior:"smooth"})}
function closeForm(){$("editForm").style.display="none";editIdx=-1}
$("editForm").onsubmit=async e=>{e.preventDefault();
 const item={};FIELDS[tab].forEach(([k])=>item[k]=$("f_"+k).value.trim());
 try{data=await api("/api/"+tab,{method:editIdx<0?"POST":"PUT",body:JSON.stringify({index:editIdx,item})});
 closeForm();render();msg("Saved — live on the page now.")}catch(err){msg(err.message,false)}};
async function del(i){if(!confirm("Delete \\""+titleOf(data[tab][i])+"\\"?"))return;
 try{data=await api("/api/"+tab,{method:"DELETE",body:JSON.stringify({index:i})});render();msg("Deleted.")}catch(err){msg(err.message,false)}}
async function move(i,d){const j=i+d;if(j<0||j>=data[tab].length)return;
 try{data=await api("/api/"+tab+"/move",{method:"POST",body:JSON.stringify({index:i,dir:d})});render()}catch(err){msg(err.message,false)}}
boot();
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_json(self, obj, code=200, cookie=None):
        cors = True
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if cookie: self.send_header("Set-Cookie", cookie)
        self.send_header("Access-Control-Allow-Origin", "https://fahadba.com")
        self.end_headers(); self.wfile.write(body)
    def send_html(self, html):
        body = html.encode() if isinstance(html, str) else html
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def body_json(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")
    def authed(self):
        c = self.headers.get("Cookie") or ""
        return any(part.strip().startswith("fba_session=") and part.strip().split("=",1)[1] in SESSIONS for part in c.split(";"))
    def do_GET(self):
        path = urlparse(self.path).path.rstrip("/") or "/"
        host = (self.headers.get("Host") or "").split(":")[0]
        if path == "/new" and host != "control.fahadba.com":
            self.send_html(PAGE.read_bytes())
        elif path == "/" and host == "control.fahadba.com":
            self.send_html(ADMIN_HTML)
        elif path == "/api/status":
            self.send_json({"configured": CONFIG.exists(), "authed": self.authed()})
        elif path == "/api/data":
            self.send_json(load())
        else:
            self.send_json({"error":"not found"}, 404)
    def do_POST(self): self.handle_write("POST")
    def do_PUT(self): self.handle_write("PUT")
    def do_DELETE(self): self.handle_write("DELETE")
    def handle_write(self, method):
        path = urlparse(self.path).path.rstrip("/")
        try: req = self.body_json()
        except Exception: return self.send_json({"error":"bad json"}, 400)
        if path == "/api/setup" and method == "POST":
            if CONFIG.exists(): return self.send_json({"error":"already configured"}, 403)
            u, p = (req.get("username") or "").strip(), req.get("password") or ""
            if len(u) < 3 or len(p) < 8: return self.send_json({"error":"username 3+ chars, password 8+ chars"}, 400)
            salt = secrets.token_hex(16)
            CONFIG.write_text(json.dumps({"username":u,"salt":salt,"hash":hash_pw(p,salt)}))
            os.chmod(CONFIG, 0o600)
            tok = secrets.token_urlsafe(32); SESSIONS.add(tok)
            return self.send_json({"ok":True}, cookie=f"fba_session={tok}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=86400")
        if path == "/api/login" and method == "POST":
            if not CONFIG.exists(): return self.send_json({"error":"not configured"}, 403)
            cfg = json.loads(CONFIG.read_text())
            if req.get("username") == cfg["username"] and hmac.compare_digest(hash_pw(req.get("password") or "", cfg["salt"]), cfg["hash"]):
                tok = secrets.token_urlsafe(32); SESSIONS.add(tok)
                return self.send_json({"ok":True}, cookie=f"fba_session={tok}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=86400")
            return self.send_json({"error":"wrong username or password"}, 401)
        if path == "/api/logout":
            return self.send_json({"ok":True}, cookie="fba_session=; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=0")
        if path == "/api/site" and method == "PUT":
            if not self.authed(): return self.send_json({"error":"login required"}, 401)
            data = load()
            data["site"] = {k: str(req.get(k, "")).strip() for k in SITE_FIELDS}
            save(data)
            return self.send_json(data)
        # CRUD
        parts = path.split("/")
        if len(parts) >= 3 and parts[1] == "api" and parts[2] in FIELDS:
            if not self.authed(): return self.send_json({"error":"login required"}, 401)
            kind = parts[2]; data = load(); items = data[kind]
            if len(parts) == 4 and parts[3] == "move" and method == "POST":
                i, d = req.get("index"), req.get("dir")
                j = i + d
                if not (0 <= i < len(items) and 0 <= j < len(items)): return self.send_json({"error":"bad move"}, 400)
                items[i], items[j] = items[j], items[i]
            elif method == "POST":
                item = {k: str(req.get("item", {}).get(k, "")).strip() for k in FIELDS[kind]}
                if not (item.get("name") or item.get("title")): return self.send_json({"error":"name/title required"}, 400)
                items.append(item)
            elif method == "PUT":
                i = req.get("index")
                if not (0 <= i < len(items)): return self.send_json({"error":"bad index"}, 400)
                items[i] = {k: str(req.get("item", {}).get(k, "")).strip() for k in FIELDS[kind]}
            elif method == "DELETE":
                i = req.get("index")
                if not (0 <= i < len(items)): return self.send_json({"error":"bad index"}, 400)
                items.pop(i)
            else:
                return self.send_json({"error":"method not allowed"}, 405)
            save(data)
            return self.send_json(data)
        self.send_json({"error":"not found"}, 404)

if __name__ == "__main__":
    load()
    ThreadingHTTPServer(("127.0.0.1", 8101), H).serve_forever()
