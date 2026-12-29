import os,pty,fcntl,termios,struct,select,subprocess,time,re,pathlib
def query():
    m,s=pty.openpty()
    fcntl.ioctl(s,termios.TIOCSWINSZ,struct.pack('HHHH',60,130,0,0))
    proc=subprocess.Popen([str(pathlib.Path.home()/'.local/bin/claude'),'--strict-mcp-config','--no-chrome','--setting-sources','user','--settings','{"disableAllHooks":true}'],stdin=s,stdout=s,stderr=s,start_new_session=True,env=dict(os.environ,TZ='America/Sao_Paulo',LC_ALL='C.UTF-8',TERM='xterm-256color',DISABLE_TELEMETRY='1',DISABLE_AUTOUPDATER='1',CLAUDE_CODE_DISABLE_TERMINAL_TITLE='1'))
    os.close(s)
    buf=b''
    sent=False
    end=time.monotonic()+15
    try:
        while time.monotonic()<end and proc.poll() is None:
            if select.select([m],[],[],.25)[0]:
                buf+=os.read(m,65536)
                if buf.count(b'America/Sao_Paulo')>=2 or len(buf)>500000: break
                if not sent and '❯'.encode() in buf and b'trust' not in buf.lower():
                    time.sleep(.4)
                    os.write(m,b'/usage')
                    time.sleep(.35)
                    os.write(m,b'\r')
                    sent=True
        clean=re.sub(r'\x1b\][^\x07]*?\x07|\x1b\[[?0-9;:>]*[A-Za-z~]',' ',buf.decode(errors='ignore'))
        return parse(' '.join(clean.split()))
    finally:
        os.close(m)
        proc.terminate()
        try: proc.wait(2)
        except subprocess.TimeoutExpired: proc.kill();proc.wait()

import datetime as dt
from zoneinfo import ZoneInfo
import monitor
BR=ZoneInfo("America/Sao_Paulo")

def parse(text,now=None):
    now=now or dt.datetime.now(BR)
    results=[]
    for key,label in [('Current session','5 horas'),('Current week (all models)','7 dias')]:
        part=text.split(key,1)[-1] if key in text else ''
        match=re.match(r'[^0-9%]{0,120}(\d{1,3})% used Rese[t ]s (.{1,35}?) \(America/Sao_Paulo\)',part)
        if not match: raise ValueError('Incomplete quota display')
        used,stamp=match.groups()
        for fmt in ('%I:%M%p','%I%p','%b %d, %Y, %I:%M%p','%b %d, %Y, %I%p','%b %d, %I:%M%p','%b %d, %I%p'):
            try: reset=dt.datetime.strptime(stamp,fmt).replace(tzinfo=BR)
            except ValueError: continue
            if '%b' not in fmt:
                reset=dt.datetime.combine(now.date(),reset.timetz())
                if reset<=now: reset+=dt.timedelta(days=1)
            elif '%Y' not in fmt:
                reset=reset.replace(year=now.year)
                if reset<=now: reset=reset.replace(year=now.year+1)
            break
        else: raise ValueError('Unknown reset')
        if not 0<(reset-now).total_seconds()<= (18120 if not results else 605000):
            raise ValueError('Unexpected reset')
        results.append(monitor.window(label,100-monitor.percent(int(used)),reset.timestamp()))
    return results

def collect():
    return monitor.save('claude',query(),'Claude Code /usage')

if __name__=='__main__': print(collect())

