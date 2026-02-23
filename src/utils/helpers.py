"""
Helper utilities for GEM Trading V2
"""

import MetaTrader5 as mt5
from datetime import datetime, timedelta
from typing import Optional, Tuple
import pandas as pd


def timeframe_to_mt5(timeframe: str) -> int:
    """
    Convert timeframe string to MT5 constant
    
    Args:
        timeframe: Timeframe string (e.g., 'M1', 'M5', 'M30', 'H1')
        
    Returns:
        MT5 timeframe constant
    """
    timeframes = {
        'M1': mt5.TIMEFRAME_M1,
        'M5': mt5.TIMEFRAME_M5,
        'M15': mt5.TIMEFRAME_M15,
        'M30': mt5.TIMEFRAME_M30,
        'H1': mt5.TIMEFRAME_H1,
        'H4': mt5.TIMEFRAME_H4,
        'D1': mt5.TIMEFRAME_D1,
        'W1': mt5.TIMEFRAME_W1,
        'MN1': mt5.TIMEFRAME_MN1
    }
    return timeframes.get(timeframe.upper(), mt5.TIMEFRAME_M30)


def calculate_lot_size(
    balance: float,
    risk_percentage: float,
    stop_loss_pips: float,
    pip_value: float
) -> float:
    """
    Calculate position size based on risk
    
    Args:
        balance: Account balance
        risk_percentage: Risk per trade (e.g., 1.0 for 1%)
        stop_loss_pips: Stop loss in pips
        pip_value: Value per pip
        
    Returns:
        Lot size
    """
    risk_amount = balance * (risk_percentage / 100)
    lot_size = risk_amount / (stop_loss_pips * pip_value)
    return round(lot_size, 2)


def normalize_volume(volume: float, symbol_info) -> float:
    """
    Normalize volume to symbol requirements
    
    Args:
        volume: Desired volume
        symbol_info: Symbol information
        
    Returns:
        Normalized volume
    """
    volume = max(volume, symbol_info.volume_min)
    volume = min(volume, symbol_info.volume_max)
    
    # Round to step
    steps = round(volume / symbol_info.volume_step)
    volume = steps * symbol_info.volume_step
    
    return round(volume, 2)


def is_trading_hour(hour: int, allowed_hours: list) -> bool:
    """
    Check if current hour is allowed for trading
    
    Args:
        hour: Current hour (0-23)
        allowed_hours: List of allowed hours
        
    Returns:
        True if trading is allowed
    """
    return hour in allowed_hours


def calculate_spread_cost(
    spread: float,
    volume: float,
    pip_value: float
) -> float:
    """
    Calculate spread cost
    
    Args:
        spread: Spread in points
        volume: Position volume
        pip_value: Value per pip
        
    Returns:
        Spread cost in account currency
    """
    return spread * volume * pip_value


def format_price(price: float, digits: int) -> float:
    """
    Format price to symbol digits
    
    Args:
        price: Price value
        digits: Number of decimal places
        
    Returns:
        Formatted price
    """
    return round(price, digits)


def calculate_profit(
    entry_price: float,
    exit_price: float,
    volume: float,
    order_type: int,
    pip_value: float,
    point: float
) -> float:
    """
    Calculate profit/loss
    
    Args:
        entry_price: Entry price
        exit_price: Exit price
        volume: Position volume
        order_type: Order type (0=buy, 1=sell)
        pip_value: Value per pip
        point: Symbol point
        
    Returns:
        Profit/loss in account currency
    """
    if order_type == 0:  # Buy
        pips = (exit_price - entry_price) / point
    else:  # Sell
        pips = (entry_price - exit_price) / point
    
    return pips * volume * pip_value


def get_trading_session(hour: int) -> str:
    """
    Get trading session name
    
    Args:
        hour: Hour in UTC
        
    Returns:
        Session name
    """
    if 0 <= hour < 8:
        return "Asian"
    elif 8 <= hour < 16:
        return "European"
    elif 16 <= hour < 24:
        return "American"
    return "Unknown"
