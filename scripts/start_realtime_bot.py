"""
Start GEM Trading V2 Real-Time Bot (Optimized for Scalping)
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.realtime_bot import RealtimeTradingBot


def main():
    """Main entry point"""
    print("=" * 60)
    print("GEM Trading V2 - Real-Time Trading Bot")
    print("Optimized for Scalping & Fast Execution")
    print("=" * 60)
    print()
    
    # Create and start bot
    bot = RealtimeTradingBot()
    
    try:
        bot.start()
    except KeyboardInterrupt:
        print("\nShutdown requested...")
    except Exception as e:
        print(f"\nError: {e}")
    finally:
        print("\nBot stopped.")


if __name__ == "__main__":
    main()
