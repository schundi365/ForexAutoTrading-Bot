"""
Model trainer for ML models
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional
import logging
from pathlib import Path

from src.ml.features.feature_engineer import FeatureEngineer
from src.ml.models.xgboost_model import XGBoostModel
from src.ml.models.lstm_model import LSTMModel
from src.ml.models.ensemble_model import EnsembleModel


class ModelTrainer:
    """Train and evaluate ML models"""
    
    def __init__(self, config: Dict = None, logger: Optional[logging.Logger] = None):
        """
        Initialize model trainer
        
        Args:
            config: Training configuration
            logger: Logger instance
        """
        self.config = config or {}
        self.logger = logger or logging.getLogger(__name__)
        
        self.feature_engineer = FeatureEngineer(config)
        self.xgboost_model = None
        self.lstm_model = None
        self.ensemble_model = None
    
    def prepare_data(self, data: pd.DataFrame) -> Dict:
        """
        Prepare data for training
        
        Args:
            data: Raw OHLCV data
            
        Returns:
            Dictionary with prepared data
        """
        self.logger.info("Preparing data for training...")
        
        # Create features
        features = self.feature_engineer.create_features(data)
        
        # Create labels (1 if price goes up, 0 if down)
        labels = self.feature_engineer.create_labels(features, forward_periods=1)
        
        # Align features and labels
        features = features.iloc[:-1]  # Remove last row (no label)
        labels = labels.iloc[:-1]
        
        # Remove any remaining NaN
        valid_idx = ~(features.isna().any(axis=1) | labels.isna())
        features = features[valid_idx]
        labels = labels[valid_idx]
        
        self.logger.info(f"Prepared {len(features)} samples with {len(features.columns)} features")
        
        # Create sequences for LSTM
        feature_array = features.values
        sequence_length = self.config.get('ml', {}).get('lstm', {}).get('sequence_length', 60)
        sequences = self.feature_engineer.create_sequences(feature_array, sequence_length)
        
        # Align labels with sequences
        labels_lstm = labels.values[sequence_length:]
        
        return {
            'features': features,
            'labels': labels,
            'sequences': sequences,
            'labels_lstm': labels_lstm
        }
    
    def train_xgboost(self, features: pd.DataFrame, labels: pd.Series) -> Dict:
        """
        Train XGBoost model
        
        Args:
            features: Feature DataFrame
            labels: Target labels
            
        Returns:
            Training metrics
        """
        self.logger.info("Training XGBoost model...")
        
        # Create model
        xgb_config = self.config.get('ml', {}).get('xgboost', {})
        self.xgboost_model = XGBoostModel(xgb_config, self.logger)
        
        # Train
        metrics = self.xgboost_model.train(features, labels)
        
        # Log feature importance
        importance = self.xgboost_model.feature_importance(top_n=10)
        self.logger.info(f"Top 10 features:\n{importance}")
        
        return metrics
    
    def train_lstm(self, sequences: np.ndarray, labels: np.ndarray) -> Dict:
        """
        Train LSTM model
        
        Args:
            sequences: 3D array of sequences
            labels: Target labels
            
        Returns:
            Training metrics
        """
        self.logger.info("Training LSTM model...")
        
        # Create model
        lstm_config = self.config.get('ml', {}).get('lstm', {})
        self.lstm_model = LSTMModel(lstm_config, self.logger)
        
        # Train
        metrics = self.lstm_model.train(sequences, labels)
        
        return metrics
    
    def train_ensemble(self, data_dict: Dict) -> Dict:
        """
        Train ensemble model
        
        Args:
            data_dict: Dictionary with prepared data
            
        Returns:
            Ensemble metrics
        """
        self.logger.info("Creating ensemble model...")
        
        # Create ensemble
        ensemble_config = self.config.get('ml', {}).get('ensemble', {})
        self.ensemble_model = EnsembleModel(ensemble_config, self.logger)
        
        # Add models
        if self.xgboost_model:
            weight = ensemble_config.get('weights', {}).get('xgboost', 0.5)
            self.ensemble_model.add_model('xgboost', self.xgboost_model, weight)
        
        if self.lstm_model:
            weight = ensemble_config.get('weights', {}).get('lstm', 0.5)
            self.ensemble_model.add_model('lstm', self.lstm_model, weight)
        
        # Evaluate ensemble
        X = {
            'xgboost': data_dict['features'],
            'lstm': data_dict['sequences']
        }
        
        predictions = self.ensemble_model.predict(X)
        
        # Calculate metrics
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
        
        labels = data_dict['labels_lstm']
        
        metrics = {
            'accuracy': accuracy_score(labels, predictions),
            'precision': precision_score(labels, predictions, zero_division=0),
            'recall': recall_score(labels, predictions, zero_division=0),
            'f1': f1_score(labels, predictions, zero_division=0)
        }
        
        self.logger.info(f"Ensemble metrics: {metrics}")
        
        return metrics
    
    def save_models(self, output_dir: str = 'data/models'):
        """
        Save all trained models
        
        Args:
            output_dir: Output directory
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if self.xgboost_model:
            xgb_path = output_path / 'xgboost_model.pkl'
            self.xgboost_model.save_model(str(xgb_path))
        
        if self.lstm_model:
            lstm_path = output_path / 'lstm_model.h5'
            self.lstm_model.save_model(str(lstm_path))
        
        self.logger.info(f"Models saved to {output_dir}")
    
    def load_models(self, model_dir: str = 'data/models'):
        """
        Load trained models
        
        Args:
            model_dir: Model directory
        """
        model_path = Path(model_dir)
        
        # Load XGBoost
        xgb_path = model_path / 'xgboost_model.pkl'
        if xgb_path.exists():
            xgb_config = self.config.get('ml', {}).get('xgboost', {})
            self.xgboost_model = XGBoostModel(xgb_config, self.logger)
            self.xgboost_model.load_model(str(xgb_path))
        
        # Load LSTM
        lstm_path = model_path / 'lstm_model.h5'
        if lstm_path.exists():
            lstm_config = self.config.get('ml', {}).get('lstm', {})
            self.lstm_model = LSTMModel(lstm_config, self.logger)
            self.lstm_model.load_model(str(lstm_path))
        
        self.logger.info(f"Models loaded from {model_dir}")
