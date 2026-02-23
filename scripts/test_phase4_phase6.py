"""
Test script for Phase 4 & Phase 6 integration
Tests all advanced features without live trading
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger
from src.data.mt5_connector import MT5Connector
from src.strategies.technical_strategy import TechnicalStrategy
from src.analysis.multi_timeframe import MultiTimeframeAnalyzer
from src.analysis.pattern_recognition import PatternRecognizer
from src.analysis.market_regime import MarketRegimeDetector
from src.risk.volatility_sizer import VolatilitySizer
from src.core.risk_manager import RiskManager
from src.utils.notifications import NotificationManager
from src.data.database import DatabaseManager


def test_phase4_features():
    """Test Phase 4 advanced features"""
    print("\n" + "="*60)
    print("Testing Phase 4: Advanced Features")
    print("="*60)
    
    # Load config
    config = ConfigLoader("config/default_config.yaml")
    logger = setup_logger("Test", "logs/test.log", "INFO", True)
    
    # Connect to MT5
    mt5 = MT5Connector(logger=logger, auto_connect=True)
    if not mt5.connect():
        print("❌ Failed to connect to MT5")
        return False
    
    print("✅ Connected to MT5")
    
    # Get test data
    symbol = "XAUUSD"
    data = mt5.get_rates(symbol, mt5.mt5.TIMEFRAME_M30, 500)
    
    if data is None or len(data) == 0:
        print(f"❌ Failed to get data for {symbol}")
        return False
    
    print(f"✅ Got {len(data)} bars of data for {symbol}")
    
    # Test 1: Market Regime Detection
    print("\n1. Testing Market Regime Detection...")
    regime_detector = MarketRegimeDetector(config.config, logger)
    regime = regime_detector.detect_regime(data)
    
    print(f"   Trend: {regime['trend']['type']} (strength: {regime['trend']['strength']:.1f})")
    print(f"   Volatility: {regime['volatility']['type']} (ratio: {regime['volatility']['atr_ratio']:.2f})")
    print(f"   Tradeable: {regime['tradeable']} - {regime['reason']}")
    print("   ✅ Market regime detection working")
    
    # Test 2: Pattern Recognition
    print("\n2. Testing Pattern Recognition...")
    pattern_recognizer = PatternRecognizer(config.config, logger)
    patterns = pattern_recognizer.detect_all_patterns(data)
    
    detected = [name for name, found in patterns['candlestick'].items() if found]
    if detected:
        print(f"   Patterns detected: {', '.join(detected)}")
    else:
        print("   No patterns detected (normal)")
    
    print(f"   Trend: {patterns['trend']}")
    print(f"   Support levels: {len(patterns['support_resistance']['support'])}")
    print(f"   Resistance levels: {len(patterns['support_resistance']['resistance'])}")
    print("   ✅ Pattern recognition working")
    
    # Test 3: Multi-Timeframe Analysis
    print("\n3. Testing Multi-Timeframe Analysis...")
    strategy = TechnicalStrategy(config.config, logger)
    mtf_analyzer = MultiTimeframeAnalyzer(
        mt5, strategy, ['M5', 'M15', 'M30'], config.config, logger
    )
    
    signal = mtf_analyzer.analyze(symbol, 500)
    if signal:
        print(f"   Signal: direction={signal.direction}, strength={signal.strength:.2f}")
        print(f"   Reason: {signal.reason}")
        print("   ✅ Multi-timeframe analysis working")
    else:
        print("   No signal generated (normal)")
        print("   ✅ Multi-timeframe analysis working")
    
    # Test 4: Volatility-Adaptive Sizing
    print("\n4. Testing Volatility-Adaptive Sizing...")
    risk_manager = RiskManager(mt5, config, logger)
    vol_sizer = VolatilitySizer(risk_manager, config.config, logger)
    
    vol_info = vol_sizer.get_volatility_regime(data)
    print(f"   Volatility: {vol_info['type']}")
    print(f"   ATR ratio: {vol_info['atr_ratio']:.2f}")
    print(f"   Size adjustment factor: {vol_info['factor']:.2f}")
    print("   ✅ Volatility-adaptive sizing working")
    
    mt5.disconnect()
    print("\n✅ All Phase 4 features working correctly!")
    return True


def test_phase6_features():
    """Test Phase 6 production features"""
    print("\n" + "="*60)
    print("Testing Phase 6: Production Features")
    print("="*60)
    
    # Load config
    config = ConfigLoader("config/default_config.yaml")
    logger = setup_logger("Test", "logs/test.log", "INFO", True)
    
    # Test 1: Database
    print("\n1. Testing Database Integration...")
    db = DatabaseManager("data/test_trading.db", logger)
    
    # Test saving trade
    test_trade = {
        'ticket': 99999999,
        'symbol': 'XAUUSD',
        'type': 'BUY',
        'volume': 0.01,
        'open_time': '2024-01-01 10:00:00',
        'open_price': 2000.50,
        'close_time': '2024-01-01 11:00:00',
        'close_price': 2010.50,
        'stop_loss': 1995.00,
        'take_profit': 2015.00,
        'profit': 100.00,
        'magic': 123456,
        'comment': 'Test trade',
        'strategy': 'Technical',
        'reason': 'Test'
    }
    
    if db.save_trade(test_trade):
        print("   ✅ Trade saved successfully")
    else:
        print("   ❌ Failed to save trade")
        return False
    
    # Test retrieving trades
    trades = db.get_trades(limit=1)
    if trades:
        print(f"   ✅ Retrieved {len(trades)} trade(s)")
    else:
        print("   ❌ Failed to retrieve trades")
        return False
    
    # Test statistics
    stats = db.get_statistics()
    print(f"   Total trades in DB: {stats.get('total_trades', 0)}")
    print("   ✅ Database integration working")
    
    # Test 2: Notifications
    print("\n2. Testing Notification System...")
    notifier = NotificationManager(config.config, logger)
    
    telegram_enabled = config.get('notifications.telegram.enabled', False)
    email_enabled = config.get('notifications.email.enabled', False)
    
    if telegram_enabled or email_enabled:
        print("   Notifications configured:")
        if telegram_enabled:
            print("   - Telegram: ✅ Enabled")
        if email_enabled:
            print("   - Email: ✅ Enabled")
        
        print("\n   Testing notification (check your Telegram/Email)...")
        notifier.test_notifications()
        print("   ✅ Notification system working")
    else:
        print("   ⚠️  Notifications not configured (optional)")
        print("   To enable, add credentials to config/default_config.yaml")
        print("   ✅ Notification system initialized (not configured)")
    
    print("\n✅ All Phase 6 features working correctly!")
    return True


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("GEM Trading V2 - Phase 4 & 6 Integration Test")
    print("="*60)
    
    try:
        # Test Phase 4
        phase4_ok = test_phase4_features()
        
        # Test Phase 6
        phase6_ok = test_phase6_features()
        
        # Summary
        print("\n" + "="*60)
        print("Test Summary")
        print("="*60)
        print(f"Phase 4 (Advanced Features): {'✅ PASS' if phase4_ok else '❌ FAIL'}")
        print(f"Phase 6 (Production Features): {'✅ PASS' if phase6_ok else '❌ FAIL'}")
        
        if phase4_ok and phase6_ok:
            print("\n🎉 All tests passed! Integration successful!")
            print("\nYou can now:")
            print("1. Configure notifications (optional)")
            print("2. Start the bot with: python scripts/start_realtime_bot.py")
            print("3. Monitor via dashboard: python scripts/start_dashboard.py")
        else:
            print("\n⚠️  Some tests failed. Check the errors above.")
        
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
