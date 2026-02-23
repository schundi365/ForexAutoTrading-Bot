"""
Extract historical data from MT5 for training
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
from datetime import datetime, timedelta
import logging
import MetaTrader5 as mt5

from src.data.mt5_connector import MT5Connector
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger


def extract_data(symbols, timeframe, days_back=365):
    """
    Extract historical data from MT5
    
    Args:
        symbols: List of symbols
        timeframe: Timeframe (e.g., 'M30')
        days_back: Number of days to extract
    """
    logger = logging.getLogger(__name__)
    logger.info(f"Extracting {days_back} days of data for {symbols}")
    
    # Connect to MT5
    connector = MT5Connector(auto_connect=True, logger=logger)
    if not connector.connect():
        logger.error("Failed to connect to MT5")
        return
    
    # Map timeframe string to MT5 constant
    timeframe_map = {
        'M1': mt5.TIMEFRAME_M1,
        'M5': mt5.TIMEFRAME_M5,
        'M15': mt5.TIMEFRAME_M15,
        'M30': mt5.TIMEFRAME_M30,
        'H1': mt5.TIMEFRAME_H1,
        'H4': mt5.TIMEFRAME_H4,
        'D1': mt5.TIMEFRAME_D1
    }
    
    mt5_timeframe = timeframe_map.get(timeframe, mt5.TIMEFRAME_M30)
    
    # Calculate number of bars needed
    # Approximate bars per day for each timeframe
    bars_per_day = {
        'M1': 1440,
        'M5': 288,
        'M15': 96,
        'M30': 48,
        'H1': 24,
        'H4': 6,
        'D1': 1
    }
    
    bars_needed = bars_per_day.get(timeframe, 48) * days_back
    
    # Extract data for each symbol
    for symbol in symbols:
        logger.info(f"Extracting data for {symbol}...")
        
        try:
            # Get historical data
            data = connector.get_rates(
                symbol=symbol,
                timeframe=mt5_timeframe,
                count=bars_needed,
                start_pos=0
            )
            
            if data is None or len(data) == 0:
                logger.warning(f"No data retrieved for {symbol}")
                continue
            
            # Save to CSV
            output_dir = Path('data/training')
            output_dir.mkdir(parents=True, exist_ok=True)
            
            output_file = output_dir / f"{symbol}_{timeframe}_{days_back}d.csv"
            data.to_csv(output_file, index=False)
            
            logger.info(f"Saved {len(data)} bars to {output_file}")
            
        except Exception as e:
            logger.error(f"Error extracting data for {symbol}: {e}")
    
    # Disconnect
    connector.disconnect()
    logger.info("Data extraction complete")


if __name__ == '__main__':
    # Setup logging
    logger = setup_logger('data_extraction', 'logs/data_extraction.log')
    
    # Load config
    config = ConfigLoader()
    
    # Get symbols and timeframe from config
    symbols = config.get('trading.symbols', ['XAUUSD', 'XAGUSD'])
    timeframe = config.get('trading.timeframe', 'M30')
    
    # Extract data
    extract_data(symbols, timeframe, days_back=365)
