"""
Technical analysis strategy for GEM Trading V2
Combines multiple technical indicators for signal generation
"""

import pandas as pd
from typing import Dict, Optional
import logging

from src.strategies.base_strategy import BaseStrategy, Signal
from src.indicators.momentum import (
    calculate_rsi, calculate_macd, get_rsi_signal, get_macd_signal
)
from src.indicators.trend import (
    calculate_ema, calculate_adx, get_ma_crossover_signal, get_adx_signal
)
from src.indicators.volatility import calculate_atr, calculate_bollinger_bands, get_bollinger_signal
from src.indicators.volume import calculate_obv, calculate_volume_ma, get_obv_signal


class TechnicalStrategy(BaseStrategy):
    """Technical analysis based trading strategy"""
    
    def __init__(self, config: Dict, logger: Optional[logging.Logger] = None):
        """
        Initialize technical strategy
        
        Args:
            config: Strategy configuration
            logger: Logger instance
        """
        super().__init__(config, logger)
        
        # Reload all indicator parameters from config (no hardcoded defaults)
        self._load_config()
    
    def _load_config(self):
        """Load/reload configuration parameters"""
        # RSI settings
        self.rsi_period = self.config.get('indicators', {}).get('rsi', {}).get('period', 14)
        self.rsi_overbought = self.config.get('indicators', {}).get('rsi', {}).get('overbought', 70)
        self.rsi_oversold = self.config.get('indicators', {}).get('rsi', {}).get('oversold', 30)
        
        # MACD settings
        self.macd_fast = self.config.get('indicators', {}).get('macd', {}).get('fast', 12)
        self.macd_slow = self.config.get('indicators', {}).get('macd', {}).get('slow', 26)
        self.macd_signal = self.config.get('indicators', {}).get('macd', {}).get('signal', 9)
        
        # EMA settings
        self.ema_periods = self.config.get('indicators', {}).get('ema', {}).get('periods', [20, 50, 200])
        
        # ATR settings
        self.atr_period = self.config.get('indicators', {}).get('atr', {}).get('period', 14)
        
        # ADX settings
        self.adx_period = self.config.get('indicators', {}).get('adx', {}).get('period', 14)
        self.adx_threshold = self.config.get('indicators', {}).get('adx', {}).get('threshold', 25)
        
        self.logger.info(f"Strategy config loaded - RSI: {self.rsi_period}, MACD: {self.macd_fast}/{self.macd_slow}/{self.macd_signal}, ADX: {self.adx_period}")
    
    def reload_config(self, new_config: Dict):
        """
        Reload configuration (called when config changes from dashboard)
        
        Args:
            new_config: New configuration dictionary
        """
        self.config = new_config
        self._load_config()
        self.logger.info("Strategy configuration reloaded from dashboard")
    
    def calculate_indicators(self, data: pd.DataFrame) -> Dict:
        """
        Calculate all technical indicators
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Dictionary of indicator values
        """
        indicators = {}
        
        try:
            # Momentum indicators
            indicators['rsi'] = calculate_rsi(data['close'], self.rsi_period)
            macd_line, signal_line, histogram = calculate_macd(
                data['close'], self.macd_fast, self.macd_slow, self.macd_signal
            )
            indicators['macd'] = macd_line
            indicators['macd_signal'] = signal_line
            indicators['macd_histogram'] = histogram
            
            # Trend indicators
            for period in self.ema_periods:
                indicators[f'ema_{period}'] = calculate_ema(data['close'], period)
            
            adx, plus_di, minus_di = calculate_adx(
                data['high'], data['low'], data['close'], self.adx_period
            )
            indicators['adx'] = adx
            indicators['plus_di'] = plus_di
            indicators['minus_di'] = minus_di
            
            # Volatility indicators
            indicators['atr'] = calculate_atr(
                data['high'], data['low'], data['close'], self.atr_period
            )
            
            upper_bb, middle_bb, lower_bb = calculate_bollinger_bands(data['close'])
            indicators['bb_upper'] = upper_bb
            indicators['bb_middle'] = middle_bb
            indicators['bb_lower'] = lower_bb
            
            # Volume indicators
            if 'volume' in data.columns:
                indicators['obv'] = calculate_obv(data['close'], data['volume'])
                indicators['volume_ma'] = calculate_volume_ma(data['volume'])
            
        except Exception as e:
            self.logger.error(f"Error calculating indicators: {e}")
        
        return indicators
    
    def analyze(self, data: pd.DataFrame, symbol: str) -> Signal:
        """
        Analyze market data and generate trading signal
        
        Args:
            data: OHLCV DataFrame
            symbol: Symbol name
            
        Returns:
            Trading signal
        """
        self.logger.info(f"=" * 80)
        self.logger.info(f"ANALYZING {symbol} - Starting technical analysis")
        self.logger.info(f"=" * 80)
        
        # Calculate indicators
        self.logger.info(f"Step 1: Calculating technical indicators...")
        indicators = self.calculate_indicators(data)
        
        # Get current values
        current_price = data['close'].iloc[-1]
        self.logger.info(f"Current price: {current_price:.5f}")
        
        # Extract latest indicator values
        latest_indicators = {}
        for key, series in indicators.items():
            if isinstance(series, pd.Series) and len(series) > 0:
                latest_indicators[key] = series.iloc[-1]
        
        self.logger.info(f"Step 2: Evaluating individual indicators...")
        
        # Generate individual signals
        signals = []
        
        # RSI signal
        if 'rsi' in latest_indicators:
            rsi_value = latest_indicators['rsi']
            self.logger.info(f"  RSI Analysis:")
            self.logger.info(f"    - RSI Value: {rsi_value:.2f}")
            self.logger.info(f"    - Overbought threshold: {self.rsi_overbought}")
            self.logger.info(f"    - Oversold threshold: {self.rsi_oversold}")
            
            rsi_signal = get_rsi_signal(
                rsi_value,
                self.rsi_overbought,
                self.rsi_oversold
            )
            
            if rsi_value > self.rsi_overbought:
                self.logger.info(f"    - Signal: SELL (RSI overbought)")
            elif rsi_value < self.rsi_oversold:
                self.logger.info(f"    - Signal: BUY (RSI oversold)")
            else:
                self.logger.info(f"    - Signal: NEUTRAL (RSI in normal range)")
            
            signals.append(rsi_signal)
        
        # MACD signal
        if all(k in latest_indicators for k in ['macd', 'macd_signal', 'macd_histogram']):
            macd_line = latest_indicators['macd']
            signal_line = latest_indicators['macd_signal']
            histogram = latest_indicators['macd_histogram']
            
            self.logger.info(f"  MACD Analysis:")
            self.logger.info(f"    - MACD Line: {macd_line:.5f}")
            self.logger.info(f"    - Signal Line: {signal_line:.5f}")
            self.logger.info(f"    - Histogram: {histogram:.5f}")
            
            macd_signal = get_macd_signal(macd_line, signal_line, histogram)
            
            if macd_line > signal_line and histogram > 0:
                self.logger.info(f"    - Signal: BUY (MACD above signal, positive histogram)")
            elif macd_line < signal_line and histogram < 0:
                self.logger.info(f"    - Signal: SELL (MACD below signal, negative histogram)")
            else:
                self.logger.info(f"    - Signal: NEUTRAL (No clear MACD crossover)")
            
            signals.append(macd_signal)
        
        # EMA crossover signal
        if 'ema_20' in latest_indicators and 'ema_50' in latest_indicators:
            if len(data) >= 2:
                ema_20 = latest_indicators['ema_20']
                ema_50 = latest_indicators['ema_50']
                prev_ema_20 = indicators['ema_20'].iloc[-2]
                prev_ema_50 = indicators['ema_50'].iloc[-2]
                
                self.logger.info(f"  EMA Crossover Analysis:")
                self.logger.info(f"    - EMA 20: {ema_20:.5f} (prev: {prev_ema_20:.5f})")
                self.logger.info(f"    - EMA 50: {ema_50:.5f} (prev: {prev_ema_50:.5f})")
                
                ma_signal = get_ma_crossover_signal(ema_20, ema_50, prev_ema_20, prev_ema_50)
                
                if prev_ema_20 <= prev_ema_50 and ema_20 > ema_50:
                    self.logger.info(f"    - Signal: BUY (Golden cross - EMA 20 crossed above EMA 50)")
                elif prev_ema_20 >= prev_ema_50 and ema_20 < ema_50:
                    self.logger.info(f"    - Signal: SELL (Death cross - EMA 20 crossed below EMA 50)")
                elif ema_20 > ema_50:
                    self.logger.info(f"    - Signal: NEUTRAL (EMA 20 above EMA 50, no recent cross)")
                elif ema_20 < ema_50:
                    self.logger.info(f"    - Signal: NEUTRAL (EMA 20 below EMA 50, no recent cross)")
                else:
                    self.logger.info(f"    - Signal: NEUTRAL (EMAs aligned)")
                
                signals.append(ma_signal)
        
        # ADX signal
        if all(k in latest_indicators for k in ['adx', 'plus_di', 'minus_di']):
            adx = latest_indicators['adx']
            plus_di = latest_indicators['plus_di']
            minus_di = latest_indicators['minus_di']
            
            self.logger.info(f"  ADX Trend Strength Analysis:")
            self.logger.info(f"    - ADX: {adx:.2f} (threshold: {self.adx_threshold})")
            self.logger.info(f"    - +DI: {plus_di:.2f}")
            self.logger.info(f"    - -DI: {minus_di:.2f}")
            
            adx_signal = get_adx_signal(adx, plus_di, minus_di, self.adx_threshold)
            
            if adx >= self.adx_threshold:
                if plus_di > minus_di:
                    self.logger.info(f"    - Signal: BUY (Strong uptrend: ADX>{self.adx_threshold}, +DI>{minus_di:.2f})")
                else:
                    self.logger.info(f"    - Signal: SELL (Strong downtrend: ADX>{self.adx_threshold}, -DI>{plus_di:.2f})")
            else:
                self.logger.info(f"    - Signal: NEUTRAL (Weak trend: ADX<{self.adx_threshold})")
            
            signals.append(adx_signal)
        
        # Bollinger Bands signal
        if all(k in latest_indicators for k in ['bb_upper', 'bb_lower', 'bb_middle']):
            bb_upper = latest_indicators['bb_upper']
            bb_lower = latest_indicators['bb_lower']
            bb_middle = latest_indicators['bb_middle']
            
            self.logger.info(f"  Bollinger Bands Analysis:")
            self.logger.info(f"    - Upper Band: {bb_upper:.5f}")
            self.logger.info(f"    - Middle Band: {bb_middle:.5f}")
            self.logger.info(f"    - Lower Band: {bb_lower:.5f}")
            self.logger.info(f"    - Current Price: {current_price:.5f}")
            
            bb_signal = get_bollinger_signal(current_price, bb_upper, bb_lower, bb_middle)
            
            if current_price <= bb_lower:
                self.logger.info(f"    - Signal: BUY (Price at/below lower band - oversold)")
            elif current_price >= bb_upper:
                self.logger.info(f"    - Signal: SELL (Price at/above upper band - overbought)")
            else:
                distance_to_upper = ((bb_upper - current_price) / (bb_upper - bb_lower)) * 100
                distance_to_lower = ((current_price - bb_lower) / (bb_upper - bb_lower)) * 100
                self.logger.info(f"    - Signal: NEUTRAL (Price in middle: {distance_to_lower:.1f}% from lower, {distance_to_upper:.1f}% from upper)")
            
            signals.append(bb_signal)
        
        # OBV signal
        if 'obv' in indicators and len(indicators['obv']) >= 3:
            obv_current = indicators['obv'].iloc[-1]
            obv_prev = indicators['obv'].iloc[-2]
            price_current = data['close'].iloc[-1]
            price_prev = data['close'].iloc[-2]
            
            self.logger.info(f"  OBV (On-Balance Volume) Analysis:")
            self.logger.info(f"    - OBV Current: {obv_current:.0f}")
            self.logger.info(f"    - OBV Previous: {obv_prev:.0f}")
            self.logger.info(f"    - OBV Change: {obv_current - obv_prev:.0f}")
            
            obv_signal = get_obv_signal(indicators['obv'], data['close'])
            
            if obv_current > obv_prev and price_current > price_prev:
                self.logger.info(f"    - Signal: BUY (OBV and price both rising - volume confirms uptrend)")
            elif obv_current < obv_prev and price_current < price_prev:
                self.logger.info(f"    - Signal: SELL (OBV and price both falling - volume confirms downtrend)")
            else:
                self.logger.info(f"    - Signal: NEUTRAL (OBV/price divergence or no clear trend)")
            
            signals.append(obv_signal)
        
        # Combine signals
        self.logger.info(f"Step 3: Combining signals...")
        self.logger.info(f"  Total signals collected: {len(signals)}")
        
        direction = self.combine_signals(signals)
        strength = self.calculate_signal_strength(signals)
        
        buy_signals = sum(1 for s in signals if s == 1)
        sell_signals = sum(1 for s in signals if s == -1)
        neutral_signals = sum(1 for s in signals if s == 0)
        
        self.logger.info(f"  Signal breakdown: BUY={buy_signals}, SELL={sell_signals}, NEUTRAL={neutral_signals}")
        self.logger.info(f"  Combined direction: {direction} (1=BUY, -1=SELL, 0=NEUTRAL)")
        self.logger.info(f"  Signal strength: {strength:.2f}")
        
        # Calculate stop loss and take profit
        atr = latest_indicators.get('atr', current_price * 0.01)
        self.logger.info(f"Step 4: Calculating risk management levels...")
        self.logger.info(f"  ATR (Average True Range): {atr:.5f}")
        
        stop_loss = self.calculate_stop_loss(current_price, direction, atr, multiplier=2.0)
        take_profit = self.calculate_take_profit(
            current_price, stop_loss, direction,
            risk_reward=self.config.get('risk', {}).get('min_risk_reward', 2.0)
        )
        
        if direction != 0:
            self.logger.info(f"  Entry Price: {current_price:.5f}")
            self.logger.info(f"  Stop Loss: {stop_loss:.5f} (ATR * 2.0)")
            self.logger.info(f"  Take Profit: {take_profit:.5f}")
            
            if direction == 1:
                risk_pips = current_price - stop_loss
                reward_pips = take_profit - current_price
            else:
                risk_pips = stop_loss - current_price
                reward_pips = current_price - take_profit
            
            rr_ratio = reward_pips / risk_pips if risk_pips > 0 else 0
            self.logger.info(f"  Risk: {risk_pips:.5f} pips")
            self.logger.info(f"  Reward: {reward_pips:.5f} pips")
            self.logger.info(f"  Risk/Reward Ratio: 1:{rr_ratio:.2f}")
        
        # Generate reason
        reason = self.get_signal_reason(latest_indicators, direction)
        
        # Create signal
        signal = Signal(
            symbol=symbol,
            direction=direction,
            strength=strength,
            entry_price=current_price,
            stop_loss=stop_loss if direction != 0 else None,
            take_profit=take_profit if direction != 0 else None,
            reason=reason,
            indicators=latest_indicators
        )
        
        # Log final decision
        self.logger.info(f"=" * 80)
        if direction == 1:
            self.logger.info(f"FINAL DECISION: BUY SIGNAL for {symbol}")
            self.logger.info(f"  Reason: {reason}")
            self.logger.info(f"  Strength: {strength:.2f}")
            self.logger.info(f"  Entry: {current_price:.5f}, SL: {stop_loss:.5f}, TP: {take_profit:.5f}")
        elif direction == -1:
            self.logger.info(f"FINAL DECISION: SELL SIGNAL for {symbol}")
            self.logger.info(f"  Reason: {reason}")
            self.logger.info(f"  Strength: {strength:.2f}")
            self.logger.info(f"  Entry: {current_price:.5f}, SL: {stop_loss:.5f}, TP: {take_profit:.5f}")
        else:
            self.logger.info(f"FINAL DECISION: NO SIGNAL for {symbol}")
            self.logger.info(f"  Reason: {reason}")
        self.logger.info(f"=" * 80)
        
        return signal
