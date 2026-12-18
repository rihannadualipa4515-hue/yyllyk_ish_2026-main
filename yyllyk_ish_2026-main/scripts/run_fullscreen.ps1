$ErrorActionPreference = "Stop"

$projectDirectory = Split-Path -Parent $PSScriptRoot
$url = "http://127.0.0.1:8000/learn/django-git-diploma/"

Set-Location $projectDirectory

$server = Start-Process -FilePath "py" `
    -ArgumentList "manage.py", "runserver", "127.0.0.1:8000", "--noreload" `
    -WorkingDirectory $projectDirectory `
    -PassThru

for ($attempt = 0; $attempt -lt 30; $attempt++) {
    try {
        Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 1 | Out-Null
        break
    } catch {
        Start-Sleep -Milliseconds 250
    }
}

$chromePaths = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe",
    "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
    "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
)

$browser = $chromePaths | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $browser) {
    Write-Error "Google Chrome or Microsoft Edge was not found."
}

$arguments = @(
    "--app=$url",
    "--kiosk",
    "--new-window",
    "--disable-extensions"
)

Start-Process -FilePath $browser -ArgumentList $arguments
