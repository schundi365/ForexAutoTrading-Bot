# ✅ Fixed: Abstract Method Error

## Error

```
TypeError: Can't instantiate abstract class EnsembleStrategy without an implementation for abstract method 'calculate_indicators'
```

## Root Cause

The `BaseStrategy` abstract class requires all subclasses to implement the `calculate_indicators` method. Both `EnsembleStrategy` and `MLStrategy` were missing this implementation.

## Solution

### 1. Fixed `EnsembleStrategy`

**File:** `src/strategies/ensemble_strategy.py`

**Added Method:**
```python
def calculate_indicators(self, data: pd.DataFrame) -> Dict:
    """
    Calculate indicators from sub-strategies
    
    Args:
        data: OHLCV DataFrame
        
    Returns:
        Combined indicators from all strategies
    """
    # Get indicators from technical strategy
    technical_indicators = self.technical_strategy.calculate_indicators(data)
    
    # Get indicators from ML strategy
    ml_indicators = self.ml_strategy.calculate_indicators(data)
    
    # Combine indicators
    combined = {
        'technical': technical_indicators,
        'ml': ml_indicators
    }
    
    return combined
```

### 2. Fixed `MLStrategy`

**File:** `src/strategies/ml_strategy.py`

**Added Method:**
```python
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
```

## Verification

### Test Command
```bash
python -c "from src.strategies.ensemble_strategy import EnsembleStrategy; from src.utils.config_loader import ConfigLoader; from src.utils.logger import setup_logger; config = ConfigLoader(); logger = setup_logger('Test', 'logs/test.log'); strategy = EnsembleStrategy(config.config, logger); print('✅ EnsembleStrategy instantiated successfully')"
```

### Test Result
```
✅ EnsembleStrategy instantiated successfully
Exit Code: 0
```

## Files Modified

1. `src/strategies/ensemble_strategy.py` - Added `calculate_indicators` method
2. `src/strategies/ml_strategy.py` - Added `calculate_indicators` method

## Status

✅ **Fixed** - Both strategies now properly implement the abstract method and can be instantiated without errors.

## Next Steps

The bot should now start successfully with the ensemble strategy:

```bash
python scripts/start_realtime_bot.py
```

Or via dashboard:
```
http://localhost:5000
Click "Start" button
```

---

**Fix Complete** ✅
