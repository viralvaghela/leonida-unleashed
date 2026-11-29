# Leonida Unleashed installer (Windows). Right-click > Run with PowerShell.
#   .\install.ps1                      install
#   .\install.ps1 -Uninstall           remove the mod from the game folder (do this before GTA Online)
#   .\install.ps1 -GameDir "D:\Games\Grand Theft Auto V Enhanced"
param([switch]$Uninstall, [string]$GameDir = "")

$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) {
    $argList = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    if ($Uninstall) { $argList += " -Uninstall" }
    if ($GameDir) { $argList += " -GameDir `"$GameDir`"" }
    Start-Process powershell -Verb RunAs -Wait -ArgumentList $argList
    exit
}
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

if (-not $GameDir) {
    foreach ($c in @("C:\Program Files\Rockstar Games\Grand Theft Auto V Enhanced",
                     "C:\Program Files (x86)\Steam\steamapps\common\Grand Theft Auto V Enhanced",
                     "C:\Program Files\Epic Games\GTAVEnhanced")) { if (Test-Path "$c\GTA5_Enhanced.exe") { $GameDir = $c; break } }
}
if (-not $GameDir -or -not (Test-Path "$GameDir\GTA5_Enhanced.exe")) {
    Write-Host "Couldn't find GTA V Enhanced. Run again with -GameDir `"<your game folder>`"" -ForegroundColor Red; Start-Sleep 6; exit 1
}
if (Get-Process -Name GTA5_Enhanced -ErrorAction SilentlyContinue) { Write-Host "Close GTA V first." -ForegroundColor Red; Start-Sleep 5; exit 1 }

$docs = [Environment]::GetFolderPath("MyDocuments")
$modDir = Join-Path $docs "GTAV_StoryTrainer"
try {
    if ($Uninstall) {
        foreach ($f in "StoryTrainerLoader.asi", "args.txt") { if (Test-Path "$GameDir\$f") { Remove-Item "$GameDir\$f" } }
        Write-Host "Removed the mod from $GameDir." -ForegroundColor Green
        Write-Host "Before GTA Online also remove ScriptHookV.dll and dinput8.dll and turn BattlEye back on." -ForegroundColor Yellow
    } else {
        if (-not (Test-Path "$GameDir\ScriptHookV.dll") -or -not (Test-Path "$GameDir\dinput8.dll")) {
            Write-Host "ScriptHookV isn't installed yet. Get it from http://www.dev-c.com/gtav/scripthookv/ and copy" -ForegroundColor Yellow
            Write-Host "ScriptHookV.dll and dinput8.dll (and xinput1_4.dll if included) into $GameDir, then run this again." -ForegroundColor Yellow
            Start-Sleep 8; exit 1
        }
        Copy-Item "$root\game\StoryTrainerLoader.asi" $GameDir -Force
        if (-not (Test-Path "$GameDir\args.txt")) { Copy-Item "$root\game\args.txt" $GameDir }
        New-Item -ItemType Directory -Force -Path $modDir | Out-Null
        Copy-Item "$root\GTAV_StoryTrainer\*" $modDir -Recurse -Force
        Write-Host "Installed. Game folder: $GameDir" -ForegroundColor Green
        Write-Host "Mod folder: $modDir" -ForegroundColor Green
        Write-Host "Start Story Mode and press F4." -ForegroundColor Green
    }
} catch { Write-Host "Failed: $($_.Exception.Message)" -ForegroundColor Red }
Start-Sleep 4
