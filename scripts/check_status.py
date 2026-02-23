"""
Check GEM Trading V2 bot status
"""

import sys
from pathlib import Path
from datetime import datetime

project_root = Path(__file__).parent.parent
pid_file = project_root / "bot.pid"
log_file = project_root / "logs" / "trading.log"

def check_status():
    """Check bot status and show recent activity"""
    
    print("=" * 60)
    print("GEM Trading V2 - Status Check")
    print("=" * 60)
    print()
    
    # Check if running
    if not pid_file.exists():
        print("Status: ⭕ NOT RUNNING")
        print()
        print("To start: python scripts/run_background.py")
        return
    
    try:
        with open(pid_file, 'r') as f:
            pid = int(f.read().strip())
        
        # Check if process exists
        try:
            import psutil
            if psutil.pid_exists(pid):
                process = psutil.Process(pid)
                
                print(f"Status: ✅ RUNNING")
                print(f"PID: {pid}")
                print(f"Started: {datetime.fromtimestamp(process.create_time()).strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"CPU: {process.cpu_percent()}%")
                print(f"Memory: {process.memory_info().rss / 1024 / 1024:.1f} MB")
            else:
                print(f"Status: ❌ STOPPED (PID {pid} not found)")
                pid_file.unlink()
        
        except ImportError:
            print(f"Status: ❓ UNKNOWN (PID: {pid})")
            print("Install psutil for detailed status: pip install psutil")
    
    except Exception as e:
        print(f"Status: ❌ ERROR - {e}")
    
    print()
    
    # Show recent logs
    if log_file.exists():
        print("Recent Activity (last 10 lines):")
        print("-" * 60)
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines[-10:]:
                    print(line.rstrip())
        except Exception as e:
            print(f"Error reading logs: {e}")
    else:
        print("No log file found yet")
    
    print()
    print("=" * 60)


if __name__ == "__main__":
    try:
        check_status()
    except KeyboardInterrupt:
        print("\nCancelled.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
