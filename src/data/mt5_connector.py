"""
MetaTrader 5 connector for GEM Trading V2
Handles MT5 connection, data fetching, and order execution
"""

import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Tuple
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass


@dataclass
class SymbolInfo:
    """Symbol information"""
    name: str
    digits: int
    point: float
    trade_contract_size: float
    trade_tick_size: float
    trade_tick_value: float
    volume_min: float
    volume_max: float
    volume_step: float
    spread: float


class MT5Connector:
    """MetaTrader 5 connection and data management"""
    
    def __init__(
        self,
        login: Optional[int] = None,
        password: Optional[str] = None,
        server: Optional[str] = None,
        logger: Optional[logging.Logger] = None,
        auto_connect: bool = True
    ):
        """
        Initialize MT5 connector
        
        Args:
            login: MT5 account number (optional - will use already logged in terminal)
            password: MT5 password (optional)
            server: MT5 server name (optional)
            logger: Logger instance
            auto_connect: If True, connects to already open MT5 terminal without credentials
        """
        self.login = login
        self.password = password
        self.server = server
        self.logger = logger or logging.getLogger(__name__)
        self.connected = False
        self.auto_connect = auto_connect
        
    def connect(self) -> bool:
        """
        Connect to MT5 terminal
        
        If credentials are not provided, connects to already open and logged in MT5 terminal.
        This is the recommended approach - just open MT5 and login, then run the bot.
        
        Returns:
            True if connected successfully
        """
        try:
            # Initialize MT5 connection
            if not mt5.initialize():
                self.logger.error(f"MT5 initialize() failed: {mt5.last_error()}")
                self.logger.error("Make sure MetaTrader 5 is installed and running")
                return False
            
            # If credentials provided, login explicitly
            if self.login and self.password and self.server:
                self.logger.info("Logging in with provided credentials...")
                if not mt5.login(self.login, self.password, self.server):
                    self.logger.error(f"MT5 login failed: {mt5.last_error()}")
                    mt5.shutdown()
                    return False
            else:
                # Use already logged in terminal (recommended)
                self.logger.info("Connecting to already logged in MT5 terminal...")
            
            # Get account info to verify connection
            account_info = mt5.account_info()
            if account_info is None:
                self.logger.error("Failed to get account info")
                self.logger.error("Please make sure MT5 is open and you are logged in")
                mt5.shutdown()
                return False
            
            self.connected = True
            self.logger.info("=" * 60)
            self.logger.info("✅ Connected to MT5 Successfully!")
            self.logger.info(f"Account: {account_info.login}")
            self.logger.info(f"Server: {account_info.server}")
            self.logger.info(f"Balance: {account_info.balance} {account_info.currency}")
            self.logger.info(f"Leverage: 1:{account_info.leverage}")
            self.logger.info(f"Company: {account_info.company}")
            self.logger.info("=" * 60)
            
            return True
            
        except Exception as e:
            self.logger.error(f"MT5 connection error: {e}")
            self.logger.error("Make sure MetaTrader 5 is running and you are logged in")
            return False
    
    def disconnect(self):
        """Disconnect from MT5"""
        if self.connected:
            mt5.shutdown()
            self.connected = False
            self.logger.info("Disconnected from MT5")
    
    def get_symbol_info(self, symbol: str) -> Optional[SymbolInfo]:
        """
        Get symbol information
        
        Args:
            symbol: Symbol name (e.g., 'XAUUSD')
            
        Returns:
            SymbolInfo object or None
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return None
        
        info = mt5.symbol_info(symbol)
        if info is None:
            self.logger.error(f"Failed to get symbol info for {symbol}")
            return None
        
        return SymbolInfo(
            name=symbol,
            digits=info.digits,
            point=info.point,
            trade_contract_size=info.trade_contract_size,
            trade_tick_size=info.trade_tick_size,
            trade_tick_value=info.trade_tick_value,
            volume_min=info.volume_min,
            volume_max=info.volume_max,
            volume_step=info.volume_step,
            spread=info.spread
        )
    
    def get_rates(
        self,
        symbol: str,
        timeframe: int,
        count: int = 500,
        start_pos: int = 0
    ) -> Optional[pd.DataFrame]:
        """
        Get historical price data
        
        Args:
            symbol: Symbol name
            timeframe: Timeframe (e.g., mt5.TIMEFRAME_M30)
            count: Number of bars
            start_pos: Start position (0 = most recent)
            
        Returns:
            DataFrame with OHLCV data or None
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return None
        
        rates = mt5.copy_rates_from_pos(symbol, timeframe, start_pos, count)
        
        if rates is None or len(rates) == 0:
            self.logger.error(f"Failed to get rates for {symbol}")
            return None
        
        # Convert to DataFrame
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        
        return df
    
    def get_current_price(self, symbol: str) -> Optional[Tuple[float, float]]:
        """
        Get current bid/ask price
        
        Args:
            symbol: Symbol name
            
        Returns:
            Tuple of (bid, ask) or None
        """
        if not self.connected:
            return None
        
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            return None
        
        return (tick.bid, tick.ask)
    
    def get_account_info(self) -> Optional[Dict]:
        """
        Get account information
        
        Returns:
            Dictionary with account info or None
        """
        if not self.connected:
            return None
        
        info = mt5.account_info()
        if info is None:
            return None
        
        return {
            'login': info.login,
            'server': info.server,
            'balance': info.balance,
            'equity': info.equity,
            'profit': info.profit,
            'margin': info.margin,
            'margin_free': info.margin_free,
            'margin_level': info.margin_level,
            'currency': info.currency
        }
    
    def get_positions(self, symbol: Optional[str] = None) -> List[Dict]:
        """
        Get open positions
        
        Args:
            symbol: Filter by symbol (optional)
            
        Returns:
            List of position dictionaries
        """
        if not self.connected:
            return []
        
        if symbol:
            positions = mt5.positions_get(symbol=symbol)
        else:
            positions = mt5.positions_get()
        
        if positions is None:
            return []
        
        return [
            {
                'ticket': pos.ticket,
                'symbol': pos.symbol,
                'type': pos.type,
                'volume': pos.volume,
                'price_open': pos.price_open,
                'sl': pos.sl,
                'tp': pos.tp,
                'profit': pos.profit,
                'magic': pos.magic,
                'comment': pos.comment
            }
            for pos in positions
        ]
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()
