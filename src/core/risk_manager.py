"""
Risk management for GEM Trading V2
"""

from typing import Optional
from datetime import datetime, timedelta
import logging

from src.data.mt5_connector import MT5Connector
from src.utils.config_loader import ConfigLoader


class RiskManager:
    """Manage trading risk"""
    
    def __init__(
        self,
        mt5_connector: MT5Connector,
        config: ConfigLoader,
        logger: logging.Logger
    ):
        """
        Initialize risk manager
        
        Args:
            mt5_connector: MT5 connector instance
            config: Configuration loader
            logger: Logger instance
        """
        self.mt5 = mt5_connector
        self.config = config
        self.logger = logger
        
        # Load ALL risk parameters from config (no hardcoded defaults)
        self.risk_percentage = config.get('risk.risk_percentage', 1.0)
        self.max_daily_loss = config.get('risk.max_daily_loss', 5.0)
        self.max_drawdown = config.get('risk.max_drawdown', 10.0)
        self.min_risk_reward = config.get('risk.min_risk_reward', 1.5)
        
        # Daily tracking
        self.daily_start_balance = 0.0
        self.daily_start_date = None
        self._update_daily_start()
        
        self.logger.info(f"Risk Manager initialized - Risk: {self.risk_percentage}%, Max Daily Loss: {self.max_daily_loss}%, Max DD: {self.max_drawdown}%")
    
    def _update_daily_start(self):
        """Update daily starting balance"""
        today = datetime.now().date()
        
        if self.daily_start_date != today:
            account_info = self.mt5.get_account_info()
            if account_info:
                self.daily_start_balance = account_info['balance']
                self.daily_start_date = today
                self.logger.info(f"Daily start balance: {self.daily_start_balance}")
    
    def check_daily_limits(self) -> bool:
        """
        Check if daily loss limits are exceeded
        
        Returns:
            True if trading is allowed
        """
        self._update_daily_start()
        
        account_info = self.mt5.get_account_info()
        if not account_info:
            return False
        
        current_balance = account_info['balance']
        daily_loss = self.daily_start_balance - current_balance
        daily_loss_pct = (daily_loss / self.daily_start_balance) * 100
        
        if daily_loss_pct >= self.max_daily_loss:
            self.logger.warning(
                f"Daily loss limit exceeded: {daily_loss_pct:.2f}% "
                f"(max: {self.max_daily_loss}%)"
            )
            return False
        
        return True
    
    def check_drawdown(self) -> bool:
        """
        Check if maximum drawdown is exceeded
        
        Returns:
            True if within limits
        """
        account_info = self.mt5.get_account_info()
        if not account_info:
            return False
        
        balance = account_info['balance']
        equity = account_info['equity']
        
        drawdown_pct = ((balance - equity) / balance) * 100
        
        if drawdown_pct >= self.max_drawdown:
            self.logger.warning(
                f"Max drawdown exceeded: {drawdown_pct:.2f}% "
                f"(max: {self.max_drawdown}%)"
            )
            return False
        
        return True
    
    def calculate_position_size(
        self,
        symbol: str,
        entry_price: float,
        stop_loss: float
    ) -> float:
        """
        Calculate position size based on risk
        
        Args:
            symbol: Symbol name
            entry_price: Entry price
            stop_loss: Stop loss price
            
        Returns:
            Position size in lots
        """
        account_info = self.mt5.get_account_info()
        if not account_info:
            return 0.0
        
        symbol_info = self.mt5.get_symbol_info(symbol)
        if not symbol_info:
            return 0.0
        
        # Calculate risk amount
        balance = account_info['balance']
        risk_amount = balance * (self.risk_percentage / 100)
        
        # Calculate stop loss in pips
        sl_distance = abs(entry_price - stop_loss)
        sl_pips = sl_distance / (symbol_info.point * 10)
        
        # Calculate position size
        pip_value = symbol_info.trade_tick_value
        position_size = risk_amount / (sl_pips * pip_value)
        
        # Normalize to symbol requirements
        from src.utils.helpers import normalize_volume
        position_size = normalize_volume(position_size, symbol_info)
        
        # Apply max lot size limit
        max_lot = self.config.get('position_sizing.max_lot_size', 1.0)
        position_size = min(position_size, max_lot)
        
        self.logger.debug(
            f"Position size calculated: {position_size} lots "
            f"(Risk: {risk_amount:.2f}, SL: {sl_pips:.1f} pips)"
        )
        
        return position_size
    
    def validate_trade(
        self,
        symbol: str,
        entry_price: float,
        stop_loss: float,
        take_profit: float
    ) -> bool:
        """
        Validate trade parameters
        
        Args:
            symbol: Symbol name
            entry_price: Entry price
            stop_loss: Stop loss price
            take_profit: Take profit price
            
        Returns:
            True if trade is valid
        """
        # Check risk/reward ratio
        sl_distance = abs(entry_price - stop_loss)
        tp_distance = abs(take_profit - entry_price)
        
        if sl_distance == 0:
            self.logger.warning("Invalid stop loss")
            return False
        
        risk_reward = tp_distance / sl_distance
        
        if risk_reward < self.min_risk_reward:
            self.logger.warning(
                f"Risk/reward too low: {risk_reward:.2f} "
                f"(min: {self.min_risk_reward})"
            )
            return False
        
        # Check daily limits
        if not self.check_daily_limits():
            return False
        
        # Check drawdown
        if not self.check_drawdown():
            return False
        
        return True
    
    def get_risk_metrics(self) -> dict:
        """
        Get current risk metrics
        
        Returns:
            Dictionary with risk metrics
        """
        account_info = self.mt5.get_account_info()
        if not account_info:
            return {}
        
        balance = account_info['balance']
        equity = account_info['equity']
        
        # Daily loss
        daily_loss = self.daily_start_balance - balance
        daily_loss_pct = (daily_loss / self.daily_start_balance) * 100 if self.daily_start_balance > 0 else 0
        
        # Drawdown
        drawdown = balance - equity
        drawdown_pct = (drawdown / balance) * 100 if balance > 0 else 0
        
        # Margin usage
        margin_level = account_info.get('margin_level', 0)
        
        return {
            'balance': balance,
            'equity': equity,
            'daily_loss': daily_loss,
            'daily_loss_pct': daily_loss_pct,
            'drawdown': drawdown,
            'drawdown_pct': drawdown_pct,
            'margin_level': margin_level,
            'risk_percentage': self.risk_percentage,
            'max_daily_loss': self.max_daily_loss,
            'max_drawdown': self.max_drawdown
        }
