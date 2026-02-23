"""
Volatility indicators for GEM Trading V2
ATR, Bollinger Bands, Standard Deviation
"""

import pandas as pd
import numpy as np
from typing import Tuple


def calculate_atr(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14
) -> pd.Series:
    """
    Calculate Average True Range (ATR)
    
    Args:
        high: High prices
        low: Low prices
        close: Close prices
        period: ATR period (default: 14)
        
    Returns:
        ATR values
    """
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()
    
    return atr


def calculate_bollinger_bands(
    data: pd.Series,
    period: int = 20,
    std_dev: float = 2.0
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate Bollinger Bands
    
    Args:
        data: Price series (typically close prices)
        period: Moving average period (default: 20)
        std_dev: Standard deviation multiplier (default: 2.0)
        
    Returns:
        Tuple of (upper_band, middle_band, lower_band)
    """
    middle_band = data.rolling(window=period).mean()
    std = data.rolling(window=period).std()
    
    upper_band = middle_band + (std * std_dev)
    lower_band = middle_band - (std * std_dev)
    
    return upper_band, middle_band, lower_band


def calculate_standard_deviation(data: pd.Series, period: int = 20) -> pd.Series:
    """
    Calculate Standard Deviation
    
    Args:
        data: Price series
        period: Period (default: 20)
        
    Returns:
        Standard deviation values
    """
    return data.rolling(window=period).std()


def calculate_keltner_channels(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    ema_period: int = 20,
    atr_period: int = 10,
    multiplier: float = 2.0
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate Keltner Channels
    
    Args:
        high: High prices
        low: Low prices
        close: Close prices
        ema_period: EMA period (default: 20)
        atr_period: ATR period (default: 10)
        multiplier: ATR multiplier (default: 2.0)
        
    Returns:
        Tuple of (upper_channel, middle_line, lower_channel)
    """
    middle_line = close.ewm(span=ema_period, adjust=False).mean()
    atr = calculate_atr(high, low, close, atr_period)
    
    upper_channel = middle_line + (atr * multiplier)
    lower_channel = middle_line - (atr * multiplier)
    
    return upper_channel, middle_line, lower_channel


def calculate_historical_volatility(
    data: pd.Series,
    period: int = 20,
    trading_days: int = 252
) -> pd.Series:
    """
    Calculate Historical Volatility (annualized)
    
    Args:
        data: Price series
        period: Period for calculation (default: 20)
        trading_days: Trading days per year (default: 252)
        
    Returns:
        Historical volatility (percentage)
    """
    log_returns = np.log(data / data.shift(1))
    volatility = log_returns.rolling(window=period).std() * np.sqrt(trading_days) * 100
    
    return volatility


def calculate_donchian_channels(
    high: pd.Series,
    low: pd.Series,
    period: int = 20
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate Donchian Channels
    
    Args:
        high: High prices
        low: Low prices
        period: Period (default: 20)
        
    Returns:
        Tuple of (upper_channel, middle_channel, lower_channel)
    """
    upper_channel = high.rolling(window=period).max()
    lower_channel = low.rolling(window=period).min()
    middle_channel = (upper_channel + lower_channel) / 2
    
    return upper_channel, middle_channel, lower_channel


def get_bollinger_signal(
    price: float,
    upper_band: float,
    lower_band: float,
    middle_band: float
) -> int:
    """
    Get Bollinger Bands trading signal
    
    Args:
        price: Current price
        upper_band: Upper band value
        lower_band: Lower band value
        middle_band: Middle band value
        
    Returns:
        1 (buy), -1 (sell), 0 (neutral)
    """
    if price <= lower_band:
        return 1  # Oversold - buy signal
    elif price >= upper_band:
        return -1  # Overbought - sell signal
    return 0  # Neutral


def calculate_bandwidth(
    upper_band: pd.Series,
    lower_band: pd.Series,
    middle_band: pd.Series
) -> pd.Series:
    """
    Calculate Bollinger Band Width
    
    Args:
        upper_band: Upper band
        lower_band: Lower band
        middle_band: Middle band
        
    Returns:
        Bandwidth values
    """
    bandwidth = ((upper_band - lower_band) / middle_band) * 100
    return bandwidth


def calculate_percent_b(
    price: pd.Series,
    upper_band: pd.Series,
    lower_band: pd.Series
) -> pd.Series:
    """
    Calculate %B (Bollinger Band percentage)
    
    Args:
        price: Price series
        upper_band: Upper band
        lower_band: Lower band
        
    Returns:
        %B values (0-1, can exceed)
    """
    percent_b = (price - lower_band) / (upper_band - lower_band)
    return percent_b


def is_volatility_expanding(bandwidth: pd.Series, threshold: float = 10.0) -> bool:
    """
    Check if volatility is expanding
    
    Args:
        bandwidth: Bandwidth series
        threshold: Threshold for expansion (default: 10.0)
        
    Returns:
        True if volatility is expanding
    """
    if len(bandwidth) < 2:
        return False
    
    current = bandwidth.iloc[-1]
    previous = bandwidth.iloc[-2]
    
    return current > previous and current > threshold


def get_volatility_level(atr: float, price: float) -> str:
    """
    Determine volatility level
    
    Args:
        atr: ATR value
        price: Current price
        
    Returns:
        Volatility level ('low', 'normal', 'high', 'extreme')
    """
    atr_percent = (atr / price) * 100
    
    if atr_percent < 0.5:
        return 'low'
    elif atr_percent < 1.0:
        return 'normal'
    elif atr_percent < 2.0:
        return 'high'
    else:
        return 'extreme'
