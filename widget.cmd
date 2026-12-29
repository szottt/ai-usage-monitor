@echo off
setlocal
set "out=%LOCALAPPDATA%\AIUsageMonitor"
if not exist "%out%" mkdir "%out%"
"%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /r:System.Web.Extensions.dll /out:"%out%\MonitorWidget.exe" "%~dp0Widget.cs"
if errorlevel 1 exit /b 1
start "" "%out%\MonitorWidget.exe"
