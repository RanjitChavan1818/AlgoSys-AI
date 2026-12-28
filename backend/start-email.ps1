$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$manage = Join-Path $PSScriptRoot 'manage.py'
foreach ($port in 8000, 8080) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
        throw "Port $port is busy. Stop the existing development servers with Ctrl+C and retry."
    }
}
& $python $manage shell -c "from django.conf import settings; from django.core.mail import get_connection; import sys; (settings.EMAIL_HOST and settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD) or sys.exit('Fill in email and app_password in backend/gmail.ini first.'); mail=get_connection(); mail.open(); mail.close()"
if ($LASTEXITCODE) { throw 'SMTP setup failed. Check the sender and app password.' }
$server = Start-Process -FilePath $python -WorkingDirectory $PSScriptRoot -ArgumentList 'manage.py runserver 127.0.0.1:8000 --noreload' -WindowStyle Hidden -PassThru
try {
    for ($i = 0; $i -lt 30; $i++) {
        if ($server.HasExited) { throw 'Django failed to start.' }
        if (Get-NetTCPConnection -LocalPort 8000 -OwningProcess $server.Id -State Listen -ErrorAction SilentlyContinue) { break }
        Start-Sleep -Milliseconds 300
    }
    if ($i -eq 30) { throw 'Timed out waiting for Django.' }
    & (Join-Path $PSScriptRoot 'start.ps1')
} finally {
    if (!$server.HasExited) { $server.Kill() }
}


