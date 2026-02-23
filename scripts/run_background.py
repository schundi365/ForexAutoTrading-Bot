"""
Run GEM Trading V2 bot in background
Works on Windows without Docker
"""

import sys
import os
import subprocess
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def run_bot_background():
    """Run bot as detached process"""
    
    print("=" * 60)
    print("GEM Trading V2 - Background Runner")
    print("=" * 60)
    print()
    
    # Check if already running
    pid_file = project_root / "bot.pid"
    if pid_file.exists():
        try:
            with open(pid_file, 'r') as f:
                old_pid = int(f.read().strip())
            
            # Check if process is still running
            import psutil
            if psutil.pid_exists(old_pid):
                print(f"⚠️  Bot is already running (PID: {old_pid})")
                print(f"   To stop: python scripts/stop_bot.py")
                return
            else:
                print(f"Cleaning up stale PID file...")
                pid_file.unlink()
        except:
            pass
    
    # Prepare command
    bot_script = project_root / "scripts" / "start_bot.py"
    log_file = project_root / "logs" / "trading.log"
    
    # Ensure log directory exists
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    print("Starting bot in background...")
    print(f"Log file: {log_file}")
    print()
    
    # Start process
    if sys.platform == "win32":
        # Windows: Use CREATE_NEW_PROCESS_GROUP to detach
        DETACHED_PROCESS = 0x00000008
        process = subprocess.Popen(
            [sys.executable, str(bot_script)],
            stdout=open(log_file, 'a'),
            stderr=subprocess.STDOUT,
            creationflags=DETACHED_PROCESS,
            cwd=str(project_root)
        )
    else:
        # Linux/Mac: Use nohup-like approach
        process = subprocess.Popen(
            [sys.executable, str(bot_script)],
            stdout=open(log_file, 'a'),
            stderr=subprocess.STDOUT,
            start_new_session=True,
            cwd=str(project_root)
        )
    
    # Save PID
    with open(pid_file, 'w') as f:
        f.write(str(process.pid))
    
    # Wait a moment to check if it started
    time.sleep(2)
    
    try:
        import psutil
        if psutil.pid_exists(process.pid):
            print(f"✅ Bot started successfully!")
            print(f"   PID: {process.pid}")
            print(f"   Log: {log_file}")
            print()
            print("Commands:")
            print(f"   View logs:  tail -f {log_file}")
            print(f"   Stop bot:   python scripts/stop_bot.py")
            print(f"   Check status: python scripts/check_status.py")
        else:
            print("❌ Bot failed to start. Check logs for errors.")
    except ImportError:
        print(f"✅ Bot started (PID: {process.pid})")
        print(f"   Install psutil for better status checking: pip install psutil")


if __name__ == "__main__":
    try:
        run_bot_background()
    except KeyboardInterrupt:
        print("\nCancelled.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
