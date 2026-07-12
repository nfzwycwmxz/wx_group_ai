"""
Application entry point: starts Django ORM + HTTP server + PyQt6 UI.
"""
import os
import sys
import threading
import logging

# ===== Django Setup =====
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Add project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import django
django.setup()

from django.core.management import call_command

# Run migrations
call_command('migrate', verbosity=0)

# Initialize default settings
from core.models import Setting
defaults = Setting.get_defaults()
for key, value in defaults.items():
    if not Setting.objects.filter(key=key).exists():
        Setting.objects.create(key=key, value=value)

# Initialize BM25 engine
from core.bm25_engine import BM25Engine
bm25_engine = BM25Engine()
chunk_count = bm25_engine.build_index()
print(f'BM25 index built: {chunk_count} chunks')

# ===== HTTP Server Thread (for webhook) =====
from core.views import set_message_queue
import queue

message_queue = queue.Queue()
set_message_queue(message_queue)

webhook_port = int(Setting.get('webhook_port', '9090'))


def start_http_server():
    """Start Django dev server in background thread."""
    from django.core.wsgi import get_wsgi_application
    from wsgiref.simple_server import make_server

    application = get_wsgi_application()
    httpd = make_server('0.0.0.0', webhook_port, application)
    print(f'Webhook server running on port {webhook_port}')
    httpd.serve_forever()


http_thread = threading.Thread(target=start_http_server, daemon=True)
http_thread.start()

# ===== PyQt6 Application =====
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon

from ui.theme import apply_theme
from ui.main_window import MainWindow
from core.wx_bot import WxBot
from core.models import BotLog

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class App:
    """Main application controller."""

    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName('微信群AI知识库助手')

        # Apply dark theme
        apply_theme(self.app)

        # Create main window
        self.window = MainWindow(bm25_engine)

        # Create bot
        self.bot = WxBot(bm25_engine, message_queue)

        # Connect signals
        self._connect_signals()

        # Initial data load
        self.window.dashboard_page.refresh()
        self.window.groups_page.refresh()
        self.window.documents_page.refresh()
        self.window.settings_page.load_settings()
        self.window.logs_page.refresh()

        # Show window
        self.window.show()

        # Log startup
        BotLog.objects.create(level='info', message='应用启动成功')
        logger.info('Application started')

    def _connect_signals(self):
        """Connect UI signals to bot actions."""
        # Start/Stop bot
        self.window.startBotRequested.connect(self._start_bot)
        self.window.stopBotRequested.connect(self._stop_bot)

        # Refresh groups
        self.window.refreshGroupsRequested.connect(self._refresh_groups)

        # Bot signals to UI
        self.bot.statusChanged.connect(self._on_bot_status)
        self.bot.loginStatusChanged.connect(self._on_login_status)
        self.bot.logMessage.connect(self._on_log_message)
        self.bot.messageReceived.connect(self._on_message_received)
        self.bot.replySent.connect(self._on_reply_sent)
        self.bot.groupsUpdated.connect(self._on_groups_updated)

    def _start_bot(self):
        """Start the WeChat bot."""
        self.bot.start()

    def _stop_bot(self):
        """Stop the WeChat bot."""
        self.bot.stop()

    def _refresh_groups(self):
        """Refresh group list from WeChat API."""
        # Run in a separate thread to avoid blocking UI
        def _do_refresh():
            self.bot.check_login()
            self.bot.fetch_groups()

        t = threading.Thread(target=_do_refresh, daemon=True)
        t.start()

    def _on_bot_status(self, status):
        """Handle bot status change."""
        running = status == 'running'
        self.window.set_bot_running(running)
        self.window.dashboard_page.set_bot_status(running)

    def _on_login_status(self, info):
        """Handle login status update."""
        self.window.dashboard_page.set_login_status(info)

    def _on_log_message(self, level, message):
        """Handle log message from bot."""
        self.window.logs_page.add_log(level, message)
        # Also refresh dashboard activity table periodically
        self.window.dashboard_page.refresh()

    def _on_message_received(self, message):
        """Handle message received signal."""
        self.window.logs_page.add_log('info', message)

    def _on_reply_sent(self, message):
        """Handle reply sent signal."""
        self.window.logs_page.add_log('success', message)

    def _on_groups_updated(self):
        """Handle groups list updated signal."""
        self.window.groups_page.refresh()

    def run(self):
        """Run the application event loop."""
        return self.app.exec()


def main():
    """Main entry point."""
    app = App()
    sys.exit(app.run())


if __name__ == '__main__':
    main()
