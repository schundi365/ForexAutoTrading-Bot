"""
Create and test ensemble model
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
import numpy as np
import logging

from src.ml.models.xgboost_model import XGBoostModel
from src.ml.models.lstm_model import LSTMModel
from src.ml.models.ensemble_model import EnsembleModel
from src.ml.features.feature_engineer import FeatureEngineer
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger


def test_ensemble(features_file):
    """
    Test ensemble model
    
    Args:
        features_file: Features CSV file
    """
    logger = logging.getLogger(__name__)
    logger.info(f"Testing ensemble on {features_file}")
    
    # Load config
    config = ConfigLoader()
    
    # Load models
    logger.info("Loading trained models...")
    
    xgb_config = config.get('ml', {}).get('xgboost', {})
    xgb_model = XGBoostModel(xgb_config, logger)
    xgb_model.load_model('data/models/xgboost_model.pkl')
    
    lstm_config = config.get('ml', {}).get('lstm', {})
    lstm_model = LSTMModel(lstm_config, logger)
    lstm_model.load_model('data/models/lstm_model.h5')
    
    # Load features
    data = pd.read_csv(features_file)
    logger.info(f"Loaded {len(data)} samples")
    
    # Prepare data
    X_df = data.drop('label', axis=1)
    y = data['label']
    
    # Remove non-numeric columns (like 'time')
    non_numeric_cols = X_df.select_dtypes(include=['object', 'datetime64']).columns.tolist()
    if non_numeric_cols:
        logger.info(f"Removing non-numeric columns: {non_numeric_cols}")
        X_df = X_df.drop(columns=non_numeric_cols)
    
    # Ensure all remaining columns are numeric
    X_df = X_df.select_dtypes(include=['int64', 'float64', 'int32', 'float32', 'bool'])
    
    logger.info(f"Using {len(X_df.columns)} features")
    
    X_array = X_df.values
    y = y.values
    
    # Create sequences for LSTM
    sequence_length = lstm_config.get('sequence_length', 60)
    feature_engineer = FeatureEngineer(config.config)
    sequences = feature_engineer.create_sequences(X_array, sequence_length)
    
    # Align data
    X_df_aligned = X_df.iloc[sequence_length:]
    y_aligned = y[sequence_length:]
    
    # Create ensemble
    ensemble_config = config.get('ml', {}).get('ensemble', {})
    ensemble = EnsembleModel(ensemble_config, logger)
    
    # Add models with weights
    weights = ensemble_config.get('weights', {})
    ensemble.add_model('xgboost', xgb_model, weights.get('xgboost', 0.5))
    ensemble.add_model('lstm', lstm_model, weights.get('lstm', 0.5))
    
    # Test ensemble
    X = {
        'xgboost': X_df_aligned,
        'lstm': sequences
    }
    
    predictions = ensemble.predict(X)
    
    # Calculate metrics
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    
    metrics = {
        'accuracy': accuracy_score(y_aligned, predictions),
        'precision': precision_score(y_aligned, predictions, zero_division=0),
        'recall': recall_score(y_aligned, predictions, zero_division=0),
        'f1': f1_score(y_aligned, predictions, zero_division=0)
    }
    
    logger.info(f"Ensemble metrics:")
    for metric, value in metrics.items():
        logger.info(f"  {metric}: {value:.4f}")
    
    # Test individual models
    logger.info("\nIndividual model predictions:")
    individual_preds = ensemble.get_model_predictions(X)
    for name, preds in individual_preds.items():
        acc = accuracy_score(y_aligned, preds)
        logger.info(f"  {name}: {acc:.4f}")
    
    # Agreement
    agreement = ensemble.evaluate_agreement(X)
    logger.info(f"\nModel agreement: {agreement:.2%}")


if __name__ == '__main__':
    # Setup logging
    logger = setup_logger('ensemble_testing', 'logs/ensemble_testing.log')
    
    # Find features file
    training_dir = Path('data/training')
    features_files = list(training_dir.glob('*_features.csv'))
    
    if not features_files:
        logger.error("No features files found. Run 2_prepare_features.py first.")
        sys.exit(1)
    
    # Test ensemble
    test_ensemble(str(features_files[0]))
