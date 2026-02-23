"""
Real-time tick-based trading bot for GEM Trading V2
Optimized for scalping with immediate tick response
"""

import time
from typing import Optional, Dict, Set
from datetime import datetime, timedelta
import logging
import MetaTrader5 as mt5

from src.data.mt5_connector import MT5Connector
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger
from src.utils.helpers import timeframe_to_mt5
from src.core.order_manager import OrderManager
from src.core.position_manager import PositionManager
from src.core.risk_manager import RiskManager
from src.strategies.technical_strategy import TechnicalStrategy
from src.strategies.ml_strategy import MLStrategy
from src.strategies.ensemble_strategy import EnsembleStrategy
from src.analysis.multi_timeframe import MultiTimeframeAnalyzer
from src.analysis.pattern_recognition import PatternRecognizer
from src.analysis.market_regime import MarketRegimeDetector
from src.risk.volatility_sizer import VolatilitySizer
from src.utils.notifications import NotificationManager
from src.data.database import DatabaseManager


class RealtimeTradingBot:
    """Real-time tick-based trading bot for scalping"""
    
    def __init__(self, config_path: str = "config/default_config.yaml"):
        """
        Initialize real-time trading bot
        
        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        self.config = ConfigLoader(config_path)
        
        # Setup logger
        self.logger = setup_logger(
            name="RealtimeBot",
            log_file=self.config.get('logging.file', 'logs/trading.log'),
            level=self.config.get('logging.level', 'INFO'),
            console=self.config.get('logging.console', True)
        )
        
        self.logger.info("=" * 60)
        self.logger.info("GEM Trading V2 - Real-Time Bot Initializing")
        self.logger.info("=" * 60)
        
        # Initialize components
        # MT5 connector - will use already logged in terminal (no credentials needed)
        self.mt5 = MT5Connector(
            logger=self.logger,
            auto_connect=True  # Connect to already open MT5
        )
        
        self.order_manager = OrderManager(self.mt5, self.config, self.logger)
        self.position_manager = PositionManager(self.mt5, self.config, self.logger)
        self.risk_manager = RiskManager(self.mt5, self.config, self.logger)
        
        # Initialize strategy based on config
        strategy_type = self.config.get('strategy.type', 'technical')
        self.strategy = self._create_strategy(strategy_type)
        
        # Phase 4: Advanced Features
        self.use_multi_timeframe = self.config.get('multi_timeframe.enabled', False)
        self.use_pattern_recognition = self.config.get('pattern_recognition.enabled', False)
        self.use_market_regime = self.config.get('market_regime.enabled', False)
        self.use_volatility_sizing = self.config.get('volatility_sizing.enabled', False)
        
        if self.use_multi_timeframe:
            mtf_timeframes = self.config.get('multi_timeframe.timeframes', ['M5', 'M15', 'M30'])
            self.multi_timeframe = MultiTimeframeAnalyzer(
                self.mt5, self.strategy, mtf_timeframes, self.config.config, self.logger
            )
            self.logger.info("Multi-timeframe analysis enabled")
        
        if self.use_pattern_recognition:
            self.pattern_recognizer = PatternRecognizer(self.config.config, self.logger)
            self.logger.info("Pattern recognition enabled")
        
        if self.use_market_regime:
            self.regime_detector = MarketRegimeDetector(self.config.config, self.logger)
            self.logger.info("Market regime detection enabled")
        
        if self.use_volatility_sizing:
            self.volatility_sizer = VolatilitySizer(self.risk_manager, self.config.config, self.logger)
            self.logger.info("Volatility-adaptive sizing enabled")
        
        # Phase 6: Production Features
        self.use_notifications = self.config.get('notifications.telegram.enabled', False) or \
                                self.config.get('notifications.email.enabled', False)
        self.use_database = self.config.get('database.enabled', False)
        
        if self.use_notifications:
            self.notification_manager = NotificationManager(self.config.config, self.logger)
            self.logger.info("Notifications enabled")
        
        if self.use_database:
            db_path = self.config.get('database.path', 'data/trading.db')
            self.database = DatabaseManager(db_path, self.logger)
            self.logger.info("Database integration enabled")
        
        # Bot state
        self.running = False
        self.symbols = self.config.get('trading.symbols', ['XAUUSD'])
        self.timeframe = self.config.get('trading.timeframe', 'M30')
        self.historical_bars = self.config.get('data.historical_bars', 500)
        
        # Real-time settings
        self.tick_based = self.config.get('data.tick_based', True)
        self.min_tick_interval = self.config.get('data.min_tick_interval', 0.1)
        self.update_interval = self.config.get('data.update_interval', 1)
        
        # Tick tracking
        self.last_tick_time: Dict[str, float] = {}
        self.last_prices: Dict[str, tuple] = {}
        self.tick_count: Dict[str, int] = {}
        
        # Data cache
        self.data_cache: Dict[str, tuple] = {}  # (data, timestamp)
        self.cache_duration = 5  # Cache data for 5 seconds
        
        mode = "TICK-BASED" if self.tick_based else f"TIME-BASED ({self.update_interval}s)"
        self.logger.info(f"Mode: {mode}")
        self.logger.info(f"Trading symbols: {', '.join(self.symbols)}")
        self.logger.info(f"Timeframe: {self.timeframe}")
        if self.tick_based:
            self.logger.info(f"Min tick interval: {self.min_tick_interval}s")
    
    def start(self):
        """Start the real-time trading bot"""
        self.logger.info("Starting real-time trading bot...")
        
        # Connect to MT5
        if not self.mt5.connect():
            self.logger.error("Failed to connect to MT5")
            return
        
        # Get account info
        account_info = self.mt5.get_account_info()
        if account_info:
            self.logger.info(f"Account: {account_info['login']}")
            self.logger.info(f"Balance: {account_info['balance']} {account_info['currency']}")
            self.logger.info(f"Equity: {account_info['equity']}")
        
        self.running = True
        self.logger.info("Real-time trading bot started successfully")
        self.logger.info("Monitoring ticks in real-time...")
        
        # Main trading loop
        try:
            if self.tick_based:
                self._run_tick_loop()
            else:
                self._run_time_loop()
        except KeyboardInterrupt:
            self.logger.info("Keyboard interrupt received")
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}", exc_info=True)
        finally:
            self.stop()
    
    def stop(self):
        """Stop the trading bot"""
        self.logger.info("Stopping real-time trading bot...")
        self.running = False
        
        # Close all positions if configured
        if self.config.get('trading.close_on_stop', False):
            self.position_manager.close_all_positions()
        
        # Disconnect from MT5
        self.mt5.disconnect()
        
        self.logger.info("Real-time trading bot stopped")
        self.logger.info("=" * 60)
    
    def _run_tick_loop(self):
        """Main tick-based loop - processes every price tick"""
        self.logger.info("Starting TICK-BASED mode (real-time)")
        
        last_status_time = time.time()
        status_interval = 60  # Log status every 60 seconds
        
        while self.running:
            try:
                current_time = time.time()
                
                # Check risk limits periodically
                if not self.risk_manager.check_daily_limits():
                    self.logger.warning("Daily risk limits exceeded - skipping trading")
                    time.sleep(10)
                    continue
                
                # Process each symbol
                for symbol in self.symbols:
                    self._process_tick(symbol, current_time)
                
                # Update positions
                self.position_manager.update_positions()
                
                # Log status periodically
                if current_time - last_status_time >= status_interval:
                    self._log_status()
                    last_status_time = current_time
                
                # Small sleep to prevent CPU overload (but still very fast)
                time.sleep(self.min_tick_interval)
                
            except Exception as e:
                self.logger.error(f"Error in tick loop: {e}", exc_info=True)
                time.sleep(1)
    
    def _run_time_loop(self):
        """Main time-based loop - processes at fixed intervals"""
        self.logger.info(f"Starting TIME-BASED mode ({self.update_interval}s interval)")
        
        while self.running:
            try:
                # Check risk limits
                if not self.risk_manager.check_daily_limits():
                    self.logger.warning("Daily risk limits exceeded - skipping trading")
                    time.sleep(self.update_interval)
                    continue
                
                # Process each symbol
                for symbol in self.symbols:
                    self._process_symbol(symbol)
                
                # Update positions
                self.position_manager.update_positions()
                
                # Log status
                self._log_status()
                
                # Sleep until next update
                time.sleep(self.update_interval)
                
            except Exception as e:
                self.logger.error(f"Error in time loop: {e}", exc_info=True)
                time.sleep(self.update_interval)
    
    def _process_tick(self, symbol: str, current_time: float):
        """
        Process tick for a symbol (real-time)
        
        Args:
            symbol: Symbol to process
            current_time: Current timestamp
        """
        try:
            # Check if we can trade this symbol
            if not self._can_trade_symbol(symbol):
                return
            
            # Get current tick
            tick = mt5.symbol_info_tick(symbol)
            if not tick:
                return
            
            # Check if price changed significantly
            last_price = self.last_prices.get(symbol)
            current_price = (tick.bid, tick.ask)
            
            if last_price:
                # Calculate price change
                price_change = abs(current_price[0] - last_price[0]) / last_price[0]
                
                # Skip if price didn't change much (optimization)
                if price_change < 0.0001:  # 0.01% change threshold
                    return
            
            # Update last price
            self.last_prices[symbol] = current_price
            
            # Check minimum tick interval
            last_tick = self.last_tick_time.get(symbol, 0)
            if current_time - last_tick < self.min_tick_interval:
                return
            
            self.last_tick_time[symbol] = current_time
            
            # Increment tick count
            self.tick_count[symbol] = self.tick_count.get(symbol, 0) + 1
            
            # Get historical data (cached)
            data = self._get_cached_data(symbol)
            if data is None or len(data) < 100:
                return
            
            # Phase 4: Market Regime Check
            if self.use_market_regime:
                regime = self.regime_detector.detect_regime(data)
                if not regime['tradeable']:
                    return
            
            # Generate trading signal
            if self.use_multi_timeframe:
                # Use multi-timeframe analysis
                signal = self.multi_timeframe.analyze(symbol, self.historical_bars)
            else:
                # Use single timeframe
                signal = self.strategy.analyze(data, symbol)
            
            if signal is None:
                return
            
            # Phase 4: Pattern Recognition Confirmation
            if self.use_pattern_recognition and signal.direction != 0:
                patterns = self.pattern_recognizer.detect_all_patterns(data)
                pattern_signal = self.pattern_recognizer.get_pattern_signal(patterns['candlestick'])
                
                # Only trade if patterns confirm the signal
                if pattern_signal != 0 and pattern_signal != signal.direction:
                    return
            
            # Only log significant signals
            if signal.direction != 0 and signal.strength > 0.6:
                self.logger.info(
                    f"[TICK] {symbol} Signal: {signal.direction} "
                    f"(Strength: {signal.strength:.2f}, Price: {current_price[0]:.5f})"
                )
                
                # Save signal to database
                if self.use_database and self.config.get('database.save_signals', True):
                    self.database.save_signal({
                        'timestamp': datetime.now(),
                        'symbol': symbol,
                        'direction': signal.direction,
                        'strength': signal.strength,
                        'entry_price': signal.entry_price,
                        'stop_loss': signal.stop_loss,
                        'take_profit': signal.take_profit,
                        'strategy': self.strategy.name,
                        'reason': signal.reason,
                        'indicators': signal.indicators,
                        'executed': False
                    })
            
            # Validate signal
            if not self.strategy.validate_signal(signal):
                return
            
            # Check filters
            if not self._check_filters(symbol, signal):
                return
            
            # Calculate position size
            if self.use_volatility_sizing:
                # Use volatility-adaptive sizing
                position_size = self.volatility_sizer.calculate_position_size(
                    symbol, data, signal.entry_price, signal.stop_loss
                )
            else:
                # Use standard sizing
                position_size = self.risk_manager.calculate_position_size(
                    symbol, signal.entry_price, signal.stop_loss
                )
            
            if position_size <= 0:
                return
            
            # Execute trade
            self._execute_trade(symbol, signal, position_size)
            
        except Exception as e:
            self.logger.error(f"Error processing tick for {symbol}: {e}")
            
            # Send error notification
            if self.use_notifications:
                self.notification_manager.send_error_alert(f"Error processing tick for {symbol}: {str(e)}")
    
    def _process_symbol(self, symbol: str):
        """
        Process symbol (time-based)
        
        Args:
            symbol: Symbol to process
        """
        try:
            # Check if we can trade this symbol
            if not self._can_trade_symbol(symbol):
                return
            
            # Get historical data
            mt5_timeframe = timeframe_to_mt5(self.timeframe)
            data = self.mt5.get_rates(symbol, mt5_timeframe, self.historical_bars)
            
            if data is None or len(data) < 100:
                self.logger.warning(f"Insufficient data for {symbol}")
                return
            
            # Phase 4: Market Regime Check
            if self.use_market_regime:
                regime = self.regime_detector.detect_regime(data)
                if not regime['tradeable']:
                    self.logger.debug(f"{symbol}: {regime['reason']}")
                    return
                self.logger.debug(f"{symbol}: {regime['reason']}")
            
            # Generate trading signal
            if self.use_multi_timeframe:
                # Use multi-timeframe analysis
                signal = self.multi_timeframe.analyze(symbol, self.historical_bars)
            else:
                # Use single timeframe
                signal = self.strategy.analyze(data, symbol)
            
            if signal is None:
                return
            
            # Phase 4: Pattern Recognition Confirmation
            if self.use_pattern_recognition and signal.direction != 0:
                patterns = self.pattern_recognizer.detect_all_patterns(data)
                pattern_signal = self.pattern_recognizer.get_pattern_signal(patterns['candlestick'])
                
                # Only trade if patterns confirm the signal
                if pattern_signal != 0 and pattern_signal != signal.direction:
                    self.logger.debug(f"{symbol}: Pattern conflicts with signal, skipping")
                    return
            
            # Log signal if generated
            if signal.direction != 0:
                self.logger.info(f"Signal: {signal.reason}")
                
                # Save signal to database
                if self.use_database and self.config.get('database.save_signals', True):
                    self.database.save_signal({
                        'timestamp': datetime.now(),
                        'symbol': symbol,
                        'direction': signal.direction,
                        'strength': signal.strength,
                        'entry_price': signal.entry_price,
                        'stop_loss': signal.stop_loss,
                        'take_profit': signal.take_profit,
                        'strategy': self.strategy.name,
                        'reason': signal.reason,
                        'indicators': signal.indicators,
                        'executed': False
                    })
            
            # Validate signal
            if not self.strategy.validate_signal(signal):
                return
            
            # Check filters
            if not self._check_filters(symbol, signal):
                return
            
            # Calculate position size
            if self.use_volatility_sizing:
                # Use volatility-adaptive sizing
                position_size = self.volatility_sizer.calculate_position_size(
                    symbol, data, signal.entry_price, signal.stop_loss
                )
            else:
                # Use standard sizing
                position_size = self.risk_manager.calculate_position_size(
                    symbol, signal.entry_price, signal.stop_loss
                )
            
            if position_size <= 0:
                self.logger.warning(f"Invalid position size for {symbol}")
                return
            
            # Execute trade
            self._execute_trade(symbol, signal, position_size)
            
        except Exception as e:
            self.logger.error(f"Error processing {symbol}: {e}", exc_info=True)
            
            # Send error notification
            if self.use_notifications:
                self.notification_manager.send_error_alert(f"Error processing {symbol}: {str(e)}")
    
    def _get_cached_data(self, symbol: str):
        """Get cached historical data or fetch new"""
        current_time = time.time()
        
        # Check cache
        if symbol in self.data_cache:
            data, timestamp = self.data_cache[symbol]
            if current_time - timestamp < self.cache_duration:
                return data
        
        # Fetch new data
        mt5_timeframe = timeframe_to_mt5(self.timeframe)
        data = self.mt5.get_rates(symbol, mt5_timeframe, self.historical_bars)
        
        if data is not None:
            self.data_cache[symbol] = (data, current_time)
        
        return data
    
    def _can_trade_symbol(self, symbol: str) -> bool:
        """Check if we can trade a symbol"""
        # Check max positions
        current_positions = len(self.position_manager.get_positions(symbol))
        max_positions = self.config.get('trading.max_positions', 5)
        
        if current_positions >= max_positions:
            return False
        
        # Check trading hours
        if self.config.get('filters.trading_hours.enabled', False):
            current_hour = datetime.now().hour
            allowed_hours = self.config.get('filters.trading_hours.allowed_hours', [])
            if current_hour not in allowed_hours:
                return False
        
        return True
    
    def _check_filters(self, symbol: str, signal) -> bool:
        """Check trading filters"""
        # Spread filter
        if self.config.get('filters.spread.enabled', False):
            symbol_info = self.mt5.get_symbol_info(symbol)
            if symbol_info:
                max_spread = self.config.get(f'filters.spread.max_spread.{symbol}', 50)
                if symbol_info.spread > max_spread:
                    self.logger.debug(f"Spread too high for {symbol}: {symbol_info.spread}")
                    return False
        
        # Validate trade with risk manager
        if not self.risk_manager.validate_trade(
            symbol,
            signal.entry_price,
            signal.stop_loss,
            signal.take_profit
        ):
            return False
        
        return True
    
    def _execute_trade(self, symbol: str, signal, position_size: float):
        """Execute trade based on signal"""
        try:
            comment = f"{self.strategy.name} | {signal.reason[:50]}"
            
            if signal.direction == 1:  # Buy
                ticket = self.order_manager.open_buy(
                    symbol=symbol,
                    volume=position_size,
                    sl=signal.stop_loss,
                    tp=signal.take_profit,
                    comment=comment
                )
            elif signal.direction == -1:  # Sell
                ticket = self.order_manager.open_sell(
                    symbol=symbol,
                    volume=position_size,
                    sl=signal.stop_loss,
                    tp=signal.take_profit,
                    comment=comment
                )
            else:
                return
            
            if ticket:
                self.logger.info(f"Trade executed successfully: Ticket {ticket}")
                
                # Get current price
                tick = mt5.symbol_info_tick(symbol)
                price = tick.ask if signal.direction == 1 else tick.bid
                
                # Send notification
                if self.use_notifications:
                    self.notification_manager.send_trade_alert({
                        'symbol': symbol,
                        'action': 'BUY' if signal.direction == 1 else 'SELL',
                        'price': price,
                        'volume': position_size,
                        'stop_loss': signal.stop_loss,
                        'take_profit': signal.take_profit
                    })
                
                # Save to database
                if self.use_database and self.config.get('database.save_trades', True):
                    self.database.save_trade({
                        'ticket': ticket,
                        'symbol': symbol,
                        'type': 'BUY' if signal.direction == 1 else 'SELL',
                        'volume': position_size,
                        'open_time': datetime.now(),
                        'open_price': price,
                        'stop_loss': signal.stop_loss,
                        'take_profit': signal.take_profit,
                        'magic': self.config.get('trading.magic_number', 123456),
                        'comment': comment,
                        'strategy': self.strategy.name,
                        'reason': signal.reason
                    })
                
                # Update signal as executed
                if self.use_database and self.config.get('database.save_signals', True):
                    self.database.save_signal({
                        'timestamp': datetime.now(),
                        'symbol': symbol,
                        'direction': signal.direction,
                        'strength': signal.strength,
                        'entry_price': signal.entry_price,
                        'stop_loss': signal.stop_loss,
                        'take_profit': signal.take_profit,
                        'strategy': self.strategy.name,
                        'reason': signal.reason,
                        'indicators': signal.indicators,
                        'executed': True
                    })
            else:
                self.logger.error(f"Failed to execute trade for {symbol}")
                
                # Send error notification
                if self.use_notifications:
                    self.notification_manager.send_error_alert(
                        f"Failed to execute {signal.direction} trade for {symbol}"
                    )
                
        except Exception as e:
            self.logger.error(f"Error executing trade: {e}", exc_info=True)
            
            # Send error notification
            if self.use_notifications:
                self.notification_manager.send_error_alert(f"Trade execution error: {str(e)}")
    
    def _log_status(self):
        """Log current bot status"""
        account_info = self.mt5.get_account_info()
        if not account_info:
            return
        
        positions = self.position_manager.get_all_positions()
        
        # Calculate total ticks processed
        total_ticks = sum(self.tick_count.values())
        
        status_msg = (
            f"Status - Balance: {account_info['balance']:.2f}, "
            f"Equity: {account_info['equity']:.2f}, "
            f"Profit: {account_info['profit']:.2f}, "
            f"Positions: {len(positions)}"
        )
        
        if self.tick_based and total_ticks > 0:
            status_msg += f", Ticks: {total_ticks}"
        
        self.logger.info(status_msg)

    def _create_strategy(self, strategy_type: str):
        """
        Create strategy based on type
        
        Args:
            strategy_type: Strategy type (technical, ml, ensemble)
            
        Returns:
            Strategy instance
        """
        if strategy_type == 'technical':
            self.logger.info("Using Technical Strategy")
            return TechnicalStrategy(self.config.config, self.logger)
        elif strategy_type == 'ml':
            self.logger.info("Using ML Strategy")
            return MLStrategy(self.config.config, self.logger)
        elif strategy_type == 'ensemble':
            self.logger.info("Using Ensemble Strategy (Technical + ML)")
            return EnsembleStrategy(self.config.config, self.logger)
        else:
            self.logger.warning(f"Unknown strategy type '{strategy_type}', using Technical")
            return TechnicalStrategy(self.config.config, self.logger)
