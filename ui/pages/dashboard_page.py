"""
Dashboard page: overview cards and recent activity.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QFrame, QSizePolicy, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QBrush
from ..theme import COLORS
from ..widgets import CardWidget


class DashboardPage(QWidget):
    """Dashboard with stats cards and recent activity."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)

        # Title
        title = QLabel('仪表盘')
        title.setObjectName('PageTitle')
        layout.addWidget(title)

        subtitle = QLabel('系统运行状态概览')
        subtitle.setObjectName('PageSubtitle')
        layout.addWidget(subtitle)

        # Stats cards row
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(16)

        self.card_login = CardWidget('微信登录状态', '未检测', '📱', COLORS['accent'])
        self.card_bot = CardWidget('机器人状态', '已停止', '🤖', COLORS['text_muted'])
        self.card_docs = CardWidget('文档数量', '0', '📄', COLORS['success'])
        self.card_chunks = CardWidget('文本块数', '0', '🧩', COLORS['warning'])

        cards_layout.addWidget(self.card_login)
        cards_layout.addWidget(self.card_bot)
        cards_layout.addWidget(self.card_docs)
        cards_layout.addWidget(self.card_chunks)
        layout.addLayout(cards_layout)

        # Recent activity
        activity_label = QLabel('最近活动')
        activity_label.setStyleSheet(
            f'font-size: 16px; font-weight: bold; color: {COLORS["text_primary"]}; margin-top: 8px;'
        )
        layout.addWidget(activity_label)

        self.activity_table = QTableWidget()
        self.activity_table.setColumnCount(3)
        self.activity_table.setHorizontalHeaderLabels(['时间', '级别', '内容'])
        self.activity_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.activity_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.activity_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.activity_table.setColumnWidth(0, 160)
        self.activity_table.setColumnWidth(1, 80)
        self.activity_table.setAlternatingRowColors(True)
        self.activity_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.activity_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.activity_table.verticalHeader().setVisible(False)
        layout.addWidget(self.activity_table)

        layout.addStretch()

    def refresh(self):
        """Refresh dashboard data."""
        try:
            from core.models import Document, Chunk, BotLog, Group

            # Document count
            doc_count = Document.objects.filter(status='ready').count()
            self.card_docs.set_value(str(doc_count))

            # Chunk count
            chunk_count = Chunk.objects.count()
            self.card_chunks.set_value(str(chunk_count))

            # Selected groups count
            selected_count = Group.objects.filter(selected=True).count()
            self.card_login.set_value(f'{selected_count} 个群监听中' if selected_count > 0 else '未选择群')

            # Recent logs
            logs = BotLog.objects.all()[:20]
            self.activity_table.setRowCount(len(logs))
            level_colors = {
                'info': COLORS['accent'],
                'warning': COLORS['warning'],
                'error': COLORS['error'],
                'success': COLORS['success'],
            }
            for i, log in enumerate(logs):
                time_item = QTableWidgetItem(log.created_at.strftime('%Y-%m-%d %H:%M:%S'))
                time_item.setForeground(QBrush(QColor(COLORS['text_secondary'])))
                self.activity_table.setItem(i, 0, time_item)

                level_item = QTableWidgetItem(log.level)
                color = level_colors.get(log.level, COLORS['text_primary'])
                level_item.setForeground(QBrush(QColor(color)))
                self.activity_table.setItem(i, 1, level_item)

                msg_item = QTableWidgetItem(log.message[:100])
                self.activity_table.setItem(i, 2, msg_item)

        except Exception:
            pass

    def set_login_status(self, info):
        """Update login status card."""
        if info.get('logined'):
            nick = info.get('nickname', '')
            self.card_login.set_value(f'已登录 ({nick})')
            self.card_login.icon_label.setStyleSheet(
                f'color: {COLORS["success"]}; font-size: 32px;'
            )
        else:
            self.card_login.set_value('未登录')
            self.card_login.icon_label.setStyleSheet(
                f'color: {COLORS["error"]}; font-size: 32px;'
            )

    def set_bot_status(self, running):
        """Update bot status card."""
        if running:
            self.card_bot.set_value('运行中')
            self.card_bot.icon_label.setStyleSheet(
                f'color: {COLORS["success"]}; font-size: 32px;'
            )
        else:
            self.card_bot.set_value('已停止')
            self.card_bot.icon_label.setStyleSheet(
                f'color: {COLORS["text_muted"]}; font-size: 32px;'
            )
