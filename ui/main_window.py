"""
Main window with sidebar navigation and page switching.
"""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QStackedWidget, QFrame, QSizePolicy, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon

from .theme import COLORS
from .widgets import SidebarButton
from .pages.dashboard_page import DashboardPage
from .pages.groups_page import GroupsPage
from .pages.documents_page import DocumentsPage
from .pages.settings_page import SettingsPage
from .pages.logs_page import LogsPage


class MainWindow(QMainWindow):
    """Main application window with sidebar navigation."""

    # Signals
    startBotRequested = pyqtSignal()
    stopBotRequested = pyqtSignal()
    refreshGroupsRequested = pyqtSignal()

    def __init__(self, bm25_engine=None, parent=None):
        super().__init__(parent)
        self.bm25_engine = bm25_engine
        self.setWindowTitle('微信群AI知识库助手')
        self.setMinimumSize(1100, 700)
        self.resize(1200, 800)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ===== Sidebar =====
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)

        # ===== Content Area =====
        content = QFrame()
        content.setObjectName('ContentArea')
        content.setStyleSheet(f'background-color: {COLORS["bg_main"]};')
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Page stack
        self.page_stack = QStackedWidget()
        self.page_stack.setObjectName('PageStack')

        # Create pages
        self.dashboard_page = DashboardPage()
        self.groups_page = GroupsPage()
        self.documents_page = DocumentsPage()
        self.settings_page = SettingsPage()
        self.logs_page = LogsPage()

        self.page_stack.addWidget(self.dashboard_page)
        self.page_stack.addWidget(self.groups_page)
        self.page_stack.addWidget(self.documents_page)
        self.page_stack.addWidget(self.settings_page)
        self.page_stack.addWidget(self.logs_page)

        content_layout.addWidget(self.page_stack)
        main_layout.addWidget(content, stretch=1)

        # Connect navigation
        self.nav_buttons = [
            self.btn_dashboard,
            self.btn_groups,
            self.btn_documents,
            self.btn_settings,
            self.btn_logs,
        ]
        for i, btn in enumerate(self.nav_buttons):
            btn.clicked.connect(lambda checked, idx=i: self._switch_page(idx))

        # Default to dashboard
        self.btn_dashboard.setChecked(True)
        self.page_stack.setCurrentIndex(0)

        # Connect page signals
        self.groups_page.refreshRequested.connect(self.refreshGroupsRequested.emit)
        self.groups_page.groupSelectionChanged.connect(self._on_group_selection_changed)
        self.groups_page.clearGroupsRequested.connect(self._on_clear_groups)
        self.documents_page.uploadRequested.connect(self._on_upload_requested)
        self.documents_page.deleteRequested.connect(self._on_delete_document)
        self.documents_page.reparseRequested.connect(self._on_reparse_document)
        self.settings_page.settingsSaved.connect(self._on_settings_saved)

    def _create_sidebar(self):
        """Create the sidebar widget."""
        sidebar = QFrame()
        sidebar.setObjectName('Sidebar')
        sidebar.setFixedWidth(220)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 16, 0, 16)
        layout.setSpacing(0)

        # Logo
        logo = QLabel('  🤖 AI知识库助手')
        logo.setObjectName('LogoLabel')
        logo.setMinimumHeight(48)
        layout.addWidget(logo)

        layout.addSpacing(24)

        # Navigation buttons
        self.btn_dashboard = SidebarButton('仪表盘', '📊')
        layout.addWidget(self.btn_dashboard)

        self.btn_groups = SidebarButton('群管理', '👥')
        layout.addWidget(self.btn_groups)

        self.btn_documents = SidebarButton('文档管理', '📄')
        layout.addWidget(self.btn_documents)

        self.btn_settings = SidebarButton('设置', '⚙️')
        layout.addWidget(self.btn_settings)

        self.btn_logs = SidebarButton('运行日志', '📋')
        layout.addWidget(self.btn_logs)

        layout.addStretch()

        # Bot status indicator
        self.bot_status_label = QLabel('  ⏸ 机器人未运行')
        self.bot_status_label.setStyleSheet(
            f'color: {COLORS["text_secondary"]}; font-size: 12px; padding: 8px 16px;'
        )
        layout.addWidget(self.bot_status_label)

        # Start/Stop buttons
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(12, 8, 12, 8)
        btn_layout.setSpacing(8)

        self.btn_start = QPushButton('▶ 启动')
        self.btn_start.setObjectName('StartButton')
        self.btn_start.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_start.clicked.connect(self.startBotRequested.emit)
        btn_layout.addWidget(self.btn_start)

        self.btn_stop = QPushButton('■ 停止')
        self.btn_stop.setObjectName('StopButton')
        self.btn_stop.setEnabled(False)
        self.btn_stop.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_stop.clicked.connect(self.stopBotRequested.emit)
        btn_layout.addWidget(self.btn_stop)

        layout.addLayout(btn_layout)

        return sidebar

    def _switch_page(self, index):
        """Switch to the page at the given index."""
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
        self.page_stack.setCurrentIndex(index)

        # Refresh data when switching to certain pages
        if index == 0:
            self.dashboard_page.refresh()
        elif index == 1:
            self.groups_page.refresh()
        elif index == 2:
            self.documents_page.refresh()
        elif index == 4:
            self.logs_page.refresh()

    def set_bot_running(self, running):
        """Update UI when bot starts/stops."""
        self.btn_start.setEnabled(not running)
        self.btn_stop.setEnabled(running)
        if running:
            self.bot_status_label.setText('  🟢 机器人运行中')
            self.bot_status_label.setStyleSheet(
                f'color: {COLORS["success"]}; font-size: 12px; padding: 8px 16px;'
            )
        else:
            self.bot_status_label.setText('  ⏸ 机器人未运行')
            self.bot_status_label.setStyleSheet(
                f'color: {COLORS["text_secondary"]}; font-size: 12px; padding: 8px 16px;'
            )

    def _on_group_selection_changed(self, room_id, selected):
        """Handle group selection change."""
        from core.models import Group
        try:
            group = Group.objects.get(room_id=room_id)
            group.selected = selected
            group.save()
        except Group.DoesNotExist:
            pass

    def _on_clear_groups(self):
        """Handle clear all groups request with confirmation."""
        from core.models import Group
        reply = QMessageBox.question(
            self,
            '确认清除',
            '确定要清除所有群数据吗？\n此操作不可撤销。',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            count, _ = Group.objects.all().delete()
            self.groups_page.refresh()
            self.logs_page.add_log('info', f'已清除 {count} 个群数据')

    def _on_upload_requested(self, file_paths):
        """Handle document upload request."""
        from core.models import Document, Chunk
        from core.document_parser import process_document
        import os

        for file_path in file_paths:
            filename = os.path.basename(file_path)
            ext = os.path.splitext(filename)[1].lower().lstrip('.')

            if ext not in ('pdf', 'docx', 'txt'):
                continue

            doc = Document.objects.create(
                title=filename,
                file_path=file_path,
                file_type=ext,
                file_size=os.path.getsize(file_path),
                status='pending',
            )

            # Process in background (simplified - process immediately)
            try:
                process_document(doc.id)
                # Sync new chunks to BM25 index
                if self.bm25_engine:
                    new_chunks = list(Chunk.objects.filter(document=doc).order_by('id'))
                    if new_chunks:
                        self.bm25_engine.add_chunks(new_chunks)
                self.documents_page.refresh()
            except Exception as e:
                doc.status = 'error'
                doc.error_message = str(e)
                doc.save()

        self.documents_page.refresh()

    def _on_delete_document(self, doc_id):
        """Handle document deletion request."""
        from core.models import Document, Chunk
        try:
            doc = Document.objects.get(id=doc_id)
            # Remove from BM25 index first
            if self.bm25_engine:
                self.bm25_engine.remove_document(doc_id)
            # Delete file if exists
            import os
            if os.path.exists(doc.file_path):
                pass  # Don't delete the actual file, just the DB record
            Chunk.objects.filter(document=doc).delete()
            doc.delete()
        except Document.DoesNotExist:
            pass
        self.documents_page.refresh()

    def _on_reparse_document(self, doc_id):
        """Handle document re-parse request."""
        from core.document_parser import process_document
        from core.models import Chunk
        try:
            # Remove old chunks from BM25 index before re-parsing
            if self.bm25_engine:
                self.bm25_engine.remove_document(doc_id)
            process_document(doc_id)
            # Add new chunks to BM25 index
            if self.bm25_engine:
                new_chunks = list(Chunk.objects.filter(document_id=doc_id).order_by('id'))
                if new_chunks:
                    self.bm25_engine.add_chunks(new_chunks)
        except Exception:
            pass
        self.documents_page.refresh()

    def _on_settings_saved(self, settings_dict):
        """Handle settings save."""
        from core.models import Setting
        try:
            for key, value in settings_dict.items():
                Setting.set(key, value)
            self.logs_page.add_log('info', '设置已保存')
            QMessageBox.information(self, '保存成功', '设置已成功保存到数据库。')
        except Exception as e:
            self.logs_page.add_log('error', f'设置保存失败: {e}')
            QMessageBox.critical(self, '保存失败', f'设置保存失败: {e}')
