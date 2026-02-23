"""
Machine Learning strategy for GEM Trading V2
Uses trained ML models for signal generation
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional
import logging
from pathlib import Path

from src.strategies.base_strategy import BaseStrategy, Signal
from src.ml.features.feature_engineer import FeatureEngineer
from src.ml.models.xgboost_model import XGBoostModel
from src.ml.models.lstm_model import LSTMModel
from src.ml.models.ensemble_model import EnsembleModel


class MLStrategy(BaseStrategy):
    """Machine learning based trading strategy"""
    
    def __init__(self, config: Dict, logger: Optional[logging.Logger] = None):
        """
        Initialize ML strategy
        
        Args:
            config: Strategy configuration
            logger: Logger instance
        """
        super().__init__(config, logger)
        
        self.feature_engineer = FeatureEngineer(config)
        
        # Load ML models
        self.use_xgboost = config.get('ml', {}).get('use_xgboost', True)
        self.use_lstm = config.get('ml', {}).get('use_lstm', True)
        self.use_ensemble = config.get('ml', {}).get('use_ensemble', True)
        
        self.xgboost_model = None
        self.lstm_model = None
        self.ensemble_model = None
        
        self._load_models()
    
    def _load_models(self):
        """Load trained ML models"""
        try:
            model_dir = Path('data/models')
            
            # Load XGBoost
            if self.use_xgboost:
                xgb_path = model_dir / 'xgboost_model.pkl'
                if xgb_path.exists():
                    xgb_config = self.config.get('ml', {}).get('xgboost', {})
                    self.xgboost_model = XGBoostModel(xgb_config, self.logger)
                    self.xgboost_model.load_model(str(xgb_path))
                    self.logger.info("XGBoost model loaded")
                else:
                    self.logger.warning(f"XGBoost model not found at {xgb_path}")
            
            # Load LSTM
            if self.use_lstm:
                lstm_path = model_dir / 'lstm_model.h5'
                if lstm_path.exists():
                    lstm_config = self.config.get('ml', {}).get('lstm', {})
                    self.lstm_model = LSTMModel(lstm_config, self.logger)
                    self.lstm_model.load_model(str(lstm_path))
                    self.logger.info("LSTM model loaded")
                else:
                    self.logger.warning(f"LSTM model not found at {lstm_path}")
            
            # Create ensemble
            if self.use_ensemble and (self.xgboost_model or self.lstm_model):
                ensemble_config = self.config.get('ml', {}).get('ensemble', {})
                self.ensemble_model = EnsembleModel(ensemble_config, self.logger)
                
                weights = ensemble_config.get('weights', {})
                if self.xgboost_model:
                    self.ensemble_model.add_model('xgboost', self.xgboost_model, weights.get('xgboost', 0.5))
                if self.lstm_model:
                    self.ensemble_model.add_model('lstm', self.lstm_model, weights.get('lstm', 0.5))
                
                self.logger.info("Ensemble model created")
        
        except Exception as e:
            self.logger.error(f"Error loading ML models: {e}")
    
    def analyze(self, data: pd.DataFrame, symbol: str) -> Signal:
        """
        Analyze market data using ML models
        
        Args:
            data: OHLCV DataFrame
            symbol: Symbol name
            
        Returns:
            Trading signal
        """
        # Check if models are loaded
        if not (self.xgboost_model or self.lstm_model):
            self.logger.warning("No ML models loaded. Returning neutral signal.")
            return Signal(
                symbol=symbol,
                direction=0,
                strength=0.0,
                entry_price=data['close'].iloc[-1],
                reason="No ML models available"
            )
        
        try:
            # Create features
            features = self.feature_engineer.create_features(data)
            
            if len(features) == 0:
                return Signal(
                    symbol=symbol,
                    direction=0,
                    strength=0.0,
                    entry_price=data['close'].iloc[-1],
                    reason="Insufficient data for features"
                )
            
            # Get current price
            current_price = data['close'].iloc[-1]
            
            # Prepare data for prediction
            X_df = features.drop('label', axis=1, errors='ignore')
            X_array = X_df.values
            
            # Get predictions
            if self.use_ensemble and self.ensemble_model:
                # Use ensemble
                X_dict = {}
                
                if self.xgboost_model:
                    X_dict['xgboost'] = X_df.iloc[[-1]]  # Last row
                
                if self.lstm_model:
                    sequence_length = self.config.get('ml', {}).get('lstm', {}).get('sequence_length', 60)
                    if len(X_array) >= sequence_length:
                        sequence = X_array[-sequence_length:].reshape(1, sequence_length, -1)
                        X_dict['lstm'] = sequence
                
                if X_dict:
                    prediction = self.ensemble_model.predict(X_dict)[0]
                    confidence = self.ensemble_model.predict_proba(X_dict)[0]
                else:
                    prediction = 0
                    confidence = 0.5
            
            elif self.xgboost_model:
                # Use XGBoost only
                X_last = X_df.iloc[[-1]]
                prediction = self.xgboost_model.predict(X_last)[0]
                proba = self.xgboost_model.predict_proba(X_last)[0]
                confidence = proba[1] if prediction == 1 else proba[0]
            
            elif self.lstm_model:
                # Use LSTM only
                sequence_length = self.config.get('ml', {}).get('lstm', {}).get('sequence_length', 60)
                if len(X_array) >= sequence_length:
                    sequence = X_array[-sequence_length:].reshape(1, sequence_length, -1)
                    prediction = self.lstm_model.predict(sequence)[0]
                    confidence = self.lstm_model.predict_proba(sequence)[0][0]
                else:
                    prediction = 0
                    confidence = 0.5
            
            else:
                prediction = 0
                confidence = 0.5
            
            # Convert prediction to direction
            direction = 1 if prediction == 1 else -1
            strength = abs(confidence - 0.5) * 2  # Scale to 0-1
            
            # Calculate stop loss and take profit
            atr = self._calculate_atr(data)
            stop_loss = self.calculate_stop_loss(current_price, direction, atr, multiplier=2.0)
            take_profit = self.calculate_take_profit(
                current_price, stop_loss, direction,
                risk_reward=self.config.get('risk', {}).get('min_risk_reward', 2.0)
            )
            
            # Create signal
            signal = Signal(
                symbol=symbol,
                direction=direction,
                strength=strength,
                entry_price=current_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                reason=f"ML prediction: {'BUY' if direction == 1 else 'SELL'} (confidence: {confidence:.2f})",
                indicators={'ml_confidence': confidence, 'ml_prediction': prediction}
            )
            
            if direction != 0:
                self.logger.info(
                    f"ML signal for {symbol}: Direction={direction}, "
                    f"Confidence={confidence:.2f}, Strength={strength:.2f}"
                )
            
            return signal
        
        except Exception as e:
            self.logger.error(f"Error in ML analysis: {e}")
            return Signal(
                symbol=symbol,
                direction=0,
                strength=0.0,
                entry_price=data['close'].iloc[-1],
                reason=f"ML analysis error: {str(e)}"
            )
    
    def _calculate_atr(self, data: pd.DataFrame, period: int = 14) -> float:
        """Calculate ATR for stop loss/take profit"""
        from src.indicators.volatility import calculate_atr
        atr = calculate_atr(data['high'], data['low'], data['close'], period)
        return atr.iloc[-1] if len(atr) > 0 else data['close'].iloc[-1] * 0.01
    
    def calculate_indicators(self, data: pd.DataFrame) -> Dict:
        """
        Calculate ML features as indicators
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Dictionary of ML features/indicators
        """
        try:
            # Create features using feature engineer
            features = self.feature_engineer.create_features(data)
            
            if len(features) == 0:
                return {}
            
            # Get last row of features
            last_features = features.iloc[-1].to_dict()
            
            # Remove label if present
            last_features.pop('label', None)
            
            return last_features
        
        except Exception as e:
            self.logger.error(f"Error calculating ML indicators: {e}")
            return {}
