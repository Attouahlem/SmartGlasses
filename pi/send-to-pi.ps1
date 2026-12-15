# Copies the glasses code to the Raspberry Pi and runs the one-time setup.
# Usage (PowerShell, in this folder):   .\send-to-pi.ps1 192.168.43.50
param([Parameter(Mandatory = $true)][string]$PiIp, [string]$User = "pi")
$ErrorActionPreference = "Stop"
$files = "glasses.py", "requirements.txt", "glasses.service", "setup.sh", "enable-dht-driver.sh", "WIRING.md", "WIRING-TRIAL.md"
ssh "$User@$PiIp" "mkdir -p ~/glasses"
scp ($files | ForEach-Object { Join-Path $PSScriptRoot $_ }) "${User}@${PiIp}:~/glasses/"
ssh -t "$User@$PiIp" "bash ~/glasses/setup.sh"
