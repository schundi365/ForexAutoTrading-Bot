# GEM Trading V2 - Installation Guide

## Prerequisites

- Python 3.10 or higher
- MetaTrader 5 installed
- MT5 account (demo or live)
- Windows OS (for MT5 compatibility)

## Installation Steps

### 1. Clone or Navigate to Project

```bash
cd C:\Users\srika\Labs\AgenticAI\Bots\GemTrading
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

```bash
# Windows
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

Note: If TA-Lib installation fails, download the wheel file from:
https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib

Then install:
```bash
pip install TA_Lib-0.4.28-cp310-cp310-win_amd64.whl
```

### 5. Configure Environment

```bash
copy .env.example .env
```

Edit `.env` file with your MT5 credentials:
```
MT5_LOGIN=your_account_number
MT5_PASSWORD=your_password
MT5_SERVER=your_broker_server
```

### 6. Verify Installation

```bash
python -c "import MetaTrader5 as mt5; print('MT5 version:', mt5.__version__)"
```

## Configuration

### Choose a Preset

Edit `config/default_config.yaml` or use one of the presets:

- `config/presets/conservative.yaml` - Safest settings
- `config/presets/balanced.yaml` - Recommended
- `config/presets/aggressive.yaml` - Maximum performance
- `config/presets/research_based.yaml` - LSTM + Ensemble

### Customize Settings

Key settings to review:
- `trading.symbols` - Symbols to trade
- `risk.risk_percentage` - Risk per trade (default: 1%)
- `trading.max_positions` - Max concurrent positions
- `filters.trading_hours.allowed_hours` - Trading hours

## Running the Bot

### Start Trading Bot

```bash
python scripts/start_bot.py
```

### Start Dashboard (Coming Soon)

```bash
python scripts/start_dashboard.py
```

## Testing

### Run Tests

```bash
pytest tests/
```

### Run with Coverage

```bash
pytest --cov=src tests/
```

## Troubleshooting

### MT5 Connection Issues

1. Ensure MT5 is running
2. Check credentials in `.env`
3. Verify server name is correct
4. Try demo account first

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Permission Errors

Run terminal as Administrator

## Next Steps

1. Test with demo account first
2. Monitor logs in `logs/trading.log`
3. Review performance metrics
4. Adjust configuration as needed
5. Consider ML model training (see ML_TRAINING.md)

## Support

For issues or questions:
- Check documentation in `docs/`
- Review logs in `logs/`
- Contact development team

---

**Important**: Always test with a demo account before using real money!
