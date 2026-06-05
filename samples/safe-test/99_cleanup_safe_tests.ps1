$ErrorActionPreference = "Continue"

$BaseDir = Join-Path $env:TEMP "ANMA_Group05_Test"
$BenignFile = Join-Path $env:TEMP "anma_group05_benign_baseline.txt"
$RegPath = "HKCU:\Software\ANMA_Group05"
$EmailDir = Join-Path $env:TEMP "ANMA_Group05_EmailAttachment"
$UsbDir = Join-Path $env:TEMP "ANMA_Group05_USB_Sim"
$RansomDir = Join-Path $env:TEMP "ANMA_Group05_RansomwareLike"

if (Test-Path $BaseDir) {
    Remove-Item -Path $BaseDir -Recurse -Force
    Write-Host "Removed: $BaseDir"
}

if (Test-Path $BenignFile) {
    Remove-Item -Path $BenignFile -Force
    Write-Host "Removed: $BenignFile"
}

foreach ($Path in @($EmailDir, $UsbDir, $RansomDir)) {
    if (Test-Path $Path) {
        Remove-Item -Path $Path -Recurse -Force
        Write-Host "Removed: $Path"
    }
}

if (Test-Path $RegPath) {
    Remove-Item -Path $RegPath -Recurse -Force
    Write-Host "Removed: $RegPath"
}

Write-Host "Safe test cleanup completed."
