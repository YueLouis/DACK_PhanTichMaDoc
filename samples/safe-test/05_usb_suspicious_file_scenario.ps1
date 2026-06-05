$ErrorActionPreference = "Continue"

$BaseDir = Join-Path $env:TEMP "ANMA_Group05_USB_Sim"
$UsbDir = Join-Path $BaseDir "USB_DRIVE_SIM"
$OutFile = Join-Path $BaseDir "usb_suspicious_file_scenario.txt"
$RegPath = "HKCU:\Software\ANMA_Group05\USBScenario"

New-Item -ItemType Directory -Force -Path $UsbDir | Out-Null

"ANMA Group05 - USB Suspicious File Scenario" | Out-File -FilePath $OutFile -Encoding UTF8
"Timestamp: $(Get-Date -Format o)" | Out-File -FilePath $OutFile -Append -Encoding UTF8

"[Autorun]" | Out-File -FilePath (Join-Path $UsbDir "autorun.inf") -Encoding ASCII
"open=BaoCao.exe" | Out-File -FilePath (Join-Path $UsbDir "autorun.inf") -Append -Encoding ASCII

"This is not an executable. It is a harmless marker for USB scenario." | Out-File -FilePath (Join-Path $UsbDir "BaoCao.exe.marker.txt") -Encoding UTF8
"Suspicious file names simulated: BaoCao.exe, HopDong.pdf.exe, TaiLieu.scr" | Out-File -FilePath $OutFile -Append -Encoding UTF8

New-Item -Path $RegPath -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "UsbScanTime" -Value (Get-Date -Format o) -PropertyType String -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "DetectedAutorun" -Value "true" -PropertyType String -Force | Out-Null

Write-Host "USB suspicious file scenario completed."
Write-Host "Simulated USB folder: $UsbDir"
Write-Host "Output: $OutFile"
