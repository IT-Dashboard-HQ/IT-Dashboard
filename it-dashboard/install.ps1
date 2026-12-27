# Prepares the setup: finds or installs Hermes, then hands over to install.py
$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}
$german = (Get-UICulture).TwoLetterISOLanguageName -eq 'de'
if (-not $env:DASHBOARD_LANGUAGE) { $env:DASHBOARD_LANGUAGE = 'en' }  # only the suggestion, install.py asks
# The language has not been chosen yet: English, on a German Windows with a German line below
function Say($en, $de) { Write-Host $en; if ($german) { Write-Host $de -ForegroundColor DarkGray } }
$folder = $env:HERMES_HOME
if (-not $folder) { $folder = Join-Path $env:LOCALAPPDATA 'hermes' }
function HasHermes { (Test-Path (Join-Path $folder 'bin\hermes.exe')) -or (Test-Path (Join-Path $folder 'bin\hermes.cmd')) -or [bool](Get-Command hermes -ErrorAction SilentlyContinue) }
function FindPython {
    $p = Get-ChildItem (Join-Path $folder 'tools') -Directory -Filter 'python-*' -ErrorAction SilentlyContinue | Sort-Object Name | ForEach-Object { Join-Path $_.FullName 'python.exe' } | Where-Object { Test-Path $_ } | Select-Object -Last 1
    if ($p) { return $p }
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) { return $py.Source }
}
if (-not (HasHermes)) {
    Write-Host ''
    Write-Host '  IT-DASHBOARD' -ForegroundColor Yellow
    Write-Host ('  ' + ('-' * 60)) -ForegroundColor DarkBlue
    Say 'The dashboard needs Hermes Agent, a free program by Nous Research. It is not installed yet.' 'Das Dashboard braucht Hermes Agent, ein kostenloses Programm von Nous Research. Es ist noch nicht installiert.'
    if ($german) { Write-Host 'Jetzt vom Hersteller installieren? Das dauert etwa zehn Minuten [J/n]' -ForegroundColor DarkGray }
    $answer = Read-Host 'Install it from the maker now? It takes about ten minutes [Y/n]'
    if ($answer -match '^(n|no|nein)$') { Say 'Nothing was changed.' 'Es wurde nichts geändert.'; exit 1 }
    & powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol = 'Tls12'; iex (irm 'https://hermes-agent.nousresearch.com/install.ps1')"
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'User') + ';' + [Environment]::GetEnvironmentVariable('Path', 'Machine')
    if (-not (HasHermes)) { Say 'Hermes was not installed. Please try again.' 'Hermes wurde nicht installiert. Bitte versuch es noch einmal.'; exit 1 }
    Write-Host ''
}
$python = FindPython
if (-not $python) { Say 'Python was not found. It is part of Hermes, please repair Hermes first.' 'Python wurde nicht gefunden. Es gehört zu Hermes, bitte repariere zuerst Hermes.'; exit 1 }
$env:DASHBOARD_HERMES = $folder
& $python -I (Join-Path $PSScriptRoot 'install.py')
exit $LASTEXITCODE
