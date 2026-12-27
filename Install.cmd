@echo off
setlocal
title IT-Dashboard
rem Nothing to copy or unpack: double-click this file, even inside the ZIP file.
set "DASHBOARD_HERE=%~dp0"
if exist "%~dp0it-dashboard\install.ps1" goto here
powershell -NoProfile -ExecutionPolicy Bypass -Command "Add-Type -AssemblyName System.IO.Compression.FileSystem; $d=(New-Object -ComObject Shell.Application).NameSpace('shell:Downloads').Self.Path; $o=@($env:DASHBOARD_HERE,$d,[Environment]::GetFolderPath('Desktop'),[Environment]::GetFolderPath('MyDocuments')) | Where-Object {$_}; $z=Get-ChildItem -LiteralPath $o -Filter 'it-dashboard-*.zip' -File -ErrorAction SilentlyContinue | ForEach-Object {$f=$_; $a=$null; try{$a=[IO.Compression.ZipFile]::OpenRead($f.FullName); $e=$a.Entries | Where-Object {$_.FullName -match '^([^/]+/)?it-dashboard/package-info[.]json$'} | Select-Object -First 1; if($e){$r=New-Object IO.StreamReader($e.Open()); $v=($r.ReadToEnd() | ConvertFrom-Json).version; $r.Dispose(); [pscustomobject]@{File=$f.FullName; Version=[version]$v; Time=$f.LastWriteTime; Root=($e.FullName -replace 'it-dashboard/package-info[.]json$','')}}}catch{}finally{if($a){$a.Dispose()}}} | Sort-Object Version,Time | Select-Object -Last 1; if(-not $z){Write-Host 'The ZIP file was not found. Put it into your Downloads folder and try again.'; Write-Host 'Die ZIP-Datei wurde nicht gefunden. Leg sie in den Ordner Downloads und versuch es noch einmal.'; exit 1}; Write-Host $z.File -ForegroundColor DarkGray; $t=Join-Path $env:TEMP ('it-dashboard-'+[guid]::NewGuid().ToString('N').Substring(0,8)); [IO.Compression.ZipFile]::ExtractToDirectory($z.File,$t); & (Join-Path (Join-Path $t $z.Root) 'it-dashboard\install.ps1'); $c=$LASTEXITCODE; Remove-Item -LiteralPath $t -Recurse -Force -ErrorAction SilentlyContinue; exit $c"
goto end
:here
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0it-dashboard\install.ps1"
:end
echo.
pause
