"""
Momentum indicators for GEM Trading V2
RSI, MACD, ROC, Stochastic
"""

import pandas as pd
import numpy as np
from typing import Tuple, Optional


def calculate_rsi(data: pd.Series, period: int = 14) -> pd.Series:
    """
    Calculate Relative Strength Index (RSI)
    
    Args:
        data: Price series (typically close prices)
        period: RSI period (default: 14)
        
    Returns:
        RSI values (0-100)
    """
    delta = data.diff()
    
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi


def calculate_macd(
    data: pd.Series,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate MACD (Moving Average Convergence Divergence)
    
    Args:
        data: Price series (typically close prices)
        fast: Fast EMA period (default: 12)
        slow: Slow EMA period (default: 26)
        signal: Signal line period (default: 9)
        
    Returns:
        Tuple of (macd_line, signal_line, histogram)
    """
    ema_fast = data.ewm(span=fast, adjust=False).mean()
    ema_slow = data.ewm(span=slow, adjust=False).mean()
    
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    
    return macd_line, signal_line, histogram


def calculate_roc(data: pd.Series, period: int = 12) -> pd.Series:
    """
    Calculate Rate of Change (ROC)
    
    Args:
        data: Price series
        period: ROC period (default: 12)
        
    Returns:
        ROC values (percentage)
    """
    roc = ((data - data.shift(period)) / data.shift(period)) * 100
    return roc


def calculate_stochastic(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    k_period: int = 14,
    d_period: int = 3
) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate Stochastic Oscillator
    
    Args:
        high: High prices
        low: Low prices
        close: Close prices
        k_period: %K period (default: 14)
        d_period: %D period (default: 3)
        
    Returns:
        Tuple of (%K, %D)
    """
    lowest_low = low.rolling(window=k_period).min()
    highest_high = high.rolling(window=k_period).max()
    
    k = 100 * ((close - lowest_low) / (highest_high - lowest_low))
    d = k.rolling(window=d_period).mean()
    
    return k, d


def calculate_momentum(data: pd.Series, period: int = 10) -> pd.Series:
    """
    Calculate Momentum indicator
    
    Args:
        data: Price series
        period: Momentum period (default: 10)
        
    Returns:
        Momentum values
    """
    momentum = data - data.shift(period)
    return momentum


def calculate_williams_r(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14
) -> pd.Series:
    """
    Calculate Williams %R
    
    Args:
        high: High prices
        low: Low prices
        close: Close prices
        period: Period (default: 14)
        
    Returns:
        Williams %R values (-100 to 0)
    """
    highest_high = high.rolling(window=period).max()
    lowest_low = low.rolling(window=period).min()
    
    williams_r = -100 * ((highest_high - close) / (highest_high - lowest_low))
    
    return williams_r


def get_rsi_signal(rsi: float, overbought: float = 70, oversold: float = 30) -> int:
    """
    Get RSI trading signal
    
    Args:
        rsi: Current RSI value
        overbought: Overbought threshold (default: 70)
        oversold: Oversold threshold (default: 30)
        
    Returns:
        1 (buy), -1 (sell), 0 (neutral)
    """
    if rsi < oversold:
        return 1  # Buy signal
    elif rsi > overbought:
        return -1  # Sell signal
    return 0  # Neutral


def get_macd_signal(macd: float, signal: float, histogram: float) -> int:
    """
    Get MACD trading signal
    
    Args:
        macd: MACD line value
        signal: Signal line value
        histogram: Histogram value
        
    Returns:
        1 (buy), -1 (sell), 0 (neutral)
    """
    if macd > signal and histogram > 0:
        return 1  # Buy signal
    elif macd < signal and histogram < 0:
        return -1  # Sell signal
    return 0  # Neutral


def get_stochastic_signal(
    k: float,
    d: float,
    overbought: float = 80,
    oversold: float = 20
) -> int:
    """
    Get Stochastic trading signal
    
    Args:
        k: %K value
        d: %D value
        overbought: Overbought threshold (default: 80)
        oversold: Oversold threshold (default: 20)
        
    Returns:
        1 (buy), -1 (sell), 0 (neutral)
    """
    if k < oversold and k > d:
        return 1  # Buy signal (oversold and K crossing above D)
    elif k > overbought and k < d:
        return -1  # Sell signal (overbought and K crossing below D)
    return 0  # Neutral
