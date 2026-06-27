"""
Notification module for Inbox Sentinel.
Provides a pluggable send_notification function using ntfy.
"""

from typing import Optional

import requests

from src.config import get_settings

settings = get_settings()


def send_notification(message: str, title: Optional[str] = "Inbox Sentinel") -> bool:
    """Send a push notification via ntfy.

    This function is intentionally pluggable: if the notification channel
    changes from ntfy to Telegram or WhatsApp later, only this function
    must be updated.
    """
    if not settings.ntfy_topic or not settings.ntfy_server_url:
        print("Notification skipped: NTFY configuration missing.")
        return False

    url = f"{settings.ntfy_server_url.rstrip('/')}/{settings.ntfy_topic}"
    headers = {
        "Title": title,
        "Priority": "high",
        "X-Message-Tag": "inbox-sentinel",
    }

    try:
        response = requests.post(url, data=message.encode("utf-8"), headers=headers, timeout=10)
        response.raise_for_status()
        return True
    except requests.RequestException as error:
        print(f"Failed to send ntfy notification: {error}")
        return False
