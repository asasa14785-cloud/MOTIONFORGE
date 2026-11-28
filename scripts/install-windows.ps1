$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root
py -3.11 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -e '.[mcp,scene,otio,vision,audio,research,quality]'
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Write-Warning 'FFmpeg not found in PATH. Install FFmpeg and FFprobe before analyzing footage.' }
& .\.venv\Scripts\python.exe -m motionforge.cli doctor
Write-Host 'MOTIONFORGE installed. Read SYSTEM_PROMPT_AR.md and connect the optional MCP server.'
