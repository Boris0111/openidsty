param(
    [Parameter(Mandatory = $true)]
    [string]$DeploymentDirectory,
    [switch]$Publish
)
$ErrorActionPreference = 'Stop'
$publisherRoot = (Resolve-Path -LiteralPath $DeploymentDirectory).Path
$publisherScript = Join-Path $publisherRoot 'scripts\research_library_publish.py'
$publisherPython = Join-Path $publisherRoot '.venv\Scripts\python.exe'
$publisherHome = Join-Path $publisherRoot 'deployments\home.json'
foreach ($publisherPath in @($publisherScript, $publisherPython, $publisherHome)) {
    if (-not (Test-Path -LiteralPath $publisherPath -PathType Leaf)) {
        throw "Deployment directory is missing $publisherPath"
    }
}
$publisherMarker = Get-Content -LiteralPath $publisherHome -Encoding UTF8 -Raw | ConvertFrom-Json
if ($publisherMarker.path -ne $publisherRoot) { throw 'The recorded deployment directory does not match.' }
$publisherMode = if ($Publish) { 'publish' } else { 'prepare' }
$publisherAction = New-ScheduledTaskAction -Execute $publisherPython -Argument ('"{0}" --mode {1}' -f $publisherScript,$publisherMode) -WorkingDirectory $publisherRoot
$publisherStart = New-ScheduledTaskTrigger -Daily -At '07:30'
$publisherPeriodic = New-ScheduledTaskTrigger -Once -At '07:30' -RepetitionInterval (New-TimeSpan -Minutes 30) -RepetitionDuration (New-TimeSpan -Hours 24)
$publisherStart.Repetition = $publisherPeriodic.Repetition
$publisherSettings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName 'IndustryFlow Research Library' -Action $publisherAction -Trigger $publisherStart -Settings $publisherSettings -Description 'Build and verify the IndustryFlow research library' -Force
