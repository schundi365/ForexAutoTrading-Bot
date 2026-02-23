"""
Volatility-Adaptive Position Sizing
Based on research papers showing volatility-scaled positions reduce risk by 30%
"""

import numpy as np
from typing import Dict, Optional
import logging

class VolatilityAdaptiveSizing:
    """
    Adjusts position sizes based on market volatility
    High volatility = smaller positions (reduce risk)
    Low volatility = larger positions (maximize opportunity)
    """
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        self.logger = logger or logging.getLogger(__name__)
        
        # Volatility thresholds
        self.high_vol_threshold = 1.5  # 150% of average ATR
        self.low_vol_threshold = 0.7   # 70% of average ATR
        
        # Scaling factors
        self.high_vol_scale = 0.5   # Reduce to 50% in high volatility
        self.low_vol_scale = 1.5    # Increase to 150% in low volatility
        self.normal_vol_scale = 1.0 # Keep at 100% in normal volatility
        
    def calculate_adaptive_lot(
        self,
        base_lot: float,
        current_atr: float,
        avg_atr: float,
        max_lot: float = 1.0,
        min_lot: float = 0.01
    ) -> Dict:
        """
        Calculate volatility-adjusted lot size
        
        Args:
            base_lot: Base lot size from config
            current_atr: Current ATR value
            avg_atr: Average ATR (typically 20-period)
            max_lot: Maximum allowed lot size
            min_lot: Minimum allowed lot size
            
        Returns:
            Dict with adjusted_lot, scale_factor, volatility_state
        """
        
        # Calculate volatility ratio
        volatility_ratio = current_atr / avg_atr if avg_atr > 0 else 1.0
        
        # Determine volatility state and scale factor
        if volatility_ratio >= self.high_vol_threshold:
            # High volatility - reduce position size
            scale_factor = self.high_vol_scale
            volatility_state = 'HIGH'
            
        elif volatility_ratio <= self.low_vol_threshold:
            # Low volatility - increase position size
            scale_factor = self.low_vol_scale
            volatility_state = 'LOW'
            
        else:
            # Normal volatility - keep base size
            scale_factor = self.normal_vol_scale
            volatility_state = 'NORMAL'
        
        # Calculate adjusted lot
        adjusted_lot = base_lot * scale_factor
        
        # Clamp to min/max limits
        adjusted_lot = max(min_lot, min(adjusted_lot, max_lot))
        
        # Round to 2 decimal places
        adjusted_lot = round(adjusted_lot, 2)
        
        self.logger.info(
            f"Volatility Adaptive Sizing: "
            f"Base={base_lot:.2f}, "
            f"Adjusted={adjusted_lot:.2f}, "
            f"Scale={scale_factor:.2f}, "
            f"Vol Ratio={volatility_ratio:.2f}, "
            f"State={volatility_state}"
        )
        
        return {
            'adjusted_lot': adjusted_lot,
            'scale_factor': scale_factor,
            'volatility_ratio': volatility_ratio,
            'volatility_state': volatility_state,
            'base_lot': base_lot
        }
    
    def calculate_risk_adjusted_lot(
        self,
        account_balance: float,
        risk_percent: float,
        stop_loss_pips: float,
        pip_value: float,
        current_atr: float,
        avg_atr: float,
        max_lot: float = 1.0,
        min_lot: float = 0.01
    ) -> Dict:
        """
        Calculate lot size based on risk percentage AND volatility
        
        Args:
            account_balance: Current account balance
            risk_percent: Risk percentage (e.g., 1.0 for 1%)
            stop_loss_pips: Stop loss in pips
            pip_value: Value of 1 pip for 1 lot
            current_atr: Current ATR value
            avg_atr: Average ATR
            max_lot: Maximum allowed lot size
            min_lot: Minimum allowed lot size
            
        Returns:
            Dict with lot size and risk details
        """
        
        # Calculate base lot from risk
        risk_amount = account_balance * (risk_percent / 100)
        base_lot = risk_amount / (stop_loss_pips * pip_value)
        
        # Apply volatility adjustment
        result = self.calculate_adaptive_lot(
            base_lot=base_lot,
            current_atr=current_atr,
            avg_atr=avg_atr,
            max_lot=max_lot,
            min_lot=min_lot
        )
        
        # Add risk information
        result['risk_amount'] = risk_amount
        result['risk_percent'] = risk_percent
        result['actual_risk_amount'] = result['adjusted_lot'] * stop_loss_pips * pip_value
        result['actual_risk_percent'] = (result['actual_risk_amount'] / account_balance) * 100
        
        self.logger.info(
            f"Risk-Adjusted Lot: "
            f"Balance=${account_balance:.2f}, "
            f"Risk={risk_percent}%, "
            f"Lot={result['adjusted_lot']:.2f}, "
            f"Actual Risk={result['actual_risk_percent']:.2f}%"
        )
        
        return result
    
    def get_volatility_state(self, current_atr: float, avg_atr: float) -> str:
        """Get current volatility state"""
        volatility_ratio = current_atr / avg_atr if avg_atr > 0 else 1.0
        
        if volatility_ratio >= self.high_vol_threshold:
            return 'HIGH'
        elif volatility_ratio <= self.low_vol_threshold:
            return 'LOW'
        else:
            return 'NORMAL'
    
    def should_reduce_trading(self, current_atr: float, avg_atr: float, extreme_threshold: float = 2.0) -> bool:
        """
        Check if volatility is too extreme for trading
        
        Args:
            current_atr: Current ATR
            avg_atr: Average ATR
            extreme_threshold: Threshold for extreme volatility (default 2.0 = 200%)
            
        Returns:
            True if should avoid trading due to extreme volatility
        """
        volatility_ratio = current_atr / avg_atr if avg_atr > 0 else 1.0
        
        if volatility_ratio >= extreme_threshold:
            self.logger.warning(
                f"EXTREME VOLATILITY DETECTED: "
                f"Ratio={volatility_ratio:.2f}, "
                f"Threshold={extreme_threshold:.2f}. "
                f"Consider avoiding new trades!"
            )
            return True
        
        return False


# Example usage
if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Create instance
    vol_sizer = VolatilityAdaptiveSizing(logger)
    
    # Example 1: Simple lot adjustment
    print("\n=== Example 1: Simple Lot Adjustment ===")
    result = vol_sizer.calculate_adaptive_lot(
        base_lot=0.10,
        current_atr=0.0015,  # High volatility
        avg_atr=0.0010,
        max_lot=0.50,
        min_lot=0.01
    )
    print(f"Adjusted Lot: {result['adjusted_lot']}")
    print(f"Volatility State: {result['volatility_state']}")
    print(f"Scale Factor: {result['scale_factor']}")
    
    # Example 2: Risk-based calculation
    print("\n=== Example 2: Risk-Based Calculation ===")
    result = vol_sizer.calculate_risk_adjusted_lot(
        account_balance=10000,
        risk_percent=1.0,
        stop_loss_pips=50,
        pip_value=10,  # $10 per pip for 1 lot
        current_atr=0.0008,  # Low volatility
        avg_atr=0.0010,
        max_lot=1.0,
        min_lot=0.01
    )
    print(f"Adjusted Lot: {result['adjusted_lot']}")
    print(f"Actual Risk: ${result['actual_risk_amount']:.2f} ({result['actual_risk_percent']:.2f}%)")
    
    # Example 3: Check extreme volatility
    print("\n=== Example 3: Extreme Volatility Check ===")
    should_avoid = vol_sizer.should_reduce_trading(
        current_atr=0.0025,  # Very high
        avg_atr=0.0010,
        extreme_threshold=2.0
    )
    print(f"Should avoid trading: {should_avoid}")
