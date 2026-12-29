#!/usr/bin/env python3
"""Start the local dashboard and periodically query Codex if configured."""
import argparse, importlib.util, pathlib, threading, time, sys
import monitor
ROOT=pathlib.Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument("--codex-exe");p.add_argument("--port",type=int,default=8767);p.add_argument("--interval",type=int,default=60);args=p.parse_args()
if args.interval<60: p.error("interval must be >=60 seconds")
spec=importlib.util.spec_from_file_location("codex_collector",ROOT/"collect-codex.py")
collector=importlib.util.module_from_spec(spec);spec.loader.exec_module(collector)
def poll():
    while True:
        try: monitor.save("codex",collector.query(args.codex_exe),"Codex app-server")
        except Exception: print("Codex: leitura nao disponivel. Valores anteriores preservados.",file=sys.stderr,flush=True)
        time.sleep(args.interval)
def poll_claude():
    import collect_claude
    while True:
        try: collect_claude.collect()
        except Exception: print("Claude /usage indisponivel. Leitura anterior preservada.",file=sys.stderr,flush=True)
        time.sleep(max(600,args.interval))

def poll_antigravity():
    import collect_antigravity
    while True:
        try: collect_antigravity.collect()
        except Exception: print("Antigravity indisponivel. Leitura anterior preservada.",file=sys.stderr,flush=True)
        time.sleep(max(600,args.interval))

server=monitor.ThreadingHTTPServer(("127.0.0.1",args.port),monitor.Handler)
threading.Thread(target=poll_antigravity,daemon=True).start()
threading.Thread(target=poll_claude,daemon=True).start()
if args.codex_exe: threading.Thread(target=poll,daemon=True).start()
print(f"AI Usage Monitor: http://localhost:{args.port}",flush=True)
server.serve_forever()
