# Encyclopedia of Compartmental ODE Models - Shell completion installer (PowerShell)
#
# Adds tab-completion for the `encyclopedia` CLI to your PowerShell profile.
#
# Usage (one-liner):
#   powershell -ExecutionPolicy Bypass -File src\cli\completion\install.ps1
#   .\src\cli\completion\install.ps1
#

$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$repoRoot  = Resolve-Path (Join-Path $scriptDir '..\..')
$completionDir = Join-Path $repoRoot 'src/cli/completion'
$completionFile = Join-Path $completionDir 'encyclopedia-completion.ps1'

$profilePath = $PROFILE

if (-not $profilePath) {
    Write-Warning 'PowerShell profile path could not be determined.'
    Write-Host "Manually dot-source the completion file in your profile:"
    Write-Host "  . $completionFile"
    exit 0
}

# Ensure the profile directory exists
$profileDir = Split-Path -Parent $profilePath
if (-not (Test-Path $profileDir)) {
    New-Item -ItemType Directory -Path $profileDir -Force | Out-Null
}

# Create the profile file if it doesn't exist
if (-not (Test-Path $profilePath)) {
    New-Item -ItemType File -Path $profilePath -Force | Out-Null
}

$dotSourceLine = ". $completionFile"
$commentLine   = '# Encyclopedia CLI completion'

# Check if already configured
$alreadyConfigured = $false
if (Test-Path $profilePath) {
    $content = Get-Content $profilePath -Raw
    if ($content -like "*encyclopedia-completion.ps1*") {
        $alreadyConfigured = $true
    }
}

if ($alreadyConfigured) {
    Write-Host "PowerShell completion already configured in $profilePath"
}
else {
    # Append the completion source line
    Add-Content -Path $profilePath -Value ""
    Add-Content -Path $profilePath -Value $commentLine
    Add-Content -Path $profilePath -Value $dotSourceLine

    Write-Host "PowerShell completion installed in $profilePath"
    Write-Host "Reload your profile or run: . $profilePath"
}
