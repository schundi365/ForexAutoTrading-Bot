"""
Test technical strategy
"""

import pandas as pd
import numpy as np
from src.strategies.technical_strategy import TechnicalStrategy


def create_sample_data(bars: int = 500) -> pd.DataFrame:
    """Create sample OHLCV data for testing"""
    np.random.seed(42)
    
    # Generate random walk price data
    close = 2000 + np.cumsum(np.random.randn(bars) * 10)
    high = close + np.random.rand(bars) * 5
    low = close - np.random.rand(bars) * 5
    open_price = close + np.random.randn(bars) * 2
    volume = np.random.randint(1000, 10000, bars)
    
    data = pd.DataFrame({
        'time': pd.date_range(start='2024-01-01', periods=bars, freq='30min'),
        'open': open_price,
        'high': high,
        'low': low,
        'close': close,
        'volume': volume,
        'tick_volume': volume,
        'spread': np.random.randint(10, 30, bars),
        'real_volume': volume
    })
    
    return data


def test_strategy():
    """Test technical strategy"""
    print("Testing Technical Strategy...")
    print("=" * 60)
    
    # Create config
    config = {
        'indicators': {
            'rsi': {'period': 14, 'overbought': 70, 'oversold': 30},
            'macd': {'fast': 12, 'slow': 26, 'signal': 9},
            'ema': {'periods': [20, 50, 200]},
            'atr': {'period': 14},
            'adx': {'period': 14, 'threshold': 25}
        },
        'risk': {
            'min_risk_reward': 1.5
        }
    }
    
    # Create strategy
    strategy = TechnicalStrategy(config)
    
    # Create sample data
    data = create_sample_data(500)
    
    print(f"Sample data created: {len(data)} bars")
    print(f"Price range: {data['close'].min():.2f} - {data['close'].max():.2f}")
    print()
    
    # Calculate indicators
    print("Calculating indicators...")
    indicators = strategy.calculate_indicators(data)
    
    print(f"Indicators calculated: {len(indicators)}")
    for key in list(indicators.keys())[:5]:
        if isinstance(indicators[key], pd.Series):
            print(f"  {key}: {indicators[key].iloc[-1]:.2f}")
    print()
    
    # Generate signal
    print("Generating trading signal...")
    signal = strategy.analyze(data, 'XAUUSD')
    
    print(f"Signal Direction: {signal.direction} (1=Buy, -1=Sell, 0=Neutral)")
    print(f"Signal Strength: {signal.strength:.2f}")
    print(f"Entry Price: {signal.entry_price:.2f}")
    
    if signal.direction != 0:
        print(f"Stop Loss: {signal.stop_loss:.2f}")
        print(f"Take Profit: {signal.take_profit:.2f}")
        
        risk = abs(signal.entry_price - signal.stop_loss)
        reward = abs(signal.take_profit - signal.entry_price)
        rr = reward / risk if risk > 0 else 0
        
        print(f"Risk/Reward: {rr:.2f}")
        print(f"Reason: {signal.reason}")
        
        # Validate signal
        is_valid = strategy.validate_signal(signal)
        print(f"Signal Valid: {is_valid}")
    else:
        print("No trading signal generated")
    
    print()
    print("=" * 60)
    print("Test completed successfully!")


if __name__ == "__main__":
    test_strategy()
