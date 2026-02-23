# 🔧 ML Training Scripts - Import Fix

## Issue

The ML training scripts had an import error:
```
ImportError: cannot import name 'load_config' from 'src.utils.config_loader'
```

## Root Cause

The training scripts were trying to import `load_config` as a function, but `config_loader.py` uses a `ConfigLoader` class instead.

## Fix Applied

Updated all 6 training scripts to use the correct import:

### Before (Incorrect)
```python
from src.utils.config_loader import load_config

config = load_config()
```

### After (Correct)
```python
from src.utils.config_loader import ConfigLoader

config = ConfigLoader()
```

## Files Fixed

1. `ml_training/1_extract_data.py` ✅
2. `ml_training/2_prepare_features.py` ✅
3. `ml_training/3_train_xgboost.py` ✅
4. `ml_training/4_train_lstm.py` ✅
5. `ml_training/5_train_ensemble.py` ✅
6. `ml_training/6_evaluate_models.py` ✅

## How to Use ConfigLoader

```python
from src.utils.config_loader import ConfigLoader

# Initialize
config = ConfigLoader()

# Get config values
symbols = config.get('trading.symbols', ['XAUUSD'])
timeframe = config.get('trading.timeframe', 'M30')
risk = config.get('risk.risk_percentage', 1.0)

# Access nested config
ml_config = config.get('ml', {})
xgb_config = config.get('ml.xgboost', {})

# Get environment variables
mt5_login = config.get_env('MT5_LOGIN')

# Access raw config dict
raw_config = config.config
```

## Testing

Now you can run the training scripts:

```bash
# Extract data
python ml_training/1_extract_data.py

# Prepare features
python ml_training/2_prepare_features.py

# Train models
python ml_training/3_train_xgboost.py
python ml_training/4_train_lstm.py

# Test ensemble
python ml_training/5_train_ensemble.py

# Evaluate all models
python ml_training/6_evaluate_models.py
```

## Summary

✅ All training scripts fixed
✅ Correct ConfigLoader usage
✅ Ready to train ML models

The scripts should now work without import errors!
