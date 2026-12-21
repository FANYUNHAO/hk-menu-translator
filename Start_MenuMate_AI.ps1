$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $project
$key = Read-Host 'Paste your OpenAI API key (input is hidden)'
if ([string]::IsNullOrWhiteSpace($key)) {
    Write-Host 'No API key entered. The photo recognition function will remain unavailable.'
    exit 1
}
$env:OPENAI_API_KEY = $key.Trim()
$env:MENUMATE_MODEL = 'gpt-4.1-mini'
Write-Host 'Starting MenuMate with live AI recognition...'
& python run.py
