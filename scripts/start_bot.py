"""
Start GEM Trading V2 Bot
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.trading_bot import TradingBot


def main():
    """Main entry point"""
    print("=" * 60)
    print("GEM Trading V2 - Advanced ML Trading Bot")
    print("=" * 60)
    print()
    
    # Create and start bot
    bot = TradingBot()
    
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
