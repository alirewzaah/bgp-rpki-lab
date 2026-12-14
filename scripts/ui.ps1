$ErrorActionPreference = "Stop"
$docker = "$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin\docker.exe"
if (-not (Test-Path $docker)) { $docker = "docker" }

$lab = Split-Path -Parent $PSScriptRoot
Set-Location $lab

Write-Host "Ensuring lab containers are up..."
& $docker compose up -d | Out-Host

$py = Get-Command py -ErrorAction SilentlyContinue
$python = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
  $runner = @("py", "-3")
} elseif ($python) {
  $runner = @("python")
} else {
  Write-Host "Python not found on Windows. Starting UI inside a container..."
  & $docker run --rm -d --name bgp-rpki-demo-ui `
    -p 8088:8088 `
    -v "${lab}/demo-ui:/app" `
    -v "//var/run/docker.sock:/var/run/docker.sock" `
    -w /app `
    python:3.12-alpine `
    sh -c "pip install -q --no-cache-dir docker >/dev/null 2>&1; apk add --no-cache docker-cli >/dev/null; python app.py"
  Start-Sleep -Seconds 3
  Start-Process "http://127.0.0.1:8088"
  Write-Host "UI: http://127.0.0.1:8088"
  exit 0
}

# Prefer host Python + host docker.exe for reliable vtysh exec
$env:Path = "$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin;" + $env:Path
Write-Host "Starting demo UI on http://127.0.0.1:8088"
Start-Process "http://127.0.0.1:8088"
& $runner[0] @($runner[1..($runner.Length-1)]) "$lab\demo-ui\app.py"
