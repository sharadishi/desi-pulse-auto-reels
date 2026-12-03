# setup_windows_scheduler.ps1
# Registers Windows Scheduled Task triggers at 12:00 PM, 3:00 PM, 6:00 PM, and 9:00 PM daily
# rotating across GTA 6, Psychology & Facts/News, Hindi Comedy, and Live Stream Gaming clips.

$TaskName = "GTA6_Reels_AutoCurator"
$BatPath = "C:\Users\Sharad\automation\run_daily_curator.bat"

Write-Host "Updating Windows Scheduled Task: $TaskName (12 PM, 3 PM, 6 PM, 9 PM)..."

$Action = New-ScheduledTaskAction -Execute $BatPath -WorkingDirectory "C:\Users\Sharad\automation"
$Triggers = @(
    (New-ScheduledTaskTrigger -Daily -At "12:00PM"),
    (New-ScheduledTaskTrigger -Daily -At "3:00PM"),
    (New-ScheduledTaskTrigger -Daily -At "6:00PM"),
    (New-ScheduledTaskTrigger -Daily -At "9:00PM")
)
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

try {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Triggers -Settings $Settings -Description "Mixed Viral Reels Auto-Curator & Live Publisher (GTA6, Psychology/Facts, Hindi Comedy, Live Streams)"
    Write-Host "[SUCCESS] Task '$TaskName' updated for 12:00 PM, 3:00 PM, 6:00 PM, and 9:00 PM daily!" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Could not register task: $_" -ForegroundColor Red
}
