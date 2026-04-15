# bot/notifier.py
import os
import json
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseNotifier:
    """通知基类"""

    def send(self, title: str, content: str) -> bool:
        raise NotImplementedError


class ConsoleNotifier(BaseNotifier):
    """控制台输出（用于调试）"""

    def send(self, title: str, content: str) -> bool:
        print(f"\n{'=' * 50}\n{title}\n{'=' * 50}\n{content}")
        return True


class EmailNotifier(BaseNotifier):
    """邮件通知"""

    def __init__(
            self,
            smtp_server: str,
            smtp_port: int,
            sender: str,
            password: str,
            receivers: List[str],
    ):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender = sender
        self.password = password
        self.receivers = receivers

    def send(self, title: str, content: str) -> bool:
        try:
            msg = MIMEMultipart()
            msg["From"] = self.sender
            msg["To"] = ",".join(self.receivers)
            msg["Subject"] = title
            msg.attach(MIMEText(content, "plain", "utf-8"))

            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.sender, self.password)
                server.sendmail(self.sender, self.receivers, msg.as_string())
            logger.info("邮件发送成功")
            return True
        except Exception as e:
            logger.error(f"邮件发送失败: {e}")
            return False


class TelegramNotifier(BaseNotifier):
    """Telegram Bot 通知"""

    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    def send(self, title: str, content: str) -> bool:
        try:
            message = f"*{title}*\n\n{content}"
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "Markdown",
            }
            response = requests.post(self.api_url, json=payload, timeout=10)
            if response.status_code == 200:
                logger.info("Telegram 发送成功")
                return True
            else:
                logger.error(f"Telegram 发送失败: {response.text}")
                return False
        except Exception as e:
            logger.error(f"Telegram 异常: {e}")
            return False


class WeChatWorkNotifier(BaseNotifier):
    """企业微信机器人通知"""

    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url

    def send(self, title: str, content: str) -> bool:
        try:
            payload = {
                "msgtype": "text",
                "text": {"content": f"{title}\n\n{content}"},
            }
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            if response.status_code == 200:
                result = response.json()
                if result.get("errcode") == 0:
                    logger.info("企业微信发送成功")
                    return True
            logger.error(f"企业微信发送失败: {response.text}")
            return False
        except Exception as e:
            logger.error(f"企业微信异常: {e}")
            return False


class NotifierFactory:
    """根据环境变量创建通知器"""

    @staticmethod
    def create_default() -> BaseNotifier:
        notifier_type = os.getenv("NOTIFIER_TYPE", "console").lower()

        if notifier_type == "email":
            return EmailNotifier(
                smtp_server=os.getenv("EMAIL_SMTP_SERVER", "smtp.qq.com"),
                smtp_port=int(os.getenv("EMAIL_SMTP_PORT", "465")),
                sender=os.getenv("EMAIL_SENDER", ""),
                password=os.getenv("EMAIL_PASSWORD", ""),
                receivers=os.getenv("EMAIL_RECEIVERS", "").split(","),
            )
        elif notifier_type == "telegram":
            return TelegramNotifier(
                bot_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
                chat_id=os.getenv("TELEGRAM_CHAT_ID", ""),
            )
        elif notifier_type == "wechat_work":
            return WeChatWorkNotifier(webhook_url=os.getenv("WECHAT_WORK_WEBHOOK", ""))
        else:
            return ConsoleNotifier()
