$ErrorActionPreference = "Continue"

$Paths = @(
    (Join-Path $env:TEMP "ANMA_Group05_Test"),
    (Join-Path $env:TEMP "ANMA_Group05_EmailAttachment"),
    (Join-Path $env:TEMP "ANMA_Group05_USB_Sim"),
    (Join-Path $env:TEMP "ANMA_Group05_RansomwareLike"),
    (Join-Path $env:TEMP "anma_group05_benign_baseline.txt")
)

foreach ($Path in $Paths) {
    if (Test-Path $Path) {
        Remove-Item -Path $Path -Recurse -Force -ErrorAction SilentlyContinue
        Write-Host "Removed $Path"
    }
}

$RegPaths = @(
    "HKCU:\Software\ANMA_Group05\SafeTest",
    "HKCU:\Software\ANMA_Group05\EmailDropper",
    "HKCU:\Software\ANMA_Group05\USBScenario",
    "HKCU:\Software\ANMA_Group05\USBWormSim",
    "HKCU:\Software\ANMA_Group05\RansomwareLike"
)

foreach ($RegPath in $RegPaths) {
    if (Test-Path $RegPath) {
        Remove-Item -Path $RegPath -Recurse -Force -ErrorAction SilentlyContinue
        Write-Host "Removed $RegPath"
    }
}

$RunPath = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run"
if (Get-ItemProperty -Path $RunPath -Name "Group05InvoiceUpdater" -ErrorAction SilentlyContinue) {
    Remove-ItemProperty -Path $RunPath -Name "Group05InvoiceUpdater" -Force -ErrorAction SilentlyContinue
    Write-Host "Removed HKCU Run value Group05InvoiceUpdater"
}

$ParentReg = "HKCU:\Software\ANMA_Group05"
if (Test-Path $ParentReg) {
    $Children = Get-ChildItem $ParentReg -ErrorAction SilentlyContinue
    if (-not $Children) {
        Remove-Item -Path $ParentReg -Force -ErrorAction SilentlyContinue
        Write-Host "Removed $ParentReg"
    }
}

Write-Host "Safe heavy scenario cleanup completed."
