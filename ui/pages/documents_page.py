"""
Documents page: upload, list, delete, and re-parse documents.
"""
import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
    QFileDialog, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QBrush, QDragEnterEvent, QDropEvent
from ..theme import COLORS


class UploadArea(QFrame):
    """Drag and drop upload area."""

    uploadRequested = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('UploadArea')
        self.setAcceptDrops(True)
        self.setMinimumHeight(120)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        hint = QLabel('📁 拖拽文件到此处，或点击选择文件')
        hint.setStyleSheet(
            f'font-size: 15px; color: {COLORS["text_secondary"]};'
        )
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)

        sub_hint = QLabel('支持 PDF、DOCX、TXT 格式')
        sub_hint.setStyleSheet(
            f'font-size: 12px; color: {COLORS["text_muted"]};'
        )
        sub_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(sub_hint)

        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.mousePressEvent = lambda e: self._open_file_dialog()

    def _open_file_dialog(self):
        """Open file selection dialog."""
        paths, _ = QFileDialog.getOpenFileNames(
            self, '选择文档', '',
            '文档文件 (*.pdf *.docx *.txt);;PDF文件 (*.pdf);;Word文档 (*.docx);;文本文件 (*.txt);;所有文件 (*)'
        )
        if paths:
            self.uploadRequested.emit(paths)

    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter event."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        """Handle drop event."""
        urls = event.mimeData().urls()
        paths = []
        for url in urls:
            path = url.toLocalFile()
            ext = os.path.splitext(path)[1].lower()
            if ext in ('.pdf', '.docx', '.txt'):
                paths.append(path)
        if paths:
            self.uploadRequested.emit(paths)


class DocumentsPage(QWidget):
    """Document management page."""

    uploadRequested = pyqtSignal(list)
    deleteRequested = pyqtSignal(int)
    reparseRequested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        # Title
        title = QLabel('文档管理')
        title.setObjectName('PageTitle')
        layout.addWidget(title)

        subtitle = QLabel('上传文档到知识库，系统将自动解析并建立检索索引')
        subtitle.setObjectName('PageSubtitle')
        layout.addWidget(subtitle)

        # Upload area
        self.upload_area = UploadArea()
        self.upload_area.uploadRequested.connect(self.uploadRequested.emit)
        layout.addWidget(self.upload_area)

        # Documents table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(['文档名称', '类型', '大小', '文本块数', '状态', '操作'])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(1, 60)
        self.table.setColumnWidth(2, 100)
        self.table.setColumnWidth(3, 80)
        self.table.setColumnWidth(4, 80)
        self.table.setColumnWidth(5, 140)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setMinimumHeight(300)
        layout.addWidget(self.table)

    def refresh(self):
        """Refresh document list."""
        try:
            from core.models import Document
            docs = Document.objects.all().order_by('-uploaded_at')
            self.table.setRowCount(len(docs))

            status_map = {
                'pending': ('待处理', COLORS['warning']),
                'processing': ('处理中', COLORS['accent']),
                'ready': ('就绪', COLORS['success']),
                'error': ('错误', COLORS['error']),
            }

            for i, doc in enumerate(docs):
                self.table.setItem(i, 0, QTableWidgetItem(doc.title))

                type_item = QTableWidgetItem(doc.file_type.upper())
                type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 1, type_item)

                size_str = self._format_size(doc.file_size)
                size_item = QTableWidgetItem(size_str)
                size_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 2, size_item)

                chunk_item = QTableWidgetItem(str(doc.chunk_count))
                chunk_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 3, chunk_item)

                status_text, status_color = status_map.get(doc.status, (doc.status, COLORS['text_secondary']))
                status_item = QTableWidgetItem(status_text)
                status_item.setForeground(QBrush(QColor(status_color)))
                status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 4, status_item)

                # Action buttons
                btn_widget = QFrame()
                btn_layout = QHBoxLayout(btn_widget)
                btn_layout.setContentsMargins(4, 4, 4, 4)
                btn_layout.setSpacing(4)

                btn_reparse = QPushButton('重新解析')
                btn_reparse.setStyleSheet(
                    f'font-size: 11px; padding: 2px 8px; border: 1px solid {COLORS["border"]};'
                    f'border-radius: 4px; background: transparent;'
                )
                btn_reparse.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_reparse.clicked.connect(lambda checked, did=doc.id: self.reparseRequested.emit(did))
                btn_layout.addWidget(btn_reparse)

                btn_delete = QPushButton('删除')
                btn_delete.setObjectName('DangerButton')
                btn_delete.setStyleSheet(
                    f'font-size: 11px; padding: 2px 8px; border: 1px solid {COLORS["error"]};'
                    f'border-radius: 4px; background: transparent; color: {COLORS["error"]};'
                )
                btn_delete.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_delete.clicked.connect(lambda checked, did=doc.id: self.deleteRequested.emit(did))
                btn_layout.addWidget(btn_delete)

                self.table.setCellWidget(i, 5, btn_widget)

        except Exception:
            pass

    def _format_size(self, size):
        """Format file size to human-readable string."""
        if size < 1024:
            return f'{size} B'
        elif size < 1024 * 1024:
            return f'{size / 1024:.1f} KB'
        elif size < 1024 * 1024 * 1024:
            return f'{size / (1024 * 1024):.1f} MB'
        else:
            return f'{size / (1024 * 1024 * 1024):.1f} GB'
