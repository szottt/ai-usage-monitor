@echo off
setlocal
set "app=%~dp0MonitorWidget.exe"
if exist "%app%" goto run
"%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /target:winexe /r:System.Web.Extensions.dll /out:"%app%" "%~dp0Widget.cs"
if errorlevel 1 (
  echo Check the .NET Framework compiler and folder permissions.
  pause
  exit /b 1
)
:run
start "" "%app%"
