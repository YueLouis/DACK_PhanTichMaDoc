$ErrorActionPreference = "Continue"

$BaseDir = Join-Path $env:TEMP "ANMA_Group05_RansomwareLike"
$DocDir = Join-Path $BaseDir "VictimFiles_SIM"
$OutFile = Join-Path $BaseDir "ransomware_wiper_impact.txt"
$TimelineCsv = Join-Path $BaseDir "timeline_ransomware_wiper.csv"
$HashCsv = Join-Path $BaseDir "hash_before_after.csv"
$FeatureCsv = Join-Path $BaseDir "features_ransomware_wiper.csv"
$RegPath = "HKCU:\Software\ANMA_Group05\RansomwareLike"

New-Item -ItemType Directory -Force -Path $DocDir | Out-Null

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

"ANMA Group05 - Scenario 3 - Ransomware Wiper Impact Simulation" | Out-File -FilePath $OutFile -Encoding UTF8
"time,phase,action,detail" | Out-File -FilePath $TimelineCsv -Encoding UTF8
"file,before_sha256,after_sha256,new_name" | Out-File -FilePath $HashCsv -Encoding UTF8
Add-Log "Safety boundary: only dummy files created by this script under %TEMP% are modified."

$Folders = @("Finance", "HR", "Engineering")
$CreatedFiles = @()
foreach ($Folder in $Folders) {
    $TargetDir = Join-Path $DocDir $Folder
    New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
    for ($i = 1; $i -le 30; $i++) {
        $File = Join-Path $TargetDir ("document_{0}_{1:D2}.txt" -f $Folder, $i)
        @(
            "Group05 dummy business document"
            "Folder: $Folder"
            "Document number: $i"
            "This is safe data created for ransomware impact simulation."
        ) | Out-File -FilePath $File -Encoding UTF8
        $CreatedFiles += $File
        Add-Timeline "preparation" "dummy-file-created" $File
    }
}

$OverwriteCount = 0
$RenameCount = 0
foreach ($File in $CreatedFiles) {
    $BeforeHash = (Get-FileHash -Algorithm SHA256 -Path $File).Hash
    $LockedBody = @(
        "LOCKED_DEMO_GROUP05"
        "Original file: $File"
        "Original SHA256: $BeforeHash"
        "No real user data was touched."
    )
    $LockedBody | Out-File -FilePath $File -Encoding UTF8
    $AfterHash = (Get-FileHash -Algorithm SHA256 -Path $File).Hash
    $NewName = (Split-Path $File -Leaf) + ".locked.demo"
    Rename-Item -Path $File -NewName $NewName
    $RenameCount++
    $OverwriteCount++
    $NewPath = Join-Path (Split-Path $File -Parent) $NewName
    '"{0}","{1}","{2}","{3}"' -f $File, $BeforeHash, $AfterHash, $NewPath | Out-File -FilePath $HashCsv -Append -Encoding UTF8
    Add-Timeline "impact" "overwrite-and-rename" $NewPath
}

$Note = Join-Path $DocDir "README_RESTORE_FILES_DEMO.txt"
@(
    "GROUP05 RANSOMWARE IMPACT SIMULATION"
    "This is a harmless note for malware analytics class."
    "Only dummy files under %TEMP% were overwritten and renamed."
    "No real files were encrypted."
) | Out-File -FilePath $Note -Encoding UTF8
Add-Timeline "impact" "ransom-note-created" $Note

$ShadowMarker = Join-Path $BaseDir "shadow_copy_delete_attempted.marker.txt"
$BackupMarker = Join-Path $BaseDir "backup_catalog_removed.marker.txt"
"Marker only. No vssadmin or destructive command was executed." | Out-File -FilePath $ShadowMarker -Encoding UTF8
"Marker only. No backup catalog was touched." | Out-File -FilePath $BackupMarker -Encoding UTF8
Add-Timeline "impact" "shadow-copy-delete-marker" $ShadowMarker
Add-Timeline "impact" "backup-delete-marker" $BackupMarker

New-Item -Path $RegPath -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "CreatedFileCount" -Value $CreatedFiles.Count -PropertyType DWord -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "OverwrittenFileCount" -Value $OverwriteCount -PropertyType DWord -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "RenamedFileCount" -Value $RenameCount -PropertyType DWord -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "Scenario" -Value "SafeRansomwareWiperImpact" -PropertyType String -Force | Out-Null
New-ItemProperty -Path $RegPath -Name "SafetyBoundary" -Value $BaseDir -PropertyType String -Force | Out-Null
Add-Timeline "impact" "registry-impact-summary" $RegPath

$FeatureRow = [pscustomobject]@{
    scenario = "ransomware_wiper_impact"
    file_create_count = $CreatedFiles.Count
    file_overwrite_count = $OverwriteCount
    file_rename_count = $RenameCount
    note_file_created = 1
    destructive_command_marker_count = 2
    registry_write_count = 5
    impacted_directory_count = $Folders.Count
    risk_label = "critical"
}
$FeatureRow | Export-Csv -Path $FeatureCsv -NoTypeInformation -Encoding UTF8

Add-Log "Hash report: $HashCsv"
Add-Log "Feature CSV: $FeatureCsv"
Add-Log "Timeline CSV: $TimelineCsv"
Write-Host "Heavy ransomware/wiper impact scenario completed safely."
Write-Host "Dummy victim folder: $DocDir"
Write-Host "Feature CSV: $FeatureCsv"
