"""
Document selector dialog: select which documents a group can access.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QScrollArea, QWidget, QFrame
)
from PyQt6.QtCore import Qt
from ..theme import COLORS


class DocSelectorDialog(QDialog):
    """Dialog for selecting documents assigned to a group."""

    def __init__(self, group, parent=None):
        super().__init__(parent)
        self.group = group
        self.setWindowTitle(f'选择知识库 — {group.nickname or group.room_id}')
        self.setMinimumSize(500, 400)
        self.resize(560, 480)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        # Header
        title = QLabel(f'为群「{group.nickname or group.room_id}」分配知识库文档')
        title.setStyleSheet(f'font-size: 15px; font-weight: bold; color: {COLORS["text_primary"]};')
        title.setWordWrap(True)
        layout.addWidget(title)

        hint = QLabel('勾选的文档将被该群使用。未选择任何文档时，该群可使用全部文档。')
        hint.setStyleSheet(f'font-size: 12px; color: {COLORS["text_secondary"]};')
        hint.setWordWrap(True)
        layout.addWidget(hint)

        # Document list
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.doc_container = QWidget()
        self.doc_layout = QVBoxLayout(self.doc_container)
        self.doc_layout.setContentsMargins(0, 0, 0, 0)
        self.doc_layout.setSpacing(4)
        scroll.setWidget(self.doc_container)

        layout.addWidget(scroll, stretch=1)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self.btn_select_all = QPushButton('全选')
        self.btn_select_all.clicked.connect(self._select_all)
        btn_row.addWidget(self.btn_select_all)

        self.btn_select_none = QPushButton('清除选择')
        self.btn_select_none.clicked.connect(self._select_none)
        btn_row.addWidget(self.btn_select_none)

        btn_row.addStretch()

        btn_cancel = QPushButton('取消')
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        btn_save = QPushButton('保存')
        btn_save.setObjectName('PrimaryButton')
        btn_save.clicked.connect(self._save)
        btn_row.addWidget(btn_save)

        layout.addLayout(btn_row)

        # Load current state
        self._load_documents()

    def _load_documents(self):
        """Load document list with current selection state."""
        from core.models import Document
        docs = Document.objects.filter(status='ready').order_by('-uploaded_at')
        assigned_ids = set(self.group.documents.values_list('id', flat=True))

        # Clear existing checkboxes
        while self.doc_layout.count():
            item = self.doc_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self._checkboxes = []

        if not docs.exists():
            no_docs = QLabel('暂无已就绪的文档，请先上传文档。')
            no_docs.setStyleSheet(f'color: {COLORS["text_muted"]}; font-size: 13px; padding: 16px;')
            no_docs.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.doc_layout.addWidget(no_docs)
            return

        for doc in docs:
            cb = QCheckBox(f'{doc.title}  ({doc.file_type.upper()}, {doc.chunk_count}块)')
            cb.setChecked(doc.id in assigned_ids)
            cb.setStyleSheet(f'font-size: 13px; color: {COLORS["text_primary"]}; padding: 4px 8px;')
            self._checkboxes.append((cb, doc.id))
            self.doc_layout.addWidget(cb)

        self.doc_layout.addStretch()

    def _select_all(self):
        for cb, _ in self._checkboxes:
            cb.setChecked(True)

    def _select_none(self):
        for cb, _ in self._checkboxes:
            cb.setChecked(False)

    def _save(self):
        """Save document assignments."""
        selected_ids = [doc_id for cb, doc_id in self._checkboxes if cb.isChecked()]
        self.group.documents.set(selected_ids)
        self.accept()
