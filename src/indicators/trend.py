"""
Trend indicators for GEM Trading V2
EMA, SMA, ADX, Parabolic SAR
"""

import pandas as pd
import numpy as np
from typing import Tuple, Optional


def calculate_sma(data: pd.Series, period: int) -> pd.Series:
    """
    Calculate Simple Moving Average (SMA)
    
    Args:
        data: Price series
        period: SMA period
        
    Returns:
        SMA values
    """
    return data.rolling(window=period).mean()


def calculate_ema(data: pd.Series, period: int) -> pd.Series:
    """
    Calculate Exponential Moving Average (EMA)
    
    Args:
        data: Price series
        period: EMA period
        
    Returns:
        EMA values
    """
    return data.ewm(span=period, adjust=False).mean()


def calculate_adx(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate Average Directional Index (ADX)
    
    Args:
        high: High prices
        low: Low prices
        close: Close prices
        period: ADX period (default: 14)
        
    Returns:
        Tuple of (ADX, +DI, -DI)
    """
    # Calculate True Range
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()
    
    # Calculate Directional Movement
    up_move = high - high.shift()
    down_move = low.shift() - low
    
    plus_dm = pd.Series(0.0, index=high.index)
    minus_dm = pd.Series(0.0, index=high.index)
    
    plus_dm[(up_move > down_move) & (up_move > 0)] = up_move
    minus_dm[(down_move > up_move) & (down_move > 0)] = down_move
    
    # Calculate Directional Indicators
    plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
    minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
    
    # Calculate ADX
    dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
    adx = dx.rolling(window=period).mean()
    
    return adx, plus_di, minus_di


def calculate_parabolic_sar(
    high: pd.Series,
    low: pd.Series,
    acceleration: float = 0.02,
    maximum: float = 0.2
) -> pd.Series:
    """
    Calculate Parabolic SAR (Stop and Reverse)
    
    Args:
        high: High prices
        low: Low prices
        acceleration: Acceleration factor (default: 0.02)
        maximum: Maximum acceleration (default: 0.2)
        
    Returns:
        SAR values
    """
    sar = pd.Series(index=high.index, dtype=float)
    trend = pd.Series(index=high.index, dtype=int)
    af = acceleration
    ep = 0.0
    
    # Initialize
    sar.iloc[0] = low.iloc[0]
    trend.iloc[0] = 1  # 1 for uptrend, -1 for downtrend
    ep = high.iloc[0]
    
    for i in range(1, len(high)):
        if trend.iloc[i-1] == 1:  # Uptrend
            sar.iloc[i] = sar.iloc[i-1] + af * (ep - sar.iloc[i-1])
            
            if low.iloc[i] < sar.iloc[i]:
                trend.iloc[i] = -1
                sar.iloc[i] = ep
                ep = low.iloc[i]
                af = acceleration
            else:
                trend.iloc[i] = 1
                if high.iloc[i] > ep:
                    ep = high.iloc[i]
                    af = min(af + acceleration, maximum)
        else:  # Downtrend
            sar.iloc[i] = sar.iloc[i-1] - af * (sar.iloc[i-1] - ep)
            
            if high.iloc[i] > sar.iloc[i]:
                trend.iloc[i] = 1
                sar.iloc[i] = ep
                ep = high.iloc[i]
                af = acceleration
            else:
                trend.iloc[i] = -1
                if low.iloc[i] < ep:
                    ep = low.iloc[i]
                    af = min(af + acceleration, maximum)
    
    return sar


def detect_trend(
    data: pd.Series,
    short_period: int = 20,
    long_period: int = 50
) -> pd.Series:
    """
    Detect trend using moving averages
    
    Args:
        data: Price series
        short_period: Short MA period
        long_period: Long MA period
        
    Returns:
        Trend series (1: uptrend, -1: downtrend, 0: sideways)
    """
    short_ma = calculate_ema(data, short_period)
    long_ma = calculate_ema(data, long_period)
    
    trend = pd.Series(0, index=data.index)
    trend[short_ma > long_ma] = 1
    trend[short_ma < long_ma] = -1
    
    return trend


def calculate_trend_strength(adx: float) -> str:
    """
    Determine trend strength from ADX
    
    Args:
        adx: ADX value
        
    Returns:
        Trend strength ('weak', 'moderate', 'strong', 'very_strong')
    """
    if adx < 25:
        return 'weak'
    elif adx < 50:
        return 'moderate'
    elif adx < 75:
        return 'strong'
    else:
        return 'very_strong'


def get_ma_crossover_signal(
    short_ma: float,
    long_ma: float,
    prev_short_ma: float,
    prev_long_ma: float
) -> int:
    """
    Get moving average crossover signal
    
    Args:
        short_ma: Current short MA value
        long_ma: Current long MA value
        prev_short_ma: Previous short MA value
        prev_long_ma: Previous long MA value
        
    Returns:
        1 (buy), -1 (sell), 0 (neutral)
    """
    # Golden cross (bullish)
    if prev_short_ma <= prev_long_ma and short_ma > long_ma:
        return 1
    # Death cross (bearish)
    elif prev_short_ma >= prev_long_ma and short_ma < long_ma:
        return -1
    return 0


def get_adx_signal(adx: float, plus_di: float, minus_di: float, threshold: float = 25) -> int:
    """
    Get ADX trading signal
    
    Args:
        adx: ADX value
        plus_di: +DI value
        minus_di: -DI value
        threshold: ADX threshold for strong trend
        
    Returns:
        1 (buy), -1 (sell), 0 (neutral)
    """
    if adx > threshold:
        if plus_di > minus_di:
            return 1  # Strong uptrend
        elif minus_di > plus_di:
            return -1  # Strong downtrend
    return 0  # Weak trend or neutral


def get_sar_signal(price: float, sar: float) -> int:
    """
    Get Parabolic SAR signal
    
    Args:
        price: Current price
        sar: SAR value
        
    Returns:
        1 (buy), -1 (sell), 0 (neutral)
    """
    if price > sar:
        return 1  # Uptrend
    elif price < sar:
        return -1  # Downtrend
    return 0
