"""
Stop GEM Trading V2 bot running in background
"""

import sys
import os
from pathlib import Path

project_root = Path(__file__).parent.parent
pid_file = project_root / "bot.pid"

def stop_bot():
    """Stop background bot process"""
    
    print("=" * 60)
    print("GEM Trading V2 - Stop Bot")
    print("=" * 60)
    print()
    
    if not pid_file.exists():
        print("⚠️  Bot is not running (no PID file found)")
        return
    
    try:
        with open(pid_file, 'r') as f:
            pid = int(f.read().strip())
        
        print(f"Found bot process (PID: {pid})")
        
        # Try to kill process
        try:
            import psutil
            process = psutil.Process(pid)
            process.terminate()
            
            # Wait for graceful shutdown
            try:
                process.wait(timeout=10)
                print("✅ Bot stopped gracefully")
            except psutil.TimeoutExpired:
                print("⚠️  Bot didn't stop gracefully, forcing...")
                process.kill()
                print("✅ Bot stopped (forced)")
        
        except ImportError:
            # Fallback without psutil
            if sys.platform == "win32":
                os.system(f"taskkill /PID {pid} /F")
            else:
                os.system(f"kill {pid}")
            print("✅ Bot stopped")
        
        # Remove PID file
        pid_file.unlink()
        
    except Exception as e:
        print(f"❌ Error stopping bot: {e}")
        print(f"   You may need to stop it manually (PID: {pid})")


if __name__ == "__main__":
    try:
        stop_bot()
    except KeyboardInterrupt:
        print("\nCancelled.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
