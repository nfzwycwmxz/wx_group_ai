"""
Logs page: real-time bot activity logs.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QPlainTextEdit, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QTextCursor, QColor, QTextCharFormat, QFont
from ..theme import COLORS


class LogsPage(QWidget):
    """Real-time log viewer page."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        # Title
        title = QLabel('运行日志')
        title.setObjectName('PageTitle')
        layout.addWidget(title)

        subtitle = QLabel('查看机器人运行状态和消息处理记录')
        subtitle.setObjectName('PageSubtitle')
        layout.addWidget(subtitle)

        # Filter bar
        filter_bar = QHBoxLayout()

        filter_bar.addWidget(QLabel('级别筛选:'))
        self.combo_filter = QComboBox()
        self.combo_filter.addItems(['全部', '信息', '警告', '错误', '成功'])
        self.combo_filter.setFixedWidth(120)
        self.combo_filter.currentTextChanged.connect(self._apply_filter)
        filter_bar.addWidget(self.combo_filter)

        filter_bar.addStretch()

        self.btn_refresh = QPushButton('🔄 刷新')
        self.btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.refresh)
        filter_bar.addWidget(self.btn_refresh)

        self.btn_clear = QPushButton('🗑 清空日志')
        self.btn_clear.setObjectName('DangerButton')
        self.btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear.clicked.connect(self._clear_logs)
        filter_bar.addWidget(self.btn_clear)

        layout.addLayout(filter_bar)

        # Log text area
        self.log_text = QPlainTextEdit()
        self.log_text.setObjectName('LogTextEdit')
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumBlockCount(5000)  # Limit to 5000 lines
        layout.addWidget(self.log_text)

        self._all_logs = []  # Store all logs for filtering

    def add_log(self, level, message):
        """Add a log entry to the text area."""
        from datetime import datetime
        now = datetime.now().strftime('%H:%M:%S')

        color_map = {
            'info': COLORS['accent'],
            'warning': COLORS['warning'],
            'error': COLORS['error'],
            'success': COLORS['success'],
        }

        color = color_map.get(level, COLORS['text_primary'])
        level_text = {'info': 'INFO', 'warning': 'WARN', 'error': 'ERROR', 'success': 'OK'}.get(level, level.upper())

        # Store for filtering
        self._all_logs.append((level, f'[{now}] [{level_text}] {message}'))

        # Apply current filter
        current_filter = self.combo_filter.currentText()
        if current_filter == '全部' or current_filter == level_text:
            self._append_text(f'[{now}] [{level_text}] {message}', color)

    def _append_text(self, text, color):
        """Append colored text to the log area."""
        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        cursor.setCharFormat(fmt)
        cursor.insertText(text + '\n')

        # Auto-scroll to bottom
        self.log_text.setTextCursor(cursor)
        self.log_text.ensureCursorVisible()

    def refresh(self):
        """Reload logs from database."""
        try:
            from core.models import BotLog
            self.log_text.clear()
            self._all_logs = []

            logs = BotLog.objects.all()[:200]
            for log in reversed(logs):
                level = log.level
                now = log.created_at.strftime('%H:%M:%S')
                level_text = {'info': 'INFO', 'warning': 'WARN', 'error': 'ERROR', 'success': 'OK'}.get(level, level.upper())
                line = f'[{now}] [{level_text}] {log.message}'
                self._all_logs.append((level, line))

            self._apply_filter(self.combo_filter.currentText())
        except Exception:
            pass

    def _apply_filter(self, filter_text):
        """Apply log level filter."""
        self.log_text.clear()

        level_map = {'全部': None, '信息': 'info', '警告': 'warning', '错误': 'error', '成功': 'success'}
        filter_level = level_map.get(filter_text)

        color_map = {
            'info': COLORS['accent'],
            'warning': COLORS['warning'],
            'error': COLORS['error'],
            'success': COLORS['success'],
        }

        for level, line in self._all_logs:
            if filter_level is None or level == filter_level:
                color = color_map.get(level, COLORS['text_primary'])
                self._append_text(line, color)

    def _clear_logs(self):
        """Clear all logs."""
        try:
            from core.models import BotLog
            BotLog.objects.all().delete()
            self.log_text.clear()
            self._all_logs = []
        except Exception:
            pass
