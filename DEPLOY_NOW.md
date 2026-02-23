# 🚀 Deploy GEM Trading V2 - RIGHT NOW

## Quick Deploy (3 Steps)

### Step 1: Install Dependencies (2 minutes)

```bash
pip install -r requirements.txt
pip install psutil
```

### Step 2: Configure MT5 (1 minute)

```bash
copy .env.example .env
```

Edit `.env` with your MT5 credentials:
```
MT5_LOGIN=your_demo_account_number
MT5_PASSWORD=your_password
MT5_SERVER=your_broker_server_name
TRADING_MODE=demo
```

### Step 3: Deploy (10 seconds)

```bash
python scripts/run_background.py
```

**Done!** Bot is now running in background! 🎉

---

## Verify Deployment

```bash
# Check status
python scripts/check_status.py

# View logs
Get-Content logs/trading.log -Wait -Tail 20
```

---

## What's Happening Now

The bot is:
- ✅ Connected to MT5
- ✅ Analyzing XAUUSD and XAGUSD
- ✅ Calculating 20+ indicators every 60 seconds
- ✅ Generating trading signals
- ✅ Executing trades when conditions are met
- ✅ Managing positions with trailing stops
- ✅ Logging everything

---

## Monitor Your Bot

### Check Status Anytime
```bash
python scripts/check_status.py
```

### View Live Logs
```bash
Get-Content logs/trading.log -Wait
```

### Stop Bot
```bash
python scripts/stop_bot.py
```

---

## Expected Output

### When Starting
```
============================================================
GEM Trading V2 - Background Runner
============================================================

Starting bot in background...
Log file: C:\...\GemTrading\logs\trading.log

✅ Bot started successfully!
   PID: 12345
   Log: C:\...\GemTrading\logs\trading.log

Commands:
   View logs:  tail -f logs/trading.log
   Stop bot:   python scripts/stop_bot.py
   Check status: python scripts/check_status.py
```

### In Logs (logs/trading.log)
```
2026-02-22 10:30:15 | TradingBot | INFO | ============================================================
2026-02-22 10:30:15 | TradingBot | INFO | GEM Trading V2 - Initializing
2026-02-22 10:30:15 | TradingBot | INFO | ============================================================
2026-02-22 10:30:15 | TradingBot | INFO | Trading symbols: XAUUSD, XAGUSD
2026-02-22 10:30:15 | TradingBot | INFO | Update interval: 60s
2026-02-22 10:30:16 | TradingBot | INFO | Connected to MT5 - Account: 12345, Server: Demo-Server
2026-02-22 10:30:16 | TradingBot | INFO | Balance: 10000.00 USD
2026-02-22 10:30:16 | TradingBot | INFO | Equity: 10000.00
2026-02-22 10:30:16 | TradingBot | INFO | Trading bot started successfully
2026-02-22 10:31:16 | TradingBot | INFO | Status - Balance: 10000.00, Equity: 10000.00, Profit: 0.00, Positions: 0
```

### When Signal Generated
```
2026-02-22 10:35:20 | TechnicalStrategy | INFO | Signal generated for XAUUSD: Direction=1, Strength=0.75, Entry=2050.50, SL=2040.25, TP=2070.75
2026-02-22 10:35:20 | OrderManager | INFO | Order executed - BUY 0.01 XAUUSD @ 2050.50 | SL: 2040.25 | TP: 2070.75 | Ticket: 123456
```

---

## Continue Development

While bot runs in background, you can:

1. ✅ Edit code
2. ✅ Test new features
3. ✅ Run other scripts
4. ✅ Check bot status anytime
5. ✅ Stop/restart when needed

---

## Commands Reference

```bash
# Deploy
python scripts/run_background.py

# Status
python scripts/check_status.py

# Logs
Get-Content logs/trading.log -Wait

# Stop
python scripts/stop_bot.py

# Restart
python scripts/stop_bot.py
python scripts/run_background.py
```

---

## Safety Reminders

1. ✅ Using demo account (check .env)
2. ✅ Risk limited to 1% per trade
3. ✅ Daily loss limit: 5%
4. ✅ Max drawdown: 10%
5. ✅ All trades logged
6. ✅ Can stop anytime

---

## Next Steps

1. **Monitor for 1 hour** - Check logs, verify signals
2. **Review first trades** - Check quality, R:R ratio
3. **Adjust if needed** - Edit config, restart bot
4. **Let it run** - Monitor daily, review weekly

---

## Troubleshooting

### Bot won't start?
```bash
# Check MT5
python -c "import MetaTrader5 as mt5; print(mt5.initialize())"

# Check .env
cat .env
```

### No trades?
```bash
# Check logs for signals
grep "Signal generated" logs/trading.log

# Check filters
grep "filter" logs/trading.log -i
```

### Need help?
```bash
# Check full documentation
cat DEPLOYMENT.md
cat TRADING_NOW.md
```

---

## 🎉 You're Live!

Your bot is now:
- 🤖 Trading automatically
- 📊 Analyzing markets
- 💰 Managing risk
- 📝 Logging everything
- 🛡️ Protected by limits

**Happy Trading!** 🚀

---

*Deploy time: ~3 minutes*  
*Status: 🟢 LIVE*  
*Mode: Background Process*  
*Platform: Windows + MT5*
