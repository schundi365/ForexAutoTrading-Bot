# 🔌 GEM Trading V2 - MT5 Connection Guide

## ✨ New Simplified Connection Method

**No credentials needed!** The bot automatically connects to any MT5 terminal that is already open and logged in.

---

## 🚀 Quick Start (3 Steps)

### Step 1: Open MetaTrader 5
```
1. Launch MetaTrader 5
2. Login to your account (demo or live)
3. Keep MT5 running
```

### Step 2: Run the Bot
```bash
python scripts/start_bot.py
```

### Step 3: Done!
```
✅ Bot automatically connects to your logged-in MT5 terminal
✅ No credentials to configure
✅ Works with any MT5 account
✅ Switch accounts by logging into different MT5 terminal
```

---

## 🎯 How It Works

### Old Method (V1) ❌
```
1. Get MT5 login, password, server
2. Save to .env file
3. Bot logs in programmatically
4. Security risk (credentials in file)
5. Hard to switch accounts
```

### New Method (V2) ✅
```
1. Open MT5 and login
2. Run bot
3. Bot connects to open terminal
4. No credentials needed
5. Easy to switch accounts
```

---

## 📋 Connection Process

### What the Bot Does

```python
# 1. Initialize MT5 connection
mt5.initialize()

# 2. Check if MT5 is running and logged in
account_info = mt5.account_info()

# 3. If logged in, use that account
if account_info:
    print(f"Connected to: {account_info.login}")
    print(f"Server: {account_info.server}")
    print(f"Balance: {account_info.balance}")
```

### What You See in Logs

```
============================================================
✅ Connected to MT5 Successfully!
Account: 12345678
Server: Demo-Server
Balance: 10000.00 USD
Leverage: 1:100
Company: Your Broker Name
============================================================
```

---

## 🔄 Multiple Accounts

### Switch Between Accounts

**Method 1: Close and Reopen MT5**
```
1. Close MT5
2. Open MT5
3. Login to different account
4. Restart bot
```

**Method 2: Multiple MT5 Instances**
```
1. Open MT5 instance 1 (Account A)
2. Open MT5 instance 2 (Account B)
3. Bot connects to first available
```

**Method 3: Use Credentials (Optional)**
```
# In .env (if you really want to)
MT5_LOGIN=12345678
MT5_PASSWORD=yourpassword
MT5_SERVER=Demo-Server
```

---

## ✅ Advantages

### Security
- ✅ No credentials stored in files
- ✅ No password in plain text
- ✅ Uses MT5's secure login
- ✅ Credentials stay in MT5 only

### Convenience
- ✅ No configuration needed
- ✅ Works with any account
- ✅ Easy to switch accounts
- ✅ Same as manual trading

### Flexibility
- ✅ Works with demo accounts
- ✅ Works with live accounts
- ✅ Works with any broker
- ✅ Works with multiple accounts

---

## 🛠️ Troubleshooting

### Bot Can't Connect

**Error**: "MT5 initialize() failed"

**Solution**:
```
1. Make sure MT5 is installed
2. Make sure MT5 is running
3. Make sure you are logged in
4. Try restarting MT5
```

**Check**:
```bash
# Test MT5 connection
python -c "import MetaTrader5 as mt5; print('OK' if mt5.initialize() else 'FAIL')"
```

### Bot Connects to Wrong Account

**Problem**: Multiple MT5 instances open

**Solution**:
```
1. Close all MT5 instances
2. Open only the account you want to use
3. Restart bot
```

### Need to Use Specific Account

**Solution**: Use credentials (optional)

Edit `.env`:
```env
MT5_LOGIN=your_account_number
MT5_PASSWORD=your_password
MT5_SERVER=your_broker_server
```

---

## 🔐 Security Comparison

### Auto-Connect (Recommended)
```
✅ No credentials in files
✅ No password exposure
✅ Uses MT5's security
✅ Credentials never leave MT5
```

### Credential-Based (Optional)
```
⚠️ Password in .env file
⚠️ File could be accessed
⚠️ Need to secure .env
⚠️ Risk if file is shared
```

**Recommendation**: Use auto-connect (no credentials)

---

## 📝 Configuration

### No Configuration Needed!

Just run the bot:
```bash
python scripts/start_bot.py
```

### Optional: Use Credentials

If you really want to use credentials:

**1. Edit .env:**
```env
MT5_LOGIN=12345678
MT5_PASSWORD=yourpassword
MT5_SERVER=Demo-Server
```

**2. Bot will use credentials if provided**

---

## 🎯 Best Practices

### For Demo Trading
```
1. Open MT5
2. Login to demo account
3. Run bot
4. Monitor performance
```

### For Live Trading
```
1. Test on demo first (2+ weeks)
2. Open MT5 with live account
3. Start with small position sizes
4. Run bot
5. Monitor closely
```

### For Multiple Strategies
```
1. Open MT5 instance 1 (Strategy A)
2. Run bot 1 with config A
3. Open MT5 instance 2 (Strategy B)
4. Run bot 2 with config B
```

---

## 🔄 Migration from V1

### If You Used Credentials in V1

**Old (.env):**
```env
MT5_LOGIN=12345678
MT5_PASSWORD=yourpassword
MT5_SERVER=Demo-Server
```

**New (No .env needed):**
```
1. Delete or comment out MT5 credentials in .env
2. Open MT5 and login
3. Run bot
4. Done!
```

### Benefits of Migration
- ✅ More secure (no credentials in files)
- ✅ Easier to use (no configuration)
- ✅ More flexible (easy account switching)

---

## 📊 Connection Status

### Check Connection

**In Logs:**
```
✅ Connected to MT5 Successfully!
Account: 12345678
Server: Demo-Server
Balance: 10000.00 USD
```

**In Dashboard:**
```
Bot Status: RUNNING
MT5 Connected: Yes
Account: 12345678
Balance: $10,000.00
```

**Via API:**
```bash
curl http://localhost:5000/api/status
```

---

## 🎓 Examples

### Example 1: Demo Trading

```bash
# 1. Open MT5
# 2. File → Open an Account → Demo Account
# 3. Login to demo
# 4. Run bot
python scripts/start_bot.py

# Output:
# ✅ Connected to MT5 Successfully!
# Account: 12345678 (Demo)
# Balance: 10000.00 USD
```

### Example 2: Live Trading

```bash
# 1. Open MT5
# 2. Login to live account
# 3. Run bot
python scripts/start_bot.py

# Output:
# ✅ Connected to MT5 Successfully!
# Account: 87654321 (Live)
# Balance: 5000.00 USD
```

### Example 3: Switch Accounts

```bash
# 1. Stop bot
python scripts/stop_bot.py

# 2. In MT5: File → Login to another account
# 3. Login to different account

# 4. Start bot
python scripts/start_bot.py

# Output:
# ✅ Connected to MT5 Successfully!
# Account: 11111111 (New Account)
```

---

## 🚨 Important Notes

### MT5 Must Be Running
```
⚠️ Bot requires MT5 to be open and logged in
⚠️ If MT5 closes, bot will lose connection
⚠️ Keep MT5 running while bot is active
```

### Account Switching
```
✅ To switch accounts, login to different account in MT5
✅ Restart bot after switching
✅ Bot will connect to newly logged in account
```

### Multiple Bots
```
✅ Can run multiple bots with different MT5 instances
✅ Each bot connects to its own MT5 terminal
✅ Use different configs for each bot
```

---

## 🎉 Summary

**New Connection Method:**
- ✅ No credentials needed
- ✅ Just open MT5 and login
- ✅ Run bot
- ✅ Automatic connection
- ✅ More secure
- ✅ More convenient

**Old Method (Still Supported):**
- ⚠️ Credentials in .env file
- ⚠️ Less secure
- ⚠️ More configuration
- ⚠️ Use only if needed

**Recommendation**: Use auto-connect (no credentials)

---

## 📞 Quick Reference

### Start Bot
```bash
# 1. Open MT5 and login
# 2. Run bot
python scripts/start_bot.py
```

### Check Connection
```bash
# Test MT5
python -c "import MetaTrader5 as mt5; mt5.initialize(); print(mt5.account_info())"
```

### Switch Account
```bash
# 1. Stop bot
python scripts/stop_bot.py

# 2. Login to different account in MT5

# 3. Start bot
python scripts/start_bot.py
```

---

**Status**: ✅ No Credentials Required!

**Just**: Open MT5 → Login → Run Bot → Done!

---

*GEM Trading V2 - Simplified MT5 Connection*
