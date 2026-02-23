"""
Train LSTM model
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
import numpy as np
import logging

from src.ml.models.lstm_model import LSTMModel
from src.ml.features.feature_engineer import FeatureEngineer
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger


def train_lstm(features_file):
    """
    Train LSTM model
    
    Args:
        features_file: Features CSV file
    """
    logger = logging.getLogger(__name__)
    logger.info(f"Training LSTM on {features_file}")
    
    # Load features
    data = pd.read_csv(features_file)
    logger.info(f"Loaded {len(data)} samples")
    
    # Split features and labels
    X = data.drop('label', axis=1)
    y = data['label']
    
    # Remove non-numeric columns (like 'time')
    non_numeric_cols = X.select_dtypes(include=['object', 'datetime64']).columns.tolist()
    if non_numeric_cols:
        logger.info(f"Removing non-numeric columns: {non_numeric_cols}")
        X = X.drop(columns=non_numeric_cols)
    
    # Ensure all remaining columns are numeric
    X = X.select_dtypes(include=['int64', 'float64', 'int32', 'float32', 'bool'])
    
    logger.info(f"Training with {len(X.columns)} features")
    
    # Convert to numpy array
    X = X.values
    y = y.values
    
    # Load config
    config = ConfigLoader()
    lstm_config = config.get('ml', {}).get('lstm', {})
    sequence_length = lstm_config.get('sequence_length', 60)
    
    # Create sequences
    feature_engineer = FeatureEngineer(config.config)
    sequences = feature_engineer.create_sequences(X, sequence_length)
    labels = y[sequence_length:]
    
    logger.info(f"Created {len(sequences)} sequences of length {sequence_length}")
    
    # Create and train model
    model = LSTMModel(lstm_config, logger)
    metrics = model.train(sequences, labels, test_size=0.2)
    
    # Log results
    logger.info(f"Training metrics:")
    for metric, value in metrics.items():
        logger.info(f"  {metric}: {value:.4f}")
    
    # Save model
    model_path = 'data/models/lstm_model.h5'
    model.save_model(model_path)
    logger.info(f"Model saved to {model_path}")


if __name__ == '__main__':
    # Setup logging
    logger = setup_logger('lstm_training', 'logs/lstm_training.log')
    
    # Find features file
    training_dir = Path('data/training')
    features_files = list(training_dir.glob('*_features.csv'))
    
    if not features_files:
        logger.error("No features files found. Run 2_prepare_features.py first.")
        sys.exit(1)
    
    # Train on first file
    train_lstm(str(features_files[0]))
