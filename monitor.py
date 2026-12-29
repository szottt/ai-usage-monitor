#!/usr/bin/env python3
"""Local-only quota monitor. Never reads transcripts, auth files or API keys."""
import argparse, datetime as dt, fcntl, json, math, os, pathlib, sys, tempfile, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT=pathlib.Path(__file__).resolve().parent
DATA=pathlib.Path(os.environ.get("AI_USAGE_DATA",ROOT/"data"))
PROVIDERS=("claude","antigravity","codex")
def percent(v):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=100: raise ValueError("invalid percentage")
    return round(v,2)
def window(label,remaining,reset=None):
    if not isinstance(label,str) or not 1<=len(label)<=80: raise ValueError("invalid label")
    if reset is not None and (isinstance(reset,bool) or not isinstance(reset,(int,float)) or not math.isfinite(reset) or not 0<reset<4102444800): raise ValueError("invalid reset")
    return {"label":label,"remaining":percent(remaining),"reset":int(reset) if reset else None}
def save(provider,windows,source):
    if provider not in PROVIDERS or not windows: raise ValueError("no quotas")
    DATA.mkdir(mode=0o700,parents=True,exist_ok=True)
    row={"provider":provider,"source":source,"updated":int(time.time()),"windows":windows}
    with (DATA/(provider+".lock")).open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        fd,name=tempfile.mkstemp(dir=DATA)
        with os.fdopen(fd,"w") as handle: json.dump(row,handle)
        os.replace(name,DATA/(provider+".json"))
        with (DATA/(provider+".jsonl")).open("a") as handle: handle.write(json.dumps(row)+"\n")
    return row
def claude(raw):
    out=[]
    for key,name in (("five_hour","5 horas"),("seven_day","7 dias")):
        w=raw.get("rate_limits",{}).get(key)
        if isinstance(w,dict) and w.get("used_percentage") is not None:
            out.append(window(name,100-percent(w["used_percentage"]),w.get("resets_at")))
    return out
def codex(raw):
    out=[]
    groups=raw.get("rateLimitsByLimitId") or {"codex":raw.get("rateLimits")}
    for k,g in groups.items():
        if not isinstance(g,dict): continue
        # A quota ID is only used if it follows conservative safe syntax.
        safe="".join(c for c in str(k) if c.isascii() and (c.isalnum() or c in "-_"))[:35] or "codex"
        for key,default in (("primary","Principal"),("secondary","Secundaria")):
            w=g.get(key)
            if isinstance(w,dict) and w.get("usedPercent") is not None:
                mins=w.get("windowDurationMins")
                duration={300:"5 horas",10080:"7 dias"}.get(mins,default)
                out.append(window((duration if len(groups)==1 else safe+" / "+duration),100-percent(w["usedPercent"]),w.get("resetsAt")))
    return out
def sanitize_manual(args):
    r=dt.datetime.fromisoformat(args.reset).timestamp() if args.reset else None
    if args.reset and dt.datetime.fromisoformat(args.reset).tzinfo is None: raise ValueError("use timezone in reset")
    return window(args.label,args.remaining,r)
def state():
    vals=[]
    for p in PROVIDERS:
        try:
            v=json.loads((DATA/(p+".json")).read_text())
            if v.get("provider")==p: vals.append(v)
        except (OSError,ValueError): pass
    return {"now":int(time.time()),"providers":vals}
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host") not in (f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"):
            self.send_error(403);return
        if self.path=="/": body=(ROOT/"index.html").read_bytes(); mime="text/html; charset=utf-8"
        elif self.path=="/api/usage": body=json.dumps(state()).encode();mime="application/json"
        else: self.send_error(404);return
        self.send_response(200);self.send_header("Content-Type",mime);self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Referrer-Policy","no-referrer");self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'");self.end_headers();self.wfile.write(body)
    def log_message(self,*args): pass
def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    serve=sub.add_parser("serve");serve.add_argument("--port",type=int,default=8767)
    sub.add_parser("claude-statusline");sub.add_parser("codex-json");sub.add_parser("status")
    m=sub.add_parser("manual");m.add_argument("provider",choices=PROVIDERS);m.add_argument("label");m.add_argument("remaining",type=float);m.add_argument("--reset")
    a=p.parse_args()
    if a.cmd=="serve":
        print(f"Painel local: http://127.0.0.1:{a.port}",flush=True)
        ThreadingHTTPServer(("127.0.0.1",a.port),Handler).serve_forever()
    elif a.cmd=="status": print(json.dumps(state(),ensure_ascii=False,indent=2))
    elif a.cmd=="claude-statusline":
        try:
            wins=claude(json.load(sys.stdin))
            if wins: save("claude",wins,"Claude Code statusline")
            print("AI Usage: "+" | ".join(f'{w["label"]} {w["remaining"]:.0f}% livre' for w in wins) if wins else "AI Usage: aguardando cota")
        except Exception: print("AI Usage: aguardando cota")
    elif a.cmd=="codex-json":
        wins=codex(json.load(sys.stdin)); print(json.dumps(save("codex",wins,"Codex app-server"),ensure_ascii=False))
    elif a.cmd=="manual":
        w=sanitize_manual(a); old=next((x for x in state()["providers"] if x["provider"]==a.provider and x["source"]=="Manual"),{})
        wins=[x for x in old.get("windows",[]) if x["label"]!=w["label"]]+[w]
        save(a.provider,wins,"Manual")
if __name__=="__main__": main()
