"""
Cortex - Desktop Notification Module
Fires a native OS desktop notification when a long-running operation
(like file sorting or log compression) completes.

Uses plyer, which works cross-platform (Windows toast notifications,
macOS Notification Center, Linux notify-send).
"""

try:
    from plyer import notification
    NOTIFICATIONS_AVAILABLE = True
except ImportError:
    NOTIFICATIONS_AVAILABLE = False


def send_notification(title: str, message: str, timeout: int = 6):
    """
    Fires a desktop notification. Fails silently if plyer/OS notification
    support isn't available — this is a nice-to-have, not a critical path.
    """
    if not NOTIFICATIONS_AVAILABLE:
        return False

    try:
        notification.notify(
            title=title,
            message=message,
            app_name="Cortex",
            timeout=timeout,
        )
        return True
    except Exception:
        return False
