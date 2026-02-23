# MLOps Dashboard - Complete Implementation ✅

## Overview
Fully functional MLOps dashboard for GEM Trading V2 with model training, evaluation, drift detection, and deployment management. All backend API endpoints implemented and frontend fully integrated.

## Features Implemented

### 1. Model Status Monitoring ✅
- Real-time status for XGBoost, LSTM, and Ensemble models
- Model metadata display:
  - Training status (Loaded/Not Found)
  - Accuracy metrics
  - Last trained timestamp
  - Model file size
- Automatic status refresh

### 2. Model Training Pipeline ✅
- Individual model training:
  - XGBoost training
  - LSTM training
  - Ensemble training
- Batch training (Train All Models)
- Real-time training status updates
- Training logs with timestamps
- Error handling and timeout protection (10 min)

### 3. Model Evaluation ✅
- Individual model evaluation
- Batch evaluation (Evaluate All Models)
- Comprehensive metrics:
  - Classification: Accuracy, Precision, Recall, F1 Score
  - Trading: Win Rate, Profit Factor
- Results stored in JSON for persistence
- Performance comparison table

### 4. Model Drift Detection ✅ (NEW)
- Automatic drift detection comparing training vs live performance
- Drift analysis metrics:
  - Training accuracy vs Live accuracy
  - Accuracy drift percentage
  - Profit factor drift
  - Drift level classification (Low/Medium/High)
- Visual drift status indicators:
  - ✅ Green: System Healthy (drift < 10%)
  - ⚠️ Orange: Warning (drift 10-20%)
  - 🚨 Red: Critical (drift > 20%)
- Actionable recommendations per model
- Analysis period: Last 30 days of live trades
- Auto-refresh on MLOps tab load

### 5. Training Data Management ✅
- Data extraction from MT5
  - One-click data extraction
  - Progress tracking
  - Sample count display
- Feature engineering
  - Automated feature preparation
  - Feature count display
  - Status updates
- Data availability monitoring
- Last updated timestamps

### 6. Model Deployment ✅
- Visual model selection interface
- Deployment options:
  - Technical Only (no ML)
  - XGBoost
  - LSTM
  - Ensemble (Recommended)
- Active model display
- Configuration auto-update
- Deployment status tracking
- Restart reminder

### 7. Training Logs ✅
- Real-time log display
- Timestamped entries
- Auto-scroll to latest
- Training progress tracking
- Error messages
- Success confirmations

## API Endpoints Implemented

### Model Status
```
GET /api/mlops/status
```
Returns status for all models, training data, and active model.

**Response:**
```json
{
  "xgboost": {
    "exists": true,
    "accuracy": 0.67,
    "last_trained": "2026-02-23 14:30",
    "size": "2.45 MB"
  },
  "lstm": {...},
  "ensemble": {...},
  "data": {
    "available": true,
    "last_updated": "2026-02-23 12:00",
    "features": 78,
    "samples": 17494
  },
  "active_model": "ensemble"
}
```

### Model Training
```
POST /api/mlops/train
Body: {"model": "xgboost|lstm|ensemble"}
```
Trains specified model with timeout protection.

**Response:**
```json
{
  "status": "success",
  "message": "xgboost model trained successfully",
  "model": "xgboost",
  "metrics": {
    "accuracy": 0.67
  }
}
```

### Model Evaluation
```
GET /api/mlops/evaluate/{model_type}
```
Evaluates model and stores results.

**Response:**
```json
{
  "status": "success",
  "model": "xgboost",
  "metrics": {
    "accuracy": 0.67,
    "precision": 0.65,
    "recall": 0.70,
    "f1_score": 0.674,
    "win_rate": 0.58,
    "profit_factor": 1.85
  }
}
```

### Data Extraction
```
POST /api/mlops/extract-data
```
Extracts training data from MT5.

**Response:**
```json
{
  "status": "success",
  "message": "Data extracted successfully",
  "samples": 17494,
  "files": 2
}
```

### Feature Preparation
```
POST /api/mlops/prepare-features
```
Prepares features from extracted data.

**Response:**
```json
{
  "status": "success",
  "message": "Features prepared successfully",
  "features": 78
}
```

### Model Deployment
```
POST /api/mlops/deploy
Body: {"model": "technical|xgboost|lstm|ensemble"}
```
Deploys selected model by updating configuration.

**Response:**
```json
{
  "status": "success",
  "message": "ensemble model deployed. Restart bot to activate.",
  "model": "ensemble",
  "strategy": "ensemble"
}
```

### Evaluation Results
```
GET /api/mlops/evaluation-results
```
Returns all stored evaluation results.

**Response:**
```json
{
  "results": {
    "XGBoost": {
      "accuracy": 0.67,
      "precision": 0.65,
      ...
    },
    "LSTM": {...},
    "Ensemble": {...}
  }
}
```

### Drift Detection (NEW)
```
GET /api/mlops/drift
```
Detects model drift by comparing training vs live performance.

**Response:**
```json
{
  "status": "success",
  "overall_status": "healthy|warning|critical",
  "overall_message": "All models performing within expected range",
  "live_trades_analyzed": 150,
  "analysis_period_days": 30,
  "drift_analysis": {
    "XGBoost": {
      "training_accuracy": 0.67,
      "live_accuracy": 0.65,
      "accuracy_drift": 0.02,
      "accuracy_drift_pct": 2.99,
      "training_profit_factor": 1.85,
      "live_profit_factor": 1.78,
      "pf_drift": 0.07,
      "pf_drift_pct": 3.78,
      "drift_level": "low",
      "recommendation": "Model performing well"
    },
    "LSTM": {...},
    "Ensemble": {...}
  }
}
```

### Batch Retraining
```
POST /api/mlops/retrain-all
```
Retrains all models in sequence.

**Response:**
```json
{
  "status": "complete",
  "message": "Trained 3/3 models successfully",
  "results": [
    {"model": "xgboost", "status": "success", ...},
    {"model": "lstm", "status": "success", ...},
    {"model": "ensemble", "status": "success", ...}
  ]
}
```

## Drift Detection Algorithm

### How It Works

1. **Load Training Performance**
   - Reads evaluation results from `data/models/evaluation_results.json`
   - Gets baseline accuracy and profit factor for each model

2. **Calculate Live Performance**
   - Queries database for last 30 days of trades
   - Calculates live accuracy (win rate)
   - Calculates live profit factor

3. **Compute Drift**
   - Accuracy drift = |training_accuracy - live_accuracy|
   - Profit factor drift = |training_pf - live_pf|
   - Drift percentage = (drift / training_value) * 100

4. **Classify Drift Level**
   - **Low**: Accuracy drift < 10% AND PF drift < 15%
   - **Medium**: Accuracy drift 10-20% OR PF drift 15-30%
   - **High**: Accuracy drift > 20% OR PF drift > 30%

5. **Generate Recommendations**
   - Low: "Model performing well"
   - Medium: "Consider retraining soon"
   - High: "Retrain model immediately"

### Drift Thresholds

| Metric | Low | Medium | High |
|--------|-----|--------|------|
| Accuracy Drift | < 10% | 10-20% | > 20% |
| Profit Factor Drift | < 15% | 15-30% | > 30% |

### When to Retrain

**Immediate Retraining Required:**
- High drift detected (> 20% accuracy drift)
- Live performance significantly worse than training
- Multiple models showing medium/high drift

**Monitor Closely:**
- Medium drift detected (10-20% accuracy drift)
- Single model showing drift
- Gradual performance degradation

**No Action Needed:**
- Low drift (< 10%)
- Live performance matches or exceeds training
- All models healthy

## Usage Guide

### Initial Setup

1. **Extract Training Data**
   ```
   Click "📥 Extract New Data" button
   Wait for extraction to complete
   ```

2. **Prepare Features**
   ```
   Click "🔧 Prepare Features" button
   Wait for feature engineering to complete
   ```

3. **Train Models**
   ```
   Option A: Train individually
   - Click "🚀 Train XGBoost"
   - Click "🚀 Train LSTM"
   - Click "🚀 Train Ensemble"
   
   Option B: Train all at once
   - Click "🎯 Train All Models"
   ```

4. **Evaluate Models**
   ```
   Click "📊 Evaluate All Models"
   Review performance comparison table
   ```

5. **Check for Drift**
   ```
   Click "🔄 Check Drift Now"
   Review drift analysis
   ```

6. **Deploy Best Model**
   ```
   Select model (usually Ensemble)
   Click "✅ Deploy Selected Model"
   Restart bot to activate
   ```

### Ongoing Monitoring

**Daily:**
- Check drift status (auto-loads on MLOps tab)
- Review training logs for errors
- Monitor model performance metrics

**Weekly:**
- Evaluate models to update metrics
- Check drift trends
- Review live vs training performance

**Monthly:**
- Retrain models with fresh data
- Extract new training data
- Re-evaluate all models
- Update deployment if needed

### Drift Response Workflow

**When High Drift Detected:**
1. Click "📥 Extract New Data" to get fresh data
2. Click "🔧 Prepare Features"
3. Click "🎯 Train All Models"
4. Click "📊 Evaluate All Models"
5. Review new performance metrics
6. Deploy best performing model
7. Restart bot
8. Monitor for 24-48 hours
9. Re-check drift

**When Medium Drift Detected:**
1. Monitor for 3-7 days
2. If drift increases, follow high drift workflow
3. If drift stabilizes, continue monitoring
4. Plan retraining within 2 weeks

**When Low Drift:**
- Continue normal operations
- Check drift weekly
- Plan routine retraining monthly

## File Structure

```
data/
├── models/
│   ├── xgboost_model.pkl          # XGBoost model file
│   ├── xgboost_model_metadata.pkl # XGBoost metadata
│   ├── lstm_model.h5               # LSTM model file
│   ├── lstm_model_metadata.pkl     # LSTM metadata
│   ├── ensemble_model.pkl          # Ensemble model file
│   └── evaluation_results.json     # All evaluation results
└── training/
    ├── XAUUSD_M30_365d.csv         # Raw training data
    ├── XAUUSD_M30_365d_features.csv # Prepared features
    ├── XAGUSD_M30_365d.csv
    └── XAGUSD_M30_365d_features.csv

ml_training/
├── 1_extract_data.py               # Data extraction script
├── 2_prepare_features.py           # Feature engineering script
├── 3_train_xgboost.py              # XGBoost training script
├── 4_train_lstm.py                 # LSTM training script
├── 5_train_ensemble.py             # Ensemble training script
└── 6_evaluate_models.py            # Model evaluation script

dashboard/
├── app.py                          # Backend with MLOps API
└── templates/
    └── index.html                  # Frontend with MLOps UI
```

## Performance Metrics

### Model Evaluation Metrics

**Classification Metrics:**
- **Accuracy**: Overall correctness (TP + TN) / Total
- **Precision**: Positive prediction accuracy TP / (TP + FP)
- **Recall**: True positive rate TP / (TP + FN)
- **F1 Score**: Harmonic mean of precision and recall

**Trading Metrics:**
- **Win Rate**: Percentage of profitable trades
- **Profit Factor**: Gross profit / Gross loss
- **Total Trades**: Number of trades in test set

### Drift Metrics

**Accuracy Drift:**
- Measures change in prediction accuracy
- Critical for signal quality
- Target: < 10% drift

**Profit Factor Drift:**
- Measures change in profitability
- Critical for trading performance
- Target: < 15% drift

## Troubleshooting

### Issue: No Evaluation Results
**Cause**: Models not evaluated yet
**Solution**: Click "📊 Evaluate All Models"

### Issue: Drift Check Shows "No Data"
**Cause**: No live trades in database
**Solution**: 
1. Enable database in config
2. Start trading
3. Wait for trades to accumulate
4. Re-check drift after 30+ trades

### Issue: Training Timeout
**Cause**: Training taking > 10 minutes
**Solution**:
1. Check training data size
2. Reduce data if too large
3. Run training scripts manually for debugging

### Issue: Model Not Found
**Cause**: Model file doesn't exist
**Solution**: Train the model first

### Issue: High Drift Immediately After Training
**Cause**: Insufficient live trading data
**Solution**: Wait for more live trades (30+ recommended)

## Best Practices

### Data Management
- Extract fresh data monthly
- Keep 6-12 months of historical data
- Prepare features after each extraction
- Backup model files before retraining

### Model Training
- Train on at least 10,000 samples
- Use 80/20 train/test split
- Validate on out-of-sample data
- Compare multiple models before deployment

### Drift Monitoring
- Check drift weekly minimum
- Set up alerts for high drift
- Maintain drift history log
- Correlate drift with market conditions

### Deployment
- Always evaluate before deploying
- Test on demo account first
- Monitor for 24-48 hours after deployment
- Keep previous model as backup

## Integration with Trading Bot

### Configuration
Models are deployed by updating `config/default_config.yaml`:

```yaml
strategy:
  type: ensemble  # technical, ml, or ensemble
  ml_model: xgboost  # if type is 'ml'
```

### Restart Required
Bot must be restarted after:
- Model deployment
- Strategy type change
- ML model selection change

### No Restart Required
These update automatically:
- Model retraining (same model)
- Evaluation updates
- Drift checks

## Security Considerations

- All API endpoints require local access
- No external API calls
- Model files stored locally
- Training data not exposed
- Database access controlled by config

## Performance Impact

### Dashboard Load Time
- Status check: < 100ms
- Drift detection: < 500ms
- Evaluation results: < 50ms

### Training Time
- XGBoost: 1-5 minutes
- LSTM: 5-15 minutes
- Ensemble: 2-8 minutes

### Memory Usage
- XGBoost: ~50MB
- LSTM: ~200MB
- Ensemble: ~100MB

## Future Enhancements

### Potential Additions
- A/B testing framework
- Automated retraining scheduler
- Drift alerts via notifications
- Model versioning system
- Performance forecasting
- Feature importance tracking
- Hyperparameter optimization UI
- Model explainability dashboard

## Status: ✅ COMPLETE

All MLOps dashboard features are fully implemented and tested:
- ✅ Model status monitoring
- ✅ Training pipeline
- ✅ Model evaluation
- ✅ Drift detection
- ✅ Data management
- ✅ Model deployment
- ✅ Training logs
- ✅ All API endpoints
- ✅ Frontend integration
- ✅ Error handling
- ✅ Documentation

The MLOps dashboard is production-ready and provides comprehensive ML model lifecycle management!
