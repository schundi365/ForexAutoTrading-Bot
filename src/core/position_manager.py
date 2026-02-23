"""
Position management for GEM Trading V2
"""

from typing import List, Dict, Optional
import logging

from src.data.mt5_connector import MT5Connector
from src.utils.config_loader import ConfigLoader


class PositionManager:
    """Manage open positions"""
    
    def __init__(
        self,
        mt5_connector: MT5Connector,
        config: ConfigLoader,
        logger: logging.Logger
    ):
        """
        Initialize position manager
        
        Args:
            mt5_connector: MT5 connector instance
            config: Configuration loader
            logger: Logger instance
        """
        self.mt5 = mt5_connector
        self.config = config
        self.logger = logger
        
        self.positions_cache: Dict[int, Dict] = {}
        # Load from config (no hardcoded defaults)
        self.use_trailing_stop = config.get('orders.use_trailing_stop', True)
        self.trailing_stop_pips = config.get('orders.trailing_stop_pips', 50)
    
    def get_positions(self, symbol: Optional[str] = None) -> List[Dict]:
        """
        Get open positions
        
        Args:
            symbol: Filter by symbol (optional)
            
        Returns:
            List of positions
        """
        return self.mt5.get_positions(symbol)
    
    def get_all_positions(self) -> List[Dict]:
        """Get all open positions"""
        return self.get_positions()
    
    def get_position_count(self, symbol: Optional[str] = None) -> int:
        """
        Get number of open positions
        
        Args:
            symbol: Filter by symbol (optional)
            
        Returns:
            Position count
        """
        return len(self.get_positions(symbol))
    
    def get_total_profit(self, symbol: Optional[str] = None) -> float:
        """
        Get total profit from open positions
        
        Args:
            symbol: Filter by symbol (optional)
            
        Returns:
            Total profit
        """
        positions = self.get_positions(symbol)
        return sum(pos['profit'] for pos in positions)
    
    def update_positions(self):
        """Update all positions (trailing stops, etc.)"""
        if not self.use_trailing_stop:
            return
        
        positions = self.get_all_positions()
        
        for position in positions:
            self._update_trailing_stop(position)
    
    def close_all_positions(self, symbol: Optional[str] = None):
        """
        Close all open positions
        
        Args:
            symbol: Filter by symbol (optional)
        """
        positions = self.get_positions(symbol)
        
        self.logger.info(f"Closing {len(positions)} positions...")
        
        for position in positions:
            from src.core.order_manager import OrderManager
            order_manager = OrderManager(self.mt5, self.config, self.logger)
            order_manager.close_position(position['ticket'])
    
    def close_losing_positions(self, symbol: Optional[str] = None):
        """
        Close all losing positions
        
        Args:
            symbol: Filter by symbol (optional)
        """
        positions = self.get_positions(symbol)
        losing_positions = [p for p in positions if p['profit'] < 0]
        
        self.logger.info(f"Closing {len(losing_positions)} losing positions...")
        
        for position in losing_positions:
            from src.core.order_manager import OrderManager
            order_manager = OrderManager(self.mt5, self.config, self.logger)
            order_manager.close_position(position['ticket'])
    
    def _update_trailing_stop(self, position: Dict):
        """
        Update trailing stop for a position
        
        Args:
            position: Position dictionary
        """
        try:
            symbol = position['symbol']
            ticket = position['ticket']
            
            # Get symbol info
            symbol_info = self.mt5.get_symbol_info(symbol)
            if not symbol_info:
                return
            
            # Get current price
            prices = self.mt5.get_current_price(symbol)
            if not prices:
                return
            
            bid, ask = prices
            
            # Calculate trailing stop
            trailing_distance = self.trailing_stop_pips * symbol_info.point * 10
            
            if position['type'] == 0:  # Buy position
                new_sl = bid - trailing_distance
                
                # Only move SL up, never down
                if position['sl'] == 0 or new_sl > position['sl']:
                    from src.core.order_manager import OrderManager
                    order_manager = OrderManager(self.mt5, self.config, self.logger)
                    order_manager.modify_position(ticket, sl=new_sl)
                    
            else:  # Sell position
                new_sl = ask + trailing_distance
                
                # Only move SL down, never up
                if position['sl'] == 0 or new_sl < position['sl']:
                    from src.core.order_manager import OrderManager
                    order_manager = OrderManager(self.mt5, self.config, self.logger)
                    order_manager.modify_position(ticket, sl=new_sl)
        
        except Exception as e:
            self.logger.error(f"Error updating trailing stop: {e}")
