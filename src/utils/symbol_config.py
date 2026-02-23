"""
Symbol-specific configuration and optimization
"""

from typing import Dict, List, Optional
import logging


class SymbolConfig:
    """Manage symbol-specific configurations with smart defaults"""
    
    # Symbol categories with optimized defaults
    SYMBOL_DEFAULTS = {
        # Gold
        'XAUUSD': {
            'category': 'metal',
            'timeframe': 'M5',
            'risk_percentage': 1.0,
            'max_spread': 30,
            'min_tick_interval': 0.1,
            'atr_period': 14,
            'rsi_period': 14,
            'ema_periods': [20, 50, 200],
            'volatility_high': True,
            'recommended_strategy': 'ensemble',
            'recommended_bot_mode': 'realtime'
        },
        
        # Silver
        'XAGUSD': {
            'category': 'metal',
            'timeframe': 'M5',
            'risk_percentage': 1.0,
            'max_spread': 5,
            'min_tick_interval': 0.1,
            'atr_period': 14,
            'rsi_period': 14,
            'ema_periods': [20, 50, 200],
            'volatility_high': True,
            'recommended_strategy': 'ensemble',
            'recommended_bot_mode': 'realtime'
        },
        
        # Major Forex Pairs
        'EURUSD': {
            'category': 'forex_major',
            'timeframe': 'M15',
            'risk_percentage': 1.0,
            'max_spread': 2,
            'min_tick_interval': 0.2,
            'atr_period': 14,
            'rsi_period': 14,
            'ema_periods': [20, 50, 200],
            'volatility_high': False,
            'recommended_strategy': 'technical',
            'recommended_bot_mode': 'realtime'
        },
        
        'GBPUSD': {
            'category': 'forex_major',
            'timeframe': 'M15',
            'risk_percentage': 1.0,
            'max_spread': 2,
            'min_tick_interval': 0.2,
            'atr_period': 14,
            'rsi_period': 14,
            'ema_periods': [20, 50, 200],
            'volatility_high': False,
            'recommended_strategy': 'technical',
            'recommended_bot_mode': 'realtime'
        },
        
        'USDJPY': {
            'category': 'forex_major',
            'timeframe': 'M15',
            'risk_percentage': 1.0,
            'max_spread': 2,
            'min_tick_interval': 0.2,
            'atr_period': 14,
            'rsi_period': 14,
            'ema_periods': [20, 50, 200],
            'volatility_high': False,
            'recommended_strategy': 'technical',
            'recommended_bot_mode': 'realtime'
        },
        
        # Crypto
        'BTCUSD': {
            'category': 'crypto',
            'timeframe': 'M5',
            'risk_percentage': 0.5,
            'max_spread': 50,
            'min_tick_interval': 0.1,
            'atr_period': 14,
            'rsi_period': 14,
            'ema_periods': [20, 50, 200],
            'volatility_high': True,
            'recommended_strategy': 'ensemble',
            'recommended_bot_mode': 'realtime'
        },
        
        'ETHUSD': {
            'category': 'crypto',
            'timeframe': 'M5',
            'risk_percentage': 0.5,
            'max_spread': 30,
            'min_tick_interval': 0.1,
            'atr_period': 14,
            'rsi_period': 14,
            'ema_periods': [20, 50, 200],
            'volatility_high': True,
            'recommended_strategy': 'ensemble',
            'recommended_bot_mode': 'realtime'
        }
    }
    
    # Category-based defaults for unknown symbols
    CATEGORY_DEFAULTS = {
        'metal': {
            'timeframe': 'M5',
            'risk_percentage': 1.0,
            'max_spread': 30,
            'min_tick_interval': 0.1,
            'volatility_high': True,
            'recommended_strategy': 'ensemble',
            'recommended_bot_mode': 'realtime'
        },
        'forex_major': {
            'timeframe': 'M15',
            'risk_percentage': 1.0,
            'max_spread': 2,
            'min_tick_interval': 0.2,
            'volatility_high': False,
            'recommended_strategy': 'technical',
            'recommended_bot_mode': 'realtime'
        },
        'forex_minor': {
            'timeframe': 'M15',
            'risk_percentage': 0.8,
            'max_spread': 5,
            'min_tick_interval': 0.2,
            'volatility_high': False,
            'recommended_strategy': 'technical',
            'recommended_bot_mode': 'realtime'
        },
        'crypto': {
            'timeframe': 'M5',
            'risk_percentage': 0.5,
            'max_spread': 50,
            'min_tick_interval': 0.1,
            'volatility_high': True,
            'recommended_strategy': 'ensemble',
            'recommended_bot_mode': 'realtime'
        },
        'default': {
            'timeframe': 'M15',
            'risk_percentage': 1.0,
            'max_spread': 10,
            'min_tick_interval': 0.2,
            'volatility_high': False,
            'recommended_strategy': 'technical',
            'recommended_bot_mode': 'realtime'
        }
    }
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize symbol config manager"""
        self.logger = logger or logging.getLogger(__name__)
    
    def get_symbol_config(self, symbol: str) -> Dict:
        """
        Get optimized configuration for a symbol
        
        Args:
            symbol: Symbol name (e.g., 'XAUUSD')
            
        Returns:
            Dictionary with symbol-specific config
        """
        # Check if we have specific defaults for this symbol
        if symbol in self.SYMBOL_DEFAULTS:
            return self.SYMBOL_DEFAULTS[symbol].copy()
        
        # Try to detect category from symbol name
        category = self._detect_category(symbol)
        
        # Get category defaults
        config = self.CATEGORY_DEFAULTS.get(category, self.CATEGORY_DEFAULTS['default']).copy()
        config['category'] = category
        
        self.logger.info(f"Using {category} defaults for {symbol}")
        
        return config
    
    def _detect_category(self, symbol: str) -> str:
        """Detect symbol category from name"""
        symbol_upper = symbol.upper()
        
        # Metals
        if 'XAU' in symbol_upper or 'GOLD' in symbol_upper:
            return 'metal'
        if 'XAG' in symbol_upper or 'SILVER' in symbol_upper:
            return 'metal'
        
        # Crypto
        if 'BTC' in symbol_upper or 'ETH' in symbol_upper or 'CRYPTO' in symbol_upper:
            return 'crypto'
        
        # Forex majors
        major_pairs = ['EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 'AUDUSD', 'USDCAD', 'NZDUSD']
        if symbol_upper in major_pairs:
            return 'forex_major'
        
        # Forex minors (contains USD but not major)
        if 'USD' in symbol_upper:
            return 'forex_minor'
        
        # Default
        return 'default'
    
    def get_multi_symbol_config(self, symbols: List[str]) -> Dict:
        """
        Get optimized configuration for multiple symbols
        
        Args:
            symbols: List of symbol names
            
        Returns:
            Dictionary with multi-symbol config
        """
        if not symbols:
            return {}
        
        # Get config for each symbol
        symbol_configs = {symbol: self.get_symbol_config(symbol) for symbol in symbols}
        
        # Determine best overall settings
        # Use most conservative settings across all symbols
        
        # Find most common timeframe
        timeframes = [cfg['timeframe'] for cfg in symbol_configs.values()]
        best_timeframe = max(set(timeframes), key=timeframes.count)
        
        # Use lowest risk percentage
        min_risk = min(cfg['risk_percentage'] for cfg in symbol_configs.values())
        
        # Check if any symbol is high volatility
        any_high_vol = any(cfg['volatility_high'] for cfg in symbol_configs.values())
        
        # Determine best strategy
        strategies = [cfg['recommended_strategy'] for cfg in symbol_configs.values()]
        best_strategy = 'ensemble' if 'ensemble' in strategies else max(set(strategies), key=strategies.count)
        
        # All should use realtime for best results
        best_bot_mode = 'realtime'
        
        return {
            'symbols': symbols,
            'symbol_configs': symbol_configs,
            'recommended': {
                'timeframe': best_timeframe,
                'risk_percentage': min_risk,
                'strategy_type': best_strategy,
                'bot_mode': best_bot_mode,
                'high_volatility': any_high_vol
            }
        }
    
    def apply_symbol_config(self, base_config: Dict, symbol: str) -> Dict:
        """
        Apply symbol-specific optimizations to base config
        
        Args:
            base_config: Base configuration dictionary
            symbol: Symbol to optimize for
            
        Returns:
            Optimized configuration
        """
        symbol_cfg = self.get_symbol_config(symbol)
        
        # Update relevant sections
        if 'trading' in base_config:
            base_config['trading']['timeframe'] = symbol_cfg['timeframe']
        
        if 'risk' in base_config:
            base_config['risk']['risk_percentage'] = symbol_cfg['risk_percentage']
        
        if 'filters' in base_config and 'spread' in base_config['filters']:
            if 'max_spread' not in base_config['filters']['spread']:
                base_config['filters']['spread']['max_spread'] = {}
            base_config['filters']['spread']['max_spread'][symbol] = symbol_cfg['max_spread']
        
        if 'data' in base_config:
            base_config['data']['min_tick_interval'] = symbol_cfg['min_tick_interval']
        
        if 'strategy' in base_config:
            base_config['strategy']['type'] = symbol_cfg['recommended_strategy']
        
        base_config['trading']['bot_mode'] = symbol_cfg['recommended_bot_mode']
        
        return base_config
    
    @staticmethod
    def get_available_symbols() -> List[str]:
        """Get list of pre-configured symbols"""
        return list(SymbolConfig.SYMBOL_DEFAULTS.keys())
    
    @staticmethod
    def get_symbol_info(symbol: str) -> Optional[Dict]:
        """Get information about a specific symbol"""
        return SymbolConfig.SYMBOL_DEFAULTS.get(symbol)
