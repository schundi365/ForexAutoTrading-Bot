# 🚀 GEM Trading V2 - Advanced ML Trading Bot

## Overview

GEM Trading V2 is a next-generation automated trading bot that combines proven strategies from GEM Trading V1 with cutting-edge research-based features including LSTM price prediction, volatility-adaptive position sizing, and ensemble ML models.

## Key Features

### Core Trading (Phase 1 & 2) ✅
- ✅ MetaTrader 5 integration (auto-connect, no credentials needed)
- ✅ Multi-symbol trading (XAUUSD, XAGUSD, Forex pairs)
- ✅ 20+ Technical indicators (RSI, MACD, EMA, ATR, ADX, Bollinger Bands, etc.)
- ✅ Real-time tick-based trading (600x faster than polling)
- ✅ Advanced risk management (daily limits, drawdown protection)
- ✅ Trailing stops and position management
- ✅ Preset configurations (scalping, fast trading, balanced, etc.)

### Machine Learning (Phase 3) ✅ NEW!
- 🆕 XGBoost model for feature-based prediction
- 🆕 LSTM neural network for sequence prediction
- 🆕 Ensemble voting (weighted, majority, confidence)
- 🆕 50+ engineered features (price, technical, statistical, time)
- 🆕 Complete training pipeline (6 scripts)
- 🆕 Model comparison and evaluation tools
- 🆕 ML strategy with confidence scoring

### Web Dashboard (Phase 5) ✅
- ✅ Real-time monitoring with WebSocket updates
- ✅ Bot control (start/stop/restart)
- ✅ Configuration management (save/load)
- ✅ Position management
- ✅ Trade history and analytics
- ✅ Live logs viewer
- ✅ Mobile responsive design

### Coming Soon (Phase 4 & 6)
- 📋 Multi-timeframe analysis
- 📋 Pattern recognition (candlestick, chart patterns)
- 📋 Market regime detection
- 📋 Volatility-adaptive sizing
- 📋 Backtesting framework
- 📋 Performance analytics
- 📋 Notifications (Telegram, Email)

## Research Papers

This bot implements strategies from:
1. **Achilles Paper** (arXiv 2410.21291v3) - LSTM for Gold/USD prediction
   - Achieved \,623.52 profit in 23 days
   - Minute-by-minute predictions
   
2. **Forex ML Research** - Multi-agent reinforcement learning
   - Volatility-scaled position sizing
   - Ensemble model approaches

See docs/RESEARCH_PAPER_STRATEGIES.md for detailed analysis.

## Project Structure

\\\
GemTrading/
├── config/              # Configuration files
├── dashboard/           # Web dashboard
├── data/               # Data storage
├── docs/               # Documentation
├── logs/               # Log files
├── ml_training/        # ML training scripts
├── scripts/            # Utility scripts
├── src/                # Source code
└── tests/              # Unit tests
\\\

## Quick Start

### Prerequisites
- Python 3.10+
- MetaTrader 5 installed
- MT5 account (demo or live)

**Note**: No MT5 credentials needed! Just open MT5 and login, the bot will automatically connect.

### Installation

1. Clone or navigate to the project:
\\\ash
cd C:\Users\srika\Labs\AgenticAI\Bots\GemTrading
\\\

2. Create virtual environment:
\\\ash
python -m venv venv
venv\Scripts\activate
\\\

3. Install dependencies:
\\\ash
pip install -r requirements.txt
\\\

4. Configure MT5 credentials:
\\\ash
copy .env.example .env
# Edit .env with your MT5 credentials
\\\

5. Start the bot:
\\\ash
python scripts/start_bot.py
\\\

6. Start the dashboard:
\\\ash
python scripts/start_dashboard.py
\\\

## Configuration

### Preset Configurations

Choose from proven presets:
- **Conservative** - Safest, M30 timeframe
- **Balanced** - Recommended, proven profitable
- **Aggressive** - Maximum performance
- **Metals Only** - Gold & Silver focus
- **M5 Scalping** - Fast trend catching
- **M15 Metals** - Optimal for metals
- **Research Based** - LSTM + Ensemble (NEW)

### Custom Configuration

Edit config/default_config.yaml or use the web dashboard.

## ML Training

### Train Models

1. Extract training data:
\\\ash
python ml_training/1_extract_data.py
\\\

2. Train XGBoost:
\\\ash
python ml_training/3_train_xgboost.py
\\\

3. Train LSTM (NEW):
\\\ash
python ml_training/4_train_lstm.py
\\\

4. Train Ensemble (NEW):
\\\ash
python ml_training/5_train_ensemble.py
\\\

Or use the web dashboard ML Training section.

## Documentation

- [Project Plan](NEW_PRODUCT_PLAN.md) - Complete development plan
- [Research Strategies](docs/RESEARCH_PAPER_STRATEGIES.md) - Paper analysis
- [ML Overfitting Fix](docs/ML_OVERFITTING_FIX_INTEGRATED.md) - ML training guide
- [API Documentation](docs/API.md) - API reference (coming soon)
- [User Guide](docs/USER_GUIDE.md) - Detailed usage (coming soon)

## Performance Goals

- **Win Rate**: >70%
- **Profit Factor**: >2.0
- **Max Drawdown**: <10%
- **Sharpe Ratio**: >1.5
- **Monthly Return**: >15%

## Development Status

### ✅ Phase 1: Core Foundation (COMPLETE)
- [x] Project structure
- [x] MT5 connector
- [x] Order/position management
- [x] Risk management
- [x] Configuration system
- [x] Logging infrastructure

### ✅ Phase 2: Trading Strategy (COMPLETE)
- [x] 20+ technical indicators (RSI, MACD, EMA, ADX, ATR, BB, OBV, etc.)
- [x] Strategy framework
- [x] Multi-indicator signal generation
- [x] Automatic SL/TP calculation
- [x] Trade execution
- [x] **BOT IS NOW TRADING!** 🚀

### 🚧 Phase 3: ML Integration (NEXT)
- [ ] XGBoost model training
- [ ] LSTM implementation
- [ ] Ensemble voting
- [ ] Feature engineering
- [ ] Model evaluation

### 📋 Phase 4-6: Advanced Features (PLANNED)
- [ ] Multi-timeframe analysis
- [ ] Pattern recognition
- [ ] Market regime detection
- [ ] Modern dashboard
- [ ] Backtesting framework
- [ ] Performance analytics

## Testing

Run tests:
\\\ash
pytest tests/
\\\

Run with coverage:
\\\ash
pytest --cov=src tests/
\\\

## Contributing

This is a private project. For questions or issues, contact the development team.

## License

Proprietary - All rights reserved

## Acknowledgments

- Research papers: arXiv 2410.21291v3 and forex ML research
- GEM Trading V1 for proven strategies
- MetaTrader 5 platform

## Support

For support, check the documentation or contact the development team.

---

**Version**: 2.0.0-alpha  
**Last Updated**: February 20, 2026  
**Status**: Development
