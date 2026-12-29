"""Query the official CLI without printing or persisting raw account data."""
import json
from pathlib import Path
import subprocess

AGY = Path.home() / ".local/bin/agy"

def query():
    result = subprocess.run([AGY, "usage", "--json"], stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            timeout=25, check=True)
    return json.loads(result.stdout)

import datetime
import monitor

GROUPS = {"Gemini Models":"Gemini", "Claude and GPT models":"Claude/GPT"}
PERIODS = {"Weekly Limit Remaining":"7 dias","Five Hour Limit Remaining":"5 horas"}

def parse(data):
    if data.get("status") != "SUCCESS":
        raise ValueError("usage unavailable")
    rows = {}
    for line in data["response"].splitlines():
        fields = line.split("\t")
        if len(fields)<2 or fields[0] not in GROUPS or fields[1] not in PERIODS:
            continue
        group,period,pct,stamp = fields
        if not pct.endswith("%") or (group,period) in rows:
            raise ValueError("invalid quota")
        reset = None
        if stamp:
            if not stamp.endswith("Z"):
                raise ValueError("expected UTC")
            reset = datetime.datetime.fromisoformat(stamp[:-1]+"+00:00").timestamp()
        rows[group,period] = monitor.window(GROUPS[group]+" · "+PERIODS[period],float(pct[:-1]),reset)
    if not rows:
        raise ValueError("missing quotas")
    return [rows[g,p] for g in GROUPS for p in reversed(PERIODS) if (g,p) in rows]

def collect():
    return monitor.save("antigravity",parse(query()),"Antigravity CLI")

if __name__ == "__main__":
    print(collect())
