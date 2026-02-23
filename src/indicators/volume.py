"""
Volume indicators for GEM Trading V2
OBV, Volume MA, VWAP
"""

import pandas as pd
import numpy as np
from typing import Optional


def calculate_obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    """
    Calculate On-Balance Volume (OBV)
    
    Args:
        close: Close prices
        volume: Volume data
        
    Returns:
        OBV values
    """
    obv = pd.Series(index=close.index, dtype=float)
    obv.iloc[0] = volume.iloc[0]
    
    for i in range(1, len(close)):
        if close.iloc[i] > close.iloc[i-1]:
            obv.iloc[i] = obv.iloc[i-1] + volume.iloc[i]
        elif close.iloc[i] < close.iloc[i-1]:
            obv.iloc[i] = obv.iloc[i-1] - volume.iloc[i]
        else:
            obv.iloc[i] = obv.iloc[i-1]
    
    return obv


def calculate_volume_ma(volume: pd.Series, period: int = 20) -> pd.Series:
    """
    Calculate Volume Moving Average
    
    Args:
        volume: Volume data
        period: MA period (default: 20)
        
    Returns:
        Volume MA values
    """
    return volume.rolling(window=period).mean()


def calculate_vwap(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    volume: pd.Series
) -> pd.Series:
    """
    Calculate Volume Weighted Average Price (VWAP)
    
    Args:
        high: High prices
        low: Low prices
        close: Close prices
        volume: Volume data
        
    Returns:
        VWAP values
    """
    typical_price = (high + low + close) / 3
    vwap = (typical_price * volume).cumsum() / volume.cumsum()
    
    return vwap


def calculate_mfi(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    volume: pd.Series,
    period: int = 14
) -> pd.Series:
    """
    Calculate Money Flow Index (MFI)
    
    Args:
        high: High prices
        low: Low prices
        close: Close prices
        volume: Volume data
        period: MFI period (default: 14)
        
    Returns:
        MFI values (0-100)
    """
    typical_price = (high + low + close) / 3
    money_flow = typical_price * volume
    
    positive_flow = pd.Series(0.0, index=close.index)
    negative_flow = pd.Series(0.0, index=close.index)
    
    for i in range(1, len(typical_price)):
        if typical_price.iloc[i] > typical_price.iloc[i-1]:
            positive_flow.iloc[i] = money_flow.iloc[i]
        elif typical_price.iloc[i] < typical_price.iloc[i-1]:
            negative_flow.iloc[i] = money_flow.iloc[i]
    
    positive_mf = positive_flow.rolling(window=period).sum()
    negative_mf = negative_flow.rolling(window=period).sum()
    
    mfi = 100 - (100 / (1 + (positive_mf / negative_mf)))
    
    return mfi


def calculate_volume_oscillator(
    volume: pd.Series,
    short_period: int = 5,
    long_period: int = 10
) -> pd.Series:
    """
    Calculate Volume Oscillator
    
    Args:
        volume: Volume data
        short_period: Short MA period (default: 5)
        long_period: Long MA period (default: 10)
        
    Returns:
        Volume oscillator values (percentage)
    """
    short_ma = volume.rolling(window=short_period).mean()
    long_ma = volume.rolling(window=long_period).mean()
    
    oscillator = ((short_ma - long_ma) / long_ma) * 100
    
    return oscillator


def is_volume_spike(
    current_volume: float,
    avg_volume: float,
    threshold: float = 2.0
) -> bool:
    """
    Check if current volume is a spike
    
    Args:
        current_volume: Current volume
        avg_volume: Average volume
        threshold: Spike threshold multiplier (default: 2.0)
        
    Returns:
        True if volume spike detected
    """
    return current_volume > (avg_volume * threshold)


def get_obv_signal(obv: pd.Series, price: pd.Series) -> int:
    """
    Get OBV divergence signal
    
    Args:
        obv: OBV series
        price: Price series
        
    Returns:
        1 (bullish divergence), -1 (bearish divergence), 0 (no divergence)
    """
    if len(obv) < 3 or len(price) < 3:
        return 0
    
    # Check for bullish divergence (price down, OBV up)
    if price.iloc[-1] < price.iloc[-3] and obv.iloc[-1] > obv.iloc[-3]:
        return 1
    
    # Check for bearish divergence (price up, OBV down)
    if price.iloc[-1] > price.iloc[-3] and obv.iloc[-1] < obv.iloc[-3]:
        return -1
    
    return 0


def get_mfi_signal(mfi: float, overbought: float = 80, oversold: float = 20) -> int:
    """
    Get MFI trading signal
    
    Args:
        mfi: MFI value
        overbought: Overbought threshold (default: 80)
        oversold: Oversold threshold (default: 20)
        
    Returns:
        1 (buy), -1 (sell), 0 (neutral)
    """
    if mfi < oversold:
        return 1  # Oversold - buy signal
    elif mfi > overbought:
        return -1  # Overbought - sell signal
    return 0


def get_volume_confirmation(
    price_direction: int,
    volume: float,
    avg_volume: float
) -> bool:
    """
    Check if volume confirms price movement
    
    Args:
        price_direction: 1 (up), -1 (down)
        volume: Current volume
        avg_volume: Average volume
        
    Returns:
        True if volume confirms the move
    """
    return volume > avg_volume
