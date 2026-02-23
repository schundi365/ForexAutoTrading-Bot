# MLOps Dashboard - Quick Reference 🚀

## Quick Start (5 Minutes)

```bash
# 1. Start Dashboard
python dashboard/app.py

# 2. Open Browser
http://localhost:8050

# 3. Go to MLOps Tab
Click "🤖 MLOps" tab

# 4. Check Status
Status loads automatically
```

## Common Tasks

### Train a Model
```
1. Click "🚀 Train XGBoost" (or LSTM/Ensemble)
2. Wait for completion (1-15 min)
3. Check training logs for results
```

### Check Model Drift
```
1. Go to MLOps tab
2. Drift check runs automatically
3. Or click "🔄 Check Drift Now"
4. Review drift status and recommendations
```

### Deploy a Model
```
1. Select model (radio button)
2. Click "✅ Deploy Selected Model"
3. Restart bot to activate
```

### Extract New Data
```
1. Click "📥 Extract New Data"
2. Wait for completion
3. Click "🔧 Prepare Features"
4. Retrain models
```

## Drift Status Guide

| Icon | Status | Action |
|------|--------|--------|
| ✅ | Healthy | Continue monitoring |
| ⚠️ | Warning | Monitor closely, plan retraining |
| 🚨 | Critical | Retrain immediately |

## Drift Levels

- **Low** (< 10%): Normal operation
- **Medium** (10-20%): Monitor closely
- **High** (> 20%): Retrain now

## Retraining Workflow

```
High Drift Detected
    ↓
Extract New Data (📥)
    ↓
Prepare Features (🔧)
    ↓
Train All Models (🎯)
    ↓
Evaluate Models (📊)
    ↓
Check Drift (🔄)
    ↓
Deploy Best Model (✅)
    ↓
Restart Bot
    ↓
Monitor 24-48 hours
```

## Recommended Schedule

### Daily
- Check drift status (auto-loads)
- Review training logs

### Weekly
- Evaluate models
- Check drift trends

### Monthly
- Extract fresh data
- Retrain all models
- Deploy best model

## Model Selection Guide

| Model | Speed | Accuracy | Use Case |
|-------|-------|----------|----------|
| Technical | Fast | Good | No ML needed |
| XGBoost | Fast | Better | Quick ML predictions |
| LSTM | Slow | Better | Deep learning |
| Ensemble | Medium | Best | Recommended |

## Troubleshooting

### No Drift Data
**Problem**: "No drift analysis available"
**Solution**: Enable database, start trading, wait for 30+ trades

### Training Fails
**Problem**: Training timeout or error
**Solution**: Check training data exists, run script manually

### Model Not Found
**Problem**: "Not Loaded" status
**Solution**: Train the model first

## API Endpoints

```
GET  /api/mlops/status              # Model status
POST /api/mlops/train               # Train model
GET  /api/mlops/evaluate/{model}    # Evaluate model
POST /api/mlops/extract-data        # Extract data
POST /api/mlops/prepare-features    # Prepare features
POST /api/mlops/deploy              # Deploy model
GET  /api/mlops/evaluation-results  # Get results
GET  /api/mlops/drift               # Check drift
POST /api/mlops/retrain-all         # Retrain all
```

## Files to Know

```
data/models/evaluation_results.json  # Evaluation metrics
data/models/xgboost_model.pkl        # XGBoost model
data/models/lstm_model.h5            # LSTM model
data/models/ensemble_model.pkl       # Ensemble model
data/training/*_features.csv         # Training data
```

## Key Metrics

### Classification
- **Accuracy**: Overall correctness
- **Precision**: Positive prediction accuracy
- **Recall**: True positive rate
- **F1 Score**: Balance of precision/recall

### Trading
- **Win Rate**: % profitable trades
- **Profit Factor**: Profit / Loss ratio

### Drift
- **Accuracy Drift**: Change in accuracy %
- **PF Drift**: Change in profit factor %

## Quick Commands

### Check Model Status
```javascript
fetch('/api/mlops/status').then(r => r.json()).then(console.log)
```

### Check Drift
```javascript
fetch('/api/mlops/drift').then(r => r.json()).then(console.log)
```

### Get Evaluation Results
```javascript
fetch('/api/mlops/evaluation-results').then(r => r.json()).then(console.log)
```

## Best Practices

✅ **DO:**
- Check drift weekly
- Retrain monthly
- Evaluate before deploying
- Monitor after deployment
- Keep model backups

❌ **DON'T:**
- Deploy without evaluation
- Ignore high drift warnings
- Skip feature preparation
- Train on insufficient data
- Deploy to live without testing

## Emergency Response

### Critical Drift Detected
```
1. Stop bot immediately
2. Extract fresh data
3. Retrain all models
4. Evaluate thoroughly
5. Deploy best model
6. Test on demo first
7. Monitor closely
```

### Model Performance Degraded
```
1. Check drift status
2. Review recent trades
3. Check market conditions
4. Consider retraining
5. Switch to backup model if needed
```

## Support

For detailed documentation, see:
- `MLOPS_DASHBOARD_COMPLETE.md` - Full documentation
- `ML_QUICK_START.md` - ML training guide
- `ML_EVALUATION_GUIDE.md` - Evaluation guide

---

**Quick Tip**: The MLOps tab auto-loads status and checks drift when opened. Just switch to the tab to see current state!
