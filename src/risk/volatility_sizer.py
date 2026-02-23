"""
Volatility-adaptive position sizing for GEM Trading V2
Adjusts position size based on market volatility
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional
import logging


class VolatilitySizer:
    """Calculate position size based on volatility"""
    
    def __init__(
        self,
        risk_manager,
        config: Dict = None,
        logger: Optional[logging.Logger] = None
    ):
        """
        Initialize volatility sizer
        
        Args:
            risk_manager: Risk manager instance
            config: Configuration dictionary
            logger: Logger instance
        """
        self.risk_manager = risk_manager
        self.config = config or {}
        self.logger = logger or logging.getLogger(__name__)
        
        # Volatility adjustment factors
        self.low_vol_multiplier = self.config.get('volatility_sizing', {}).get('low_vol_multiplier', 1.2)
        self.normal_vol_multiplier = self.config.get('volatility_sizing', {}).get('normal_vol_multiplier', 1.0)
        self.high_vol_multiplier = self.config.get('volatility_sizing', {}).get('high_vol_multiplier', 0.7)
        self.extreme_vol_multiplier = self.config.get('volatility_sizing', {}).get('extreme_vol_multiplier', 0.5)
        
        # ATR thresholds
        self.atr_period = 14
        self.low_vol_threshold = 0.7
        self.high_vol_threshold = 1.5
        self.extreme_vol_threshold = 2.0
    
    def calculate_position_size(
        self,
        symbol: str,
        data: pd.DataFrame,
        entry_price: float,
        stop_loss: float
    ) -> float:
        """
        Calculate volatility-adjusted position size
        
        Args:
            symbol: Symbol name
            data: OHLCV DataFrame
            entry_price: Entry price
            stop_loss: Stop loss price
            
        Returns:
            Position size (lots)
        """
        try:
            # Get base position size from risk manager
            base_size = self.risk_manager.calculate_position_size(
                symbol, entry_price, stop_loss
            )
            
            # Calculate volatility factor
            vol_factor = self.get_volatility_factor(data)
            
            # Adjust position size
            adjusted_size = base_size * vol_factor
            
            # Get symbol info for min/max validation
            symbol_info = self.risk_manager.mt5.get_symbol_info(symbol)
            if symbol_info:
                # Ensure within limits
                adjusted_size = max(symbol_info.volume_min, adjusted_size)
                adjusted_size = min(symbol_info.volume_max, adjusted_size)
                
                # Round to step
                adjusted_size = round(adjusted_size / symbol_info.volume_step) * symbol_info.volume_step
            
            self.logger.info(
                f"{symbol}: Base size={base_size:.2f}, "
                f"Vol factor={vol_factor:.2f}, "
                f"Adjusted size={adjusted_size:.2f}"
            )
            
            return adjusted_size
            
        except Exception as e:
            self.logger.error(f"Error calculating volatility-adjusted size: {e}")
            # Fallback to base size
            return self.risk_manager.calculate_position_size(symbol, entry_price, stop_loss)
    
    def get_volatility_factor(self, data: pd.DataFrame) -> float:
        """
        Calculate volatility adjustment factor
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Volatility factor (multiplier for position size)
        """
        if len(data) < self.atr_period * 2:
            return self.normal_vol_multiplier
        
        # Calculate ATR
        atr = self._calculate_atr(data)
        atr_current = atr.iloc[-1]
        
        # Calculate average ATR
        atr_avg = atr.rolling(20).mean().iloc[-1]
        
        # Calculate relative ATR
        if atr_avg > 0:
            atr_ratio = atr_current / atr_avg
        else:
            atr_ratio = 1.0
        
        # Determine volatility factor
        if atr_ratio < self.low_vol_threshold:
            # Low volatility - increase position size
            factor = self.low_vol_multiplier
            vol_type = "LOW"
        elif atr_ratio > self.extreme_vol_threshold:
            # Extreme volatility - significantly reduce position size
            factor = self.extreme_vol_multiplier
            vol_type = "EXTREME"
        elif atr_ratio > self.high_vol_threshold:
            # High volatility - reduce position size
            factor = self.high_vol_multiplier
            vol_type = "HIGH"
        else:
            # Normal volatility - no adjustment
            factor = self.normal_vol_multiplier
            vol_type = "NORMAL"
        
        self.logger.debug(
            f"Volatility: {vol_type} (ATR ratio={atr_ratio:.2f}, factor={factor:.2f})"
        )
        
        return factor
    
    def _calculate_atr(self, data: pd.DataFrame) -> pd.Series:
        """Calculate ATR (Average True Range)"""
        high = data['high']
        low = data['low']
        close = data['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        atr = tr.rolling(self.atr_period).mean()
        
        return atr
    
    def get_volatility_regime(self, data: pd.DataFrame) -> Dict[str, any]:
        """
        Get current volatility regime information
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Dictionary with volatility info
        """
        if len(data) < self.atr_period * 2:
            return {
                'type': 'unknown',
                'atr_ratio': 1.0,
                'factor': self.normal_vol_multiplier
            }
        
        # Calculate ATR
        atr = self._calculate_atr(data)
        atr_current = atr.iloc[-1]
        atr_avg = atr.rolling(20).mean().iloc[-1]
        
        # Calculate ratio
        if atr_avg > 0:
            atr_ratio = atr_current / atr_avg
        else:
            atr_ratio = 1.0
        
        # Determine type
        if atr_ratio < self.low_vol_threshold:
            vol_type = 'low'
            factor = self.low_vol_multiplier
        elif atr_ratio > self.extreme_vol_threshold:
            vol_type = 'extreme'
            factor = self.extreme_vol_multiplier
        elif atr_ratio > self.high_vol_threshold:
            vol_type = 'high'
            factor = self.high_vol_multiplier
        else:
            vol_type = 'normal'
            factor = self.normal_vol_multiplier
        
        return {
            'type': vol_type,
            'atr_current': atr_current,
            'atr_avg': atr_avg,
            'atr_ratio': atr_ratio,
            'factor': factor
        }
