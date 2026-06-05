$ErrorActionPreference = "Continue"

$InetSimIp = "192.168.5.10"
$BaseDir = Join-Path $env:TEMP "ANMA_Group05_EmailAttachment"
$OutFile = Join-Path $BaseDir "email_attachment_scenario.txt"

New-Item -ItemType Directory -Force -Path $BaseDir | Out-Null

"ANMA Group05 - Email Attachment Scenario" | Out-File -FilePath $OutFile -Encoding UTF8
"Timestamp: $(Get-Date -Format o)" | Out-File -FilePath $OutFile -Append -Encoding UTF8
"Simulated attachment name: Invoice_2026.pdf.exe" | Out-File -FilePath $OutFile -Append -Encoding UTF8

try {
    Resolve-DnsName "invoice-update.group05-demo.test" -Server $InetSimIp | Out-String | Out-File -FilePath $OutFile -Append -Encoding UTF8
} catch {
    "DNS failed: $($_.Exception.Message)" | Out-File -FilePath $OutFile -Append -Encoding UTF8
}

try {
    Invoke-WebRequest -Uri "http://invoice-update.group05-demo.test/checkin" -UseBasicParsing -TimeoutSec 10 | Out-String | Out-File -FilePath $OutFile -Append -Encoding UTF8
} catch {
    "HTTP failed: $($_.Exception.Message)" | Out-File -FilePath $OutFile -Append -Encoding UTF8
}

$Child = Start-Process -FilePath "$env:SystemRoot\System32\cmd.exe" -ArgumentList "/c echo Email attachment scenario child process" -PassThru -WindowStyle Hidden
$Child.WaitForExit()

Write-Host "Email attachment scenario completed. Output: $OutFile"
