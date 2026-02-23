"""
Train XGBoost model
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
import logging

from src.ml.models.xgboost_model import XGBoostModel
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger


def train_xgboost(features_file):
    """
    Train XGBoost model
    
    Args:
        features_file: Features CSV file
    """
    logger = logging.getLogger(__name__)
    logger.info(f"Training XGBoost on {features_file}")
    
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
    
    # Load config
    config = ConfigLoader()
    xgb_config = config.get('ml', {}).get('xgboost', {})
    
    # Create and train model
    model = XGBoostModel(xgb_config, logger)
    metrics = model.train(X, y, test_size=0.2)
    
    # Log results
    logger.info(f"Training metrics:")
    for metric, value in metrics.items():
        logger.info(f"  {metric}: {value:.4f}")
    
    # Feature importance
    importance = model.feature_importance(top_n=20)
    logger.info(f"Top 20 features:\n{importance}")
    
    # Save model
    model_path = 'data/models/xgboost_model.pkl'
    model.save_model(model_path)
    logger.info(f"Model saved to {model_path}")


if __name__ == '__main__':
    # Setup logging
    logger = setup_logger('xgboost_training', 'logs/xgboost_training.log')
    
    # Find features file
    training_dir = Path('data/training')
    features_files = list(training_dir.glob('*_features.csv'))
    
    if not features_files:
        logger.error("No features files found. Run 2_prepare_features.py first.")
        sys.exit(1)
    
    # Train on first file (or combine multiple)
    train_xgboost(str(features_files[0]))
