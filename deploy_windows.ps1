# GEM Trading V2 - Windows Deployment Script
# This script sets up and runs the bot as a background process on Windows

param(
    [switch]$Install,
    [switch]$Start,
    [switch]$Stop,
    [switch]$Status,
    [switch]$Logs
)

$BotName = "GemTradingV2"
$BotPath = $PSScriptRoot
$VenvPath = Join-Path $BotPath "venv"
$PythonExe = Join-Path $VenvPath "Scripts\python.exe"
$LogFile = Join-Path $BotPath "logs\trading.log"
$PidFile = Join-Path $BotPath "bot.pid"

function Write-ColorOutput($ForegroundColor) {
    $fc = $host.UI.RawUI.ForegroundColor
    $host.UI.RawUI.ForegroundColor = $ForegroundColor
    if ($args) {
        Write-Output $args
    }
    $host.UI.RawUI.ForegroundColor = $fc
}

function Install-Bot {
    Write-ColorOutput Green "Installing GEM Trading V2..."
    
    # Check if Python is installed
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
        Write-ColorOutput Red "Python is not installed. Please install Python 3.10+ first."
        exit 1
    }
    
    # Create virtual environment
    Write-ColorOutput Yellow "Creating virtual environment..."
    python -m venv $VenvPath
    
    # Activate and install dependencies
    Write-ColorOutput Yellow "Installing dependencies..."
    & $PythonExe -m pip install --upgrade pip
    & $PythonExe -m pip install -r requirements.txt
    
    # Create .env if not exists
    if (-not (Test-Path ".env")) {
        Write-ColorOutput Yellow "Creating .env file..."
        Copy-Item ".env.example" ".env"
        Write-ColorOutput Yellow "Please edit .env with your MT5 credentials"
    }
    
    # Create directories
    New-Item -ItemType Directory -Force -Path "logs" | Out-Null
    New-Item -ItemType Directory -Force -Path "data/cache" | Out-Null
    New-Item -ItemType Directory -Force -Path "data/models" | Out-Null
    New-Item -ItemType Directory -Force -Path "data/training" | Out-Null
    
    Write-ColorOutput Green "Installation complete!"
    Write-ColorOutput Yellow "Next steps:"
    Write-ColorOutput Yellow "1. Edit .env with your MT5 credentials"
    Write-ColorOutput Yellow "2. Run: .\deploy_windows.ps1 -Start"
}

function Start-Bot {
    Write-ColorOutput Green "Starting GEM Trading V2..."
    
    # Check if already running
    if (Test-Path $PidFile) {
        $pid = Get-Content $PidFile
        if (Get-Process -Id $pid -ErrorAction SilentlyContinue) {
            Write-ColorOutput Yellow "Bot is already running (PID: $pid)"
            return
        }
    }
    
    # Check if venv exists
    if (-not (Test-Path $PythonExe)) {
        Write-ColorOutput Red "Virtual environment not found. Run with -Install first."
        exit 1
    }
    
    # Start bot as background job
    Write-ColorOutput Yellow "Starting bot in background..."
    
    $job = Start-Job -ScriptBlock {
        param($pythonExe, $botPath)
        Set-Location $botPath
        & $pythonExe scripts/start_bot.py
    } -ArgumentList $PythonExe, $BotPath
    
    # Save PID
    $job.Id | Out-File $PidFile
    
    Start-Sleep -Seconds 2
    
    if ($job.State -eq "Running") {
        Write-ColorOutput Green "Bot started successfully! (Job ID: $($job.Id))"
        Write-ColorOutput Yellow "View logs: .\deploy_windows.ps1 -Logs"
        Write-ColorOutput Yellow "Check status: .\deploy_windows.ps1 -Status"
    } else {
        Write-ColorOutput Red "Failed to start bot. Check logs for errors."
        Remove-Item $PidFile -ErrorAction SilentlyContinue
    }
}

function Stop-Bot {
    Write-ColorOutput Yellow "Stopping GEM Trading V2..."
    
    if (-not (Test-Path $PidFile)) {
        Write-ColorOutput Yellow "Bot is not running (no PID file found)"
        return
    }
    
    $jobId = Get-Content $PidFile
    $job = Get-Job -Id $jobId -ErrorAction SilentlyContinue
    
    if ($job) {
        Stop-Job -Id $jobId
        Remove-Job -Id $jobId -Force
        Write-ColorOutput Green "Bot stopped successfully"
    } else {
        Write-ColorOutput Yellow "Bot job not found (may have already stopped)"
    }
    
    Remove-Item $PidFile -ErrorAction SilentlyContinue
}

function Get-BotStatus {
    Write-ColorOutput Cyan "=== GEM Trading V2 Status ==="
    
    if (Test-Path $PidFile) {
        $jobId = Get-Content $PidFile
        $job = Get-Job -Id $jobId -ErrorAction SilentlyContinue
        
        if ($job) {
            Write-ColorOutput Green "Status: RUNNING"
            Write-ColorOutput Yellow "Job ID: $jobId"
            Write-ColorOutput Yellow "State: $($job.State)"
            
            # Show recent log entries
            if (Test-Path $LogFile) {
                Write-ColorOutput Cyan "`nRecent logs:"
                Get-Content $LogFile -Tail 5
            }
        } else {
            Write-ColorOutput Red "Status: STOPPED (job not found)"
            Remove-Item $PidFile -ErrorAction SilentlyContinue
        }
    } else {
        Write-ColorOutput Yellow "Status: NOT RUNNING"
    }
    
    Write-ColorOutput Cyan "=========================="
}

function Show-Logs {
    if (-not (Test-Path $LogFile)) {
        Write-ColorOutput Yellow "No log file found yet"
        return
    }
    
    Write-ColorOutput Cyan "=== Recent Logs (last 20 lines) ==="
    Get-Content $LogFile -Tail 20
    Write-ColorOutput Cyan "`nPress Ctrl+C to stop tailing..."
    Get-Content $LogFile -Wait -Tail 0
}

# Main script logic
if ($Install) {
    Install-Bot
}
elseif ($Start) {
    Start-Bot
}
elseif ($Stop) {
    Stop-Bot
}
elseif ($Status) {
    Get-BotStatus
}
elseif ($Logs) {
    Show-Logs
}
else {
    Write-ColorOutput Cyan "GEM Trading V2 - Deployment Script"
    Write-ColorOutput Cyan "=================================="
    Write-ColorOutput Yellow "Usage:"
    Write-ColorOutput White "  .\deploy_windows.ps1 -Install   # Install dependencies"
    Write-ColorOutput White "  .\deploy_windows.ps1 -Start     # Start bot in background"
    Write-ColorOutput White "  .\deploy_windows.ps1 -Stop      # Stop bot"
    Write-ColorOutput White "  .\deploy_windows.ps1 -Status    # Check bot status"
    Write-ColorOutput White "  .\deploy_windows.ps1 -Logs      # View logs (live tail)"
}
