<p align="center">
  <img src="docs/banner.svg" width="100%" alt="AI Usage Monitor — Your AI quotas, one glance away.">
</p>

<p align="center"><strong>English</strong> · <a href="README.pt-BR.md">Português do Brasil</a></p>

<p align="center">
  <img src="https://img.shields.io/badge/Windows-1864AB?style=flat-square" alt="Windows">
  <img src="https://img.shields.io/badge/WSL-334155?style=flat-square" alt="WSL">
  <img src="https://img.shields.io/badge/Python-3.10%2B-306998?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/C%23-7044A3?style=flat-square" alt="C#">
</p>

<p align="center">Check your remaining Claude Code, Antigravity and Codex quotas in a local dashboard or an optional Windows widget. This independent project uses your own signed-in accounts. The interface is in Brazilian Portuguese.</p>

## How it works

Hover over the tab on the right edge of your desktop. The four cards show your remaining five-hour and weekly quotas. Antigravity has separate cards for Gemini and its Claude/GPT group. Click outside to collapse the widget or click a card to open the dashboard.

<img src="docs/widget.png" alt="Windows widget with four cards showing remaining usage" width="400">

The screenshots use sample data. In this example, Codex has 54% left for the week but just 18% for the five-hour window. The indicator turns yellow at 20% remaining and red at 10%. The dashboard shows the source, last update and reset time in Brasília time when available.

![Local dashboard showing Claude Code, Antigravity and Codex quotas](docs/painel.png)

## Set up on Windows

1. Use Ubuntu on Windows Subsystem for Linux (WSL), Bash and Python 3.10 or newer. Download the repository via **Code → Download ZIP** and extract it locally.
2. Install and sign in to the official tools you use. The monitor looks for `~/.local/bin/claude` and `~/.local/bin/agy` in Ubuntu. For Codex, it checks the Ubuntu PATH and then the Windows app.
3. Open an Ubuntu terminal in the extracted folder containing `iniciar.sh` and run the command below.

```bash
bash iniciar.sh
```

4. Keep the terminal open and visit [the local dashboard](http://localhost:8767) in Windows. Press Ctrl+C in Ubuntu to stop the server.
5. Optionally run `widget.cmd` from File Explorer. This requires the 64-bit .NET Framework 4.x compiler. For later launches, start the server and open `%LOCALAPPDATA%\AIUsageMonitor\MonitorWidget.exe`. Choose **Sair do widget** in the system tray to exit the widget.

## Refresh intervals and limitations

- The widget reads the local dashboard every 15 seconds.
- Codex checks `account/rateLimits/read` every minute by default. This covers Codex usage only.
- Antigravity runs `agy usage --json` every ten minutes by default.
- Claude Code runs `/usage` in a temporary terminal every ten minutes by default. Its parser expects English output and the America/Sao_Paulo time zone. CLI changes can interrupt collection.
- A reading older than 15 minutes is marked **Desatualizado** (stale). A missing value means the quota is unknown.

## Privacy

The server listens on 127.0.0.1 without authentication. Other local processes can read the dashboard. Keep the port private. The CLIs contact their providers through your local sessions. Usage history in `data/` includes percentages, sources and timestamps. Share a clean Git archive and keep your local data, credentials and settings private.

## Tests

Run `python3 -m unittest` in Ubuntu. Tests use synthetic data and require no sign-in.
