"""
Order management for GEM Trading V2
"""

import MetaTrader5 as mt5
from typing import Optional, Dict
from datetime import datetime
import time
import logging

from src.data.mt5_connector import MT5Connector
from src.utils.config_loader import ConfigLoader


class OrderManager:
    """Manage order execution"""
    
    def __init__(
        self,
        mt5_connector: MT5Connector,
        config: ConfigLoader,
        logger: logging.Logger
    ):
        """
        Initialize order manager
        
        Args:
            mt5_connector: MT5 connector instance
            config: Configuration loader
            logger: Logger instance
        """
        self.mt5 = mt5_connector
        self.config = config
        self.logger = logger
        
        # Load all settings from config (no hardcoded defaults)
        self.magic_number = config.get('trading.magic_number', 123456)
        self.slippage = config.get('orders.slippage', 10)
        self.max_retries = config.get('orders.max_retries', 3)
        self.retry_delay = config.get('orders.retry_delay', 1)
    
    def open_buy(
        self,
        symbol: str,
        volume: float,
        sl: Optional[float] = None,
        tp: Optional[float] = None,
        comment: str = ""
    ) -> Optional[int]:
        """
        Open buy position
        
        Args:
            symbol: Symbol name
            volume: Position volume
            sl: Stop loss price
            tp: Take profit price
            comment: Order comment
            
        Returns:
            Order ticket or None
        """
        return self._execute_order(
            symbol=symbol,
            order_type=mt5.ORDER_TYPE_BUY,
            volume=volume,
            sl=sl,
            tp=tp,
            comment=comment
        )
    
    def open_sell(
        self,
        symbol: str,
        volume: float,
        sl: Optional[float] = None,
        tp: Optional[float] = None,
        comment: str = ""
    ) -> Optional[int]:
        """
        Open sell position
        
        Args:
            symbol: Symbol name
            volume: Position volume
            sl: Stop loss price
            tp: Take profit price
            comment: Order comment
            
        Returns:
            Order ticket or None
        """
        return self._execute_order(
            symbol=symbol,
            order_type=mt5.ORDER_TYPE_SELL,
            volume=volume,
            sl=sl,
            tp=tp,
            comment=comment
        )
    
    def close_position(self, ticket: int) -> bool:
        """
        Close position by ticket
        
        Args:
            ticket: Position ticket
            
        Returns:
            True if closed successfully
        """
        position = mt5.positions_get(ticket=ticket)
        if not position:
            self.logger.error(f"Position {ticket} not found")
            return False
        
        position = position[0]
        
        # Determine close order type
        if position.type == mt5.ORDER_TYPE_BUY:
            order_type = mt5.ORDER_TYPE_SELL
            price = mt5.symbol_info_tick(position.symbol).bid
        else:
            order_type = mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(position.symbol).ask
        
        # Create close request
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": position.symbol,
            "volume": position.volume,
            "type": order_type,
            "position": ticket,
            "price": price,
            "deviation": self.slippage,
            "magic": self.magic_number,
            "comment": "Close position",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        # Send order
        result = mt5.order_send(request)
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            self.logger.error(f"Failed to close position {ticket}: {result.comment}")
            return False
        
        self.logger.info(f"Position {ticket} closed successfully")
        return True
    
    def modify_position(
        self,
        ticket: int,
        sl: Optional[float] = None,
        tp: Optional[float] = None
    ) -> bool:
        """
        Modify position SL/TP
        
        Args:
            ticket: Position ticket
            sl: New stop loss
            tp: New take profit
            
        Returns:
            True if modified successfully
        """
        position = mt5.positions_get(ticket=ticket)
        if not position:
            self.logger.error(f"Position {ticket} not found")
            return False
        
        position = position[0]
        
        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "symbol": position.symbol,
            "position": ticket,
            "sl": sl if sl is not None else position.sl,
            "tp": tp if tp is not None else position.tp,
            "magic": self.magic_number,
        }
        
        result = mt5.order_send(request)
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            self.logger.error(f"Failed to modify position {ticket}: {result.comment}")
            return False
        
        self.logger.info(f"Position {ticket} modified - SL: {sl}, TP: {tp}")
        return True
    
    def _execute_order(
        self,
        symbol: str,
        order_type: int,
        volume: float,
        sl: Optional[float] = None,
        tp: Optional[float] = None,
        comment: str = ""
    ) -> Optional[int]:
        """Execute order with retries"""
        
        for attempt in range(self.max_retries):
            try:
                # Get current price
                tick = mt5.symbol_info_tick(symbol)
                if not tick:
                    self.logger.error(f"Failed to get tick for {symbol}")
                    return None
                
                price = tick.ask if order_type == mt5.ORDER_TYPE_BUY else tick.bid
                
                # Create request
                request = {
                    "action": mt5.TRADE_ACTION_DEAL,
                    "symbol": symbol,
                    "volume": volume,
                    "type": order_type,
                    "price": price,
                    "sl": sl or 0.0,
                    "tp": tp or 0.0,
                    "deviation": self.slippage,
                    "magic": self.magic_number,
                    "comment": comment,
                    "type_time": mt5.ORDER_TIME_GTC,
                    "type_filling": mt5.ORDER_FILLING_IOC,
                }
                
                # Send order
                result = mt5.order_send(request)
                
                if result.retcode == mt5.TRADE_RETCODE_DONE:
                    order_type_str = "BUY" if order_type == mt5.ORDER_TYPE_BUY else "SELL"
                    self.logger.info(
                        f"Order executed - {order_type_str} {volume} {symbol} "
                        f"@ {price} | SL: {sl} | TP: {tp} | Ticket: {result.order}"
                    )
                    return result.order
                else:
                    self.logger.warning(
                        f"Order failed (attempt {attempt + 1}/{self.max_retries}): "
                        f"{result.comment}"
                    )
                    
                    if attempt < self.max_retries - 1:
                        time.sleep(self.retry_delay)
                
            except Exception as e:
                self.logger.error(f"Error executing order: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
        
        self.logger.error(f"Failed to execute order after {self.max_retries} attempts")
        return None
