$ErrorActionPreference = "Continue"

$BaseDir = Join-Path $env:TEMP "ANMA_Group05_Test"
$DropFile = Join-Path $BaseDir "file_registry_activity.txt"
$RegPath = "HKCU:\Software\ANMA_Group05\SafeTest"

New-Item -ItemType Directory -Force -Path $BaseDir | Out-Null

"ANMA Group05 file and registry simulation" | Out-File -FilePath $DropFile -Encoding UTF8
"Timestamp: $(Get-Date -Format o)" | Out-File -FilePath $DropFile -Append -Encoding UTF8
"This is a harmless file created for malware analytics lab logging." | Out-File -FilePath $DropFile -Append -Encoding UTF8

New-Item -Path $RegPath -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "LastRun" -Value (Get-Date -Format o) -PropertyType String -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "DemoMode" -Value "SafeSimulation" -PropertyType String -Force | Out-Null

$Child = Start-Process -FilePath "$env:SystemRoot\System32\cmd.exe" -ArgumentList "/c echo ANMA Group05 child process test" -PassThru -WindowStyle Hidden
$Child.WaitForExit()

Write-Host "File/registry simulation completed."
Write-Host "Created file: $DropFile"
Write-Host "Created registry path: $RegPath"
