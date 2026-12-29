#!/usr/bin/env python3
"""Query Codex app-server over stdio. No prompts, no auth file reads."""
import argparse, json, os, queue, shutil, subprocess, threading, time
import monitor
def query(exe):
    proc=subprocess.Popen([exe,"app-server","--forced-login-method","chatgpt"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding="utf-8")
    lines=queue.Queue()
    def reader():
        for line in proc.stdout: lines.put(line)
        lines.put(None)
    threading.Thread(target=reader,daemon=True).start()
    def send(message):
        proc.stdin.write(json.dumps(message)+"\n");proc.stdin.flush()
    def read(i):
        deadline=time.monotonic()+20
        while True:
            try: line=lines.get(timeout=max(0,deadline-time.monotonic()))
            except queue.Empty: raise RuntimeError("no app-server response")
            if line is None: raise RuntimeError("app-server exited")
            try: r=json.loads(line)
            except ValueError: continue
            if r.get("id")==i:
                if r.get("error"): raise RuntimeError("app-server error: "+str(r["error"].get("code")))
                return r["result"]
    try:
        send({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"clientInfo":{"name":"ai-usage-monitor","version":"0.1.0"}}});read(1)
        send({"jsonrpc":"2.0","method":"initialized"})
        send({"jsonrpc":"2.0","id":2,"method":"account/rateLimits/read"});return monitor.codex(read(2))
    finally:
        proc.stdin.close()
        try: proc.wait(timeout=2)
        except subprocess.TimeoutExpired: proc.terminate()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--exe",default=shutil.which("codex"));a=p.parse_args()
    if not a.exe: p.error("Codex executable not found; specify --exe")
    try: print(json.dumps(monitor.save("codex",query(a.exe),"Codex app-server"),ensure_ascii=False))
    except (OSError,RuntimeError,ValueError) as e: raise SystemExit("Quota unavailable: "+str(e))
