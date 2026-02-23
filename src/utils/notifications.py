"""
Notification system for GEM Trading V2
Sends alerts via Telegram and Email
"""

import logging
from typing import Dict, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests


class NotificationManager:
    """Manage notifications via Telegram and Email"""
    
    def __init__(self, config: Dict, logger: Optional[logging.Logger] = None):
        """
        Initialize notification manager
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        
        # Telegram settings
        self.telegram_enabled = config.get('notifications', {}).get('telegram', {}).get('enabled', False)
        self.telegram_token = config.get('notifications', {}).get('telegram', {}).get('bot_token', '')
        self.telegram_chat_id = config.get('notifications', {}).get('telegram', {}).get('chat_id', '')
        
        # Email settings
        self.email_enabled = config.get('notifications', {}).get('email', {}).get('enabled', False)
        self.smtp_server = config.get('notifications', {}).get('email', {}).get('smtp_server', '')
        self.smtp_port = config.get('notifications', {}).get('email', {}).get('smtp_port', 587)
        self.email_username = config.get('notifications', {}).get('email', {}).get('username', '')
        self.email_password = config.get('notifications', {}).get('email', {}).get('password', '')
        self.email_to = config.get('notifications', {}).get('email', {}).get('to_address', '')
        
        if self.telegram_enabled:
            self.logger.info("Telegram notifications enabled")
        if self.email_enabled:
            self.logger.info("Email notifications enabled")
    
    def send_trade_alert(self, trade_info: Dict):
        """
        Send trade alert
        
        Args:
            trade_info: Dictionary with trade information
        """
        symbol = trade_info.get('symbol', 'Unknown')
        action = trade_info.get('action', 'Unknown')
        price = trade_info.get('price', 0)
        volume = trade_info.get('volume', 0)
        profit = trade_info.get('profit', 0)
        
        # Format message
        if action in ['BUY', 'SELL']:
            title = f"🔔 Trade Opened: {action} {symbol}"
            message = (
                f"Symbol: {symbol}\n"
                f"Action: {action}\n"
                f"Price: {price:.5f}\n"
                f"Volume: {volume:.2f}\n"
                f"SL: {trade_info.get('stop_loss', 'N/A')}\n"
                f"TP: {trade_info.get('take_profit', 'N/A')}"
            )
        else:  # CLOSE
            title = f"✅ Trade Closed: {symbol}"
            profit_emoji = "💰" if profit > 0 else "📉"
            message = (
                f"Symbol: {symbol}\n"
                f"Close Price: {price:.5f}\n"
                f"Profit: {profit_emoji} ${profit:.2f}\n"
                f"Reason: {trade_info.get('reason', 'Manual')}"
            )
        
        self.send_notification(title, message)
    
    def send_error_alert(self, error_message: str):
        """
        Send error alert
        
        Args:
            error_message: Error message
        """
        title = "⚠️ Trading Bot Error"
        message = f"An error occurred:\n\n{error_message}"
        
        self.send_notification(title, message)
    
    def send_daily_summary(self, summary: Dict):
        """
        Send daily summary
        
        Args:
            summary: Dictionary with daily statistics
        """
        title = "📊 Daily Trading Summary"
        
        total_trades = summary.get('total_trades', 0)
        winning_trades = summary.get('winning_trades', 0)
        losing_trades = summary.get('losing_trades', 0)
        total_profit = summary.get('total_profit', 0)
        win_rate = summary.get('win_rate', 0)
        
        profit_emoji = "💰" if total_profit > 0 else "📉"
        
        message = (
            f"Total Trades: {total_trades}\n"
            f"Winning: {winning_trades} ✅\n"
            f"Losing: {losing_trades} ❌\n"
            f"Win Rate: {win_rate:.1f}%\n"
            f"Total Profit: {profit_emoji} ${total_profit:.2f}"
        )
        
        self.send_notification(title, message)
    
    def send_risk_alert(self, alert_type: str, details: str):
        """
        Send risk management alert
        
        Args:
            alert_type: Type of alert (daily_limit, drawdown, etc.)
            details: Alert details
        """
        title = f"🚨 Risk Alert: {alert_type}"
        message = details
        
        self.send_notification(title, message)
    
    def send_notification(self, title: str, message: str):
        """
        Send notification via all enabled channels
        
        Args:
            title: Notification title
            message: Notification message
        """
        if self.telegram_enabled:
            self._send_telegram(title, message)
        
        if self.email_enabled:
            self._send_email(title, message)
    
    def _send_telegram(self, title: str, message: str):
        """Send Telegram message"""
        if not self.telegram_token or not self.telegram_chat_id:
            self.logger.warning("Telegram credentials not configured")
            return
        
        try:
            full_message = f"<b>{title}</b>\n\n{message}"
            
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            data = {
                'chat_id': self.telegram_chat_id,
                'text': full_message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, data=data, timeout=10)
            
            if response.status_code == 200:
                self.logger.debug("Telegram notification sent successfully")
            else:
                self.logger.error(f"Telegram notification failed: {response.text}")
        
        except Exception as e:
            self.logger.error(f"Error sending Telegram notification: {e}")
    
    def _send_email(self, title: str, message: str):
        """Send email notification"""
        if not all([self.smtp_server, self.email_username, self.email_password, self.email_to]):
            self.logger.warning("Email credentials not configured")
            return
        
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.email_username
            msg['To'] = self.email_to
            msg['Subject'] = title
            
            # Add body
            body = message
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_username, self.email_password)
                server.send_message(msg)
            
            self.logger.debug("Email notification sent successfully")
        
        except Exception as e:
            self.logger.error(f"Error sending email notification: {e}")
    
    def test_notifications(self):
        """Test notification system"""
        self.logger.info("Testing notification system...")
        
        test_message = "This is a test notification from GEM Trading V2"
        
        if self.telegram_enabled:
            self._send_telegram("🧪 Test Notification", test_message)
        
        if self.email_enabled:
            self._send_email("🧪 Test Notification", test_message)
        
        if not self.telegram_enabled and not self.email_enabled:
            self.logger.warning("No notification channels enabled")
