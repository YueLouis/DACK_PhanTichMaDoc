$ErrorActionPreference = "Continue"

$InetSimIp = "192.168.5.10"
$OutDir = Join-Path $env:TEMP "ANMA_Group05_Test"
$OutFile = Join-Path $OutDir "network_to_inetsim.txt"

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

"ANMA Group05 network simulation" | Out-File -FilePath $OutFile -Encoding UTF8
"Timestamp: $(Get-Date -Format o)" | Out-File -FilePath $OutFile -Append -Encoding UTF8

try {
    "DNS test:" | Out-File -FilePath $OutFile -Append -Encoding UTF8
    Resolve-DnsName "group05-demo.test" -Server $InetSimIp | Out-String | Out-File -FilePath $OutFile -Append -Encoding UTF8
} catch {
    "DNS test failed: $($_.Exception.Message)" | Out-File -FilePath $OutFile -Append -Encoding UTF8
}

try {
    "HTTP test:" | Out-File -FilePath $OutFile -Append -Encoding UTF8
    Invoke-WebRequest -Uri "http://group05-demo.test/network-demo.txt" -UseBasicParsing -TimeoutSec 10 | Out-String | Out-File -FilePath $OutFile -Append -Encoding UTF8
} catch {
    "HTTP test failed: $($_.Exception.Message)" | Out-File -FilePath $OutFile -Append -Encoding UTF8
}

try {
    "Direct HTTP test:" | Out-File -FilePath $OutFile -Append -Encoding UTF8
    Invoke-WebRequest -Uri "http://$InetSimIp/direct-demo.txt" -UseBasicParsing -TimeoutSec 10 | Out-String | Out-File -FilePath $OutFile -Append -Encoding UTF8
} catch {
    "Direct HTTP test failed: $($_.Exception.Message)" | Out-File -FilePath $OutFile -Append -Encoding UTF8
}

Write-Host "Network simulation completed. Output: $OutFile"
