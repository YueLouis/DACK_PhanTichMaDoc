$ErrorActionPreference = "Continue"

$InetSimIp = "192.168.5.10"
$BaseDir = Join-Path $env:TEMP "ANMA_Group05_USB_Sim"
$UsbDir = Join-Path $BaseDir "USB_DRIVE_SIM"
$ShareDir = Join-Path $BaseDir "NetworkShare_SIM"
$QuarantineDir = Join-Path $BaseDir "Quarantine"
$OutFile = Join-Path $BaseDir "usb_worm_scenario.txt"
$TimelineCsv = Join-Path $BaseDir "timeline_usb_worm.csv"
$FeatureCsv = Join-Path $BaseDir "features_usb_worm.csv"
$ManifestCsv = Join-Path $BaseDir "quarantine_manifest.csv"
$RegPath = "HKCU:\Software\ANMA_Group05\USBWormSim"

New-Item -ItemType Directory -Force -Path $UsbDir, $ShareDir, $QuarantineDir | Out-Null

function Add-Log {
    param([string]$Message)
    $Line = "[{0}] {1}" -f (Get-Date -Format o), $Message
    $Line | Out-File -FilePath $OutFile -Append -Encoding UTF8
}

function Add-Timeline {
    param([string]$Phase, [string]$Action, [string]$Detail)
    [pscustomobject]@{
        time = Get-Date -Format o
        phase = $Phase
        action = $Action
        detail = $Detail
    } | Export-Csv -Path $TimelineCsv -Append -NoTypeInformation -Encoding UTF8
}

"ANMA Group05 - Scenario 2 - USB Worm and Lateral Copy Simulation" | Out-File -FilePath $OutFile -Encoding UTF8
"time,phase,action,detail" | Out-File -FilePath $TimelineCsv -Encoding UTF8
"file_name,reason,simulated_action" | Out-File -FilePath $ManifestCsv -Encoding UTF8
Add-Log "Safety boundary: creates a fake USB and fake network shares under %TEMP% only."

$AutorunPath = Join-Path $UsbDir "autorun.inf"
"[Autorun]" | Out-File -FilePath $AutorunPath -Encoding ASCII
"open=BangLuong_2026.xls.exe" | Out-File -FilePath $AutorunPath -Append -Encoding ASCII
"action=Open folder to view files" | Out-File -FilePath $AutorunPath -Append -Encoding ASCII
Set-ItemProperty -Path $AutorunPath -Name Attributes -Value ([System.IO.FileAttributes]::Hidden)
Add-Timeline "initial-access" "autorun-created" $AutorunPath

$SuspiciousNames = @(
    "BangLuong_2026.xls.exe.marker.txt",
    "HopDong.pdf.exe.marker.txt",
    "TaiLieu.scr.marker.txt",
    "setup_update.com.marker.txt",
    "shortcut_report.lnk.marker.txt",
    "SystemVolumeInformation.dat"
)

foreach ($Name in $SuspiciousNames) {
    $Path = Join-Path $UsbDir $Name
    "Harmless marker representing suspicious USB artifact: $Name" | Out-File -FilePath $Path -Encoding UTF8
    Add-Timeline "staging" "usb-artifact-created" $Path
    '"{0}","suspicious extension or social engineering name","quarantine marker only"' -f $Name | Out-File -FilePath $ManifestCsv -Append -Encoding UTF8
}

$ShareNames = @("Finance", "HR", "IT")
$CopiedCount = 0
foreach ($Share in $ShareNames) {
    $TargetShare = Join-Path $ShareDir $Share
    New-Item -ItemType Directory -Force -Path $TargetShare | Out-Null
    foreach ($Name in ($SuspiciousNames | Select-Object -First 3)) {
        $CopyPath = Join-Path $TargetShare ($Name + ".copied.marker.txt")
        "Harmless lateral-copy marker from simulated USB worm." | Out-File -FilePath $CopyPath -Encoding UTF8
        $CopiedCount++
        Add-Timeline "lateral-movement" "copy-to-share" $CopyPath
    }
}

New-Item -Path $RegPath -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "UsbScanTime" -Value (Get-Date -Format o) -PropertyType String -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "DetectedAutorun" -Value "true" -PropertyType String -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "CopiedToShares" -Value $CopiedCount -PropertyType DWord -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "Risk" -Value "high" -PropertyType String -Force | Out-Null
Add-Timeline "defense-evasion" "registry-scan-result" $RegPath

$DnsOk = 0
$HttpOk = 0
try {
    Resolve-DnsName "usb-sync.group05-demo.test" -Server $InetSimIp | Out-String | Out-File -FilePath $OutFile -Append -Encoding UTF8
    $DnsOk = 1
    Add-Timeline "command-and-control" "dns-query" "usb-sync.group05-demo.test"
} catch {
    Add-Log "DNS failed: $($_.Exception.Message)"
}

try {
    Invoke-WebRequest -Uri "http://usb-sync.group05-demo.test/beacon?group=05&source=usb" -Headers @{ "X-ANMA-Group" = "05"; "X-Simulation" = "USBWorm" } -UseBasicParsing -TimeoutSec 10 | Out-String | Out-File -FilePath $OutFile -Append -Encoding UTF8
    $HttpOk = 1
    Add-Timeline "command-and-control" "http-beacon" "usb-sync.group05-demo.test"
} catch {
    Add-Log "HTTP failed: $($_.Exception.Message)"
}

$FeatureRow = [pscustomobject]@{
    scenario = "usb_worm_lateral_copy"
    suspicious_name_count = $SuspiciousNames.Count
    autorun_present = 1
    lnk_artifact_count = 1
    network_share_copy_count = $CopiedCount
    registry_write_count = 4
    dns_query_count = $DnsOk
    http_request_count = $HttpOk
    risk_label = "high"
}
$FeatureRow | Export-Csv -Path $FeatureCsv -NoTypeInformation -Encoding UTF8

Add-Log "Feature CSV: $FeatureCsv"
Add-Log "Timeline CSV: $TimelineCsv"
Write-Host "Heavy USB worm scenario completed safely."
Write-Host "Simulated USB folder: $UsbDir"
Write-Host "Feature CSV: $FeatureCsv"
