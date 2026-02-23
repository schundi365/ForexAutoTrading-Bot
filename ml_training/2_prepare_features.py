"""
Prepare features from raw data
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
import logging

from src.ml.features.feature_engineer import FeatureEngineer
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger


def prepare_features(input_file, output_file):
    """
    Prepare features from raw data
    
    Args:
        input_file: Input CSV file
        output_file: Output CSV file
    """
    logger = logging.getLogger(__name__)
    logger.info(f"Preparing features from {input_file}")
    
    # Load raw data
    data = pd.read_csv(input_file)
    logger.info(f"Loaded {len(data)} bars")
    
    # Create feature engineer
    config = ConfigLoader()
    feature_engineer = FeatureEngineer(config.config)
    
    # Create features
    features = feature_engineer.create_features(data)
    logger.info(f"Created {len(features.columns)} features")
    
    # Create labels
    labels = feature_engineer.create_labels(features, forward_periods=1)
    features['label'] = labels
    
    # Remove NaN
    features = features.dropna()
    logger.info(f"Final dataset: {len(features)} samples")
    
    # Save
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    features.to_csv(output_file, index=False)
    
    logger.info(f"Features saved to {output_file}")
    
    # Print statistics
    logger.info(f"Label distribution:\n{features['label'].value_counts()}")
    logger.info(f"Label balance: {features['label'].mean():.2%}")


if __name__ == '__main__':
    # Setup logging
    logger = setup_logger('feature_preparation', 'logs/feature_preparation.log')
    
    # Process all training files
    training_dir = Path('data/training')
    
    for input_file in training_dir.glob('*_*.csv'):
        if 'features' in input_file.name:
            continue
        
        output_file = input_file.parent / f"{input_file.stem}_features.csv"
        
        try:
            prepare_features(str(input_file), str(output_file))
        except Exception as e:
            logger.error(f"Error processing {input_file}: {e}")
