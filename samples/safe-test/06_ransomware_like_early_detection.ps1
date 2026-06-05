$ErrorActionPreference = "Continue"

$BaseDir = Join-Path $env:TEMP "ANMA_Group05_RansomwareLike"
$DocDir = Join-Path $BaseDir "Documents"
$OutFile = Join-Path $BaseDir "ransomware_like_early_detection.txt"
$RegPath = "HKCU:\Software\ANMA_Group05\RansomwareLike"

New-Item -ItemType Directory -Force -Path $DocDir | Out-Null

"ANMA Group05 - Ransomware-like Early Detection Scenario" | Out-File -FilePath $OutFile -Encoding UTF8
"Timestamp: $(Get-Date -Format o)" | Out-File -FilePath $OutFile -Append -Encoding UTF8
"Safety note: only dummy files under %TEMP% are touched." | Out-File -FilePath $OutFile -Append -Encoding UTF8

for ($i = 1; $i -le 20; $i++) {
    $File = Join-Path $DocDir ("document_{0:D2}.txt" -f $i)
    "Dummy document $i for safe ransomware-like simulation." | Out-File -FilePath $File -Encoding UTF8
}

Get-ChildItem -Path $DocDir -Filter "*.txt" | ForEach-Object {
    Rename-Item -Path $_.FullName -NewName ($_.Name + ".locked.demo")
}

$Note = Join-Path $DocDir "README_RESTORE_FILES_DEMO.txt"
"This is a harmless demo note for malware analytics class." | Out-File -FilePath $Note -Encoding UTF8
"No real files were encrypted." | Out-File -FilePath $Note -Append -Encoding UTF8

New-Item -Path $RegPath -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "RenamedFileCount" -Value 20 -PropertyType DWord -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "Scenario" -Value "SafeRansomwareLike" -PropertyType String -Force | Out-Null

Write-Host "Ransomware-like scenario completed safely."
Write-Host "Dummy files folder: $DocDir"
Write-Host "Output: $OutFile"
