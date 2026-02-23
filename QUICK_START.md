# GEM Trading V2 - Quick Start

## 🚀 What's Been Built

Phase 1 (Core Foundation) is complete! The trading bot now has:

✅ MT5 connection & data fetching  
✅ Order execution (buy/sell/close)  
✅ Position management with trailing stops  
✅ Risk management (position sizing, daily limits)  
✅ Configuration system (YAML + env)  
✅ Logging infrastructure  
✅ Error handling & retries  

## 📦 Installation (5 minutes)

```bash
# 1. Navigate to project
cd C:\Users\srika\Labs\AgenticAI\Bots\GemTrading

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure MT5 credentials
copy .env.example .env
# Edit .env with your MT5 login, password, server

# 5. Run the bot
python scripts/start_bot.py
```

## ⚠️ Current Status

The bot will:
- ✅ Connect to MT5
- ✅ Show account balance
- ✅ Monitor positions
- ✅ Log status updates
- ❌ NOT trade yet (no strategy implemented)

## 🎯 What's Next

**Phase 2: Trading Strategies** (Ready to build)
- Technical indicators (RSI, MACD, EMA, ATR)
- Signal generation logic
- Multi-timeframe analysis
- Pattern recognition

**Phase 3: ML Integration**
- XGBoost model
- LSTM predictor
- Ensemble voting

**Phase 4: Dashboard**
- Real-time monitoring
- Configuration UI
- Analytics

## 📁 Key Files

```
src/core/trading_bot.py      - Main bot orchestrator
src/core/order_manager.py    - Order execution
src/core/position_manager.py - Position tracking
src/core/risk_manager.py     - Risk management
src/data/mt5_connector.py    - MT5 connection
config/default_config.yaml   - Configuration
.env                         - MT5 credentials
```

## 🔧 Configuration

Edit `config/default_config.yaml`:

```yaml
trading:
  symbols: [XAUUSD, XAGUSD]
  timeframe: M30
  max_positions: 5

risk:
  risk_percentage: 1.0
  max_daily_loss: 5.0
```

## 📊 Testing

```bash
# Test MT5 connection
python -c "import MetaTrader5 as mt5; mt5.initialize(); print('OK')"

# Run bot (demo account recommended)
python scripts/start_bot.py
```

## 📚 Documentation

- `README.md` - Full project overview
- `INSTALLATION.md` - Detailed setup
- `BUILD_STATUS.md` - What's built & what's next
- `NEW_PRODUCT_PLAN.md` - Complete roadmap

## 💡 Tips

1. **Always test with demo account first**
2. Check logs in `logs/trading.log`
3. Start with conservative settings
4. Monitor for first few days
5. Adjust configuration based on results

## 🆘 Troubleshooting

**Can't connect to MT5?**
- Ensure MT5 is running
- Check credentials in `.env`
- Verify server name

**Import errors?**
- Reinstall: `pip install -r requirements.txt --force-reinstall`

**TA-Lib won't install?**
- Download wheel from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib
- Install: `pip install TA_Lib-0.4.28-cp310-cp310-win_amd64.whl`

## ✨ Ready to Build Phase 2?

The foundation is solid. Next we'll implement:
1. Technical indicators
2. Strategy framework
3. Signal generation
4. Entry/exit logic

Then the bot will start making actual trading decisions!

---

**Questions?** Check the docs or review the code - it's well-commented!
