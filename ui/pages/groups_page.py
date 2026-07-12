"""
Groups page: list and select WeChat groups for monitoring.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QCheckBox, QListWidget, QListWidgetItem,
    QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QImage
import requests
from ..theme import COLORS
from ..widgets import SearchBox, ToggleSwitch
from ..widgets.doc_selector_dialog import DocSelectorDialog


class GroupsPage(QWidget):
    """Group management page."""

    refreshRequested = pyqtSignal()
    groupSelectionChanged = pyqtSignal(str, bool)
    clearGroupsRequested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        # Title row
        title_row = QHBoxLayout()
        title = QLabel('群管理')
        title.setObjectName('PageTitle')
        title_row.addWidget(title)
        title_row.addStretch()

        self.btn_refresh = QPushButton('🔄 刷新群列表')
        self.btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.refreshRequested.emit)
        title_row.addWidget(self.btn_refresh)
        layout.addLayout(title_row)

        subtitle = QLabel('选择需要监听@AI提问的微信群')
        subtitle.setObjectName('PageSubtitle')
        layout.addWidget(subtitle)

        # Search bar
        self.search_box = SearchBox('搜索群名称...')
        self.search_box.textChanged.connect(self._filter_groups)
        layout.addWidget(self.search_box)

        # Groups table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(['群名称', '群备注', '群ID', '监听', '选择知识库'])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(2, 240)
        self.table.setColumnWidth(3, 70)
        self.table.setColumnWidth(4, 170)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(50)
        self.table.setMinimumHeight(400)
        layout.addWidget(self.table)

        # Select all bar
        bottom_bar = QHBoxLayout()
        self.btn_select_all = QPushButton('全选')
        self.btn_select_all.clicked.connect(self._select_all)
        bottom_bar.addWidget(self.btn_select_all)

        self.btn_select_none = QPushButton('取消全选')
        self.btn_select_none.clicked.connect(self._select_none)
        bottom_bar.addWidget(self.btn_select_none)

        bottom_bar.addStretch()

        self.btn_clear = QPushButton('🗑 清除所有群')
        self.btn_clear.setObjectName('DangerButton')
        self.btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear.clicked.connect(self.clearGroupsRequested.emit)
        bottom_bar.addWidget(self.btn_clear)

        bottom_bar.addSpacing(8)
        self.status_label = QLabel('共 0 个群，已选择 0 个')
        self.status_label.setStyleSheet(f'color: {COLORS["text_secondary"]}; font-size: 12px;')
        bottom_bar.addWidget(self.status_label)
        layout.addLayout(bottom_bar)

    def refresh(self):
        """Refresh group list from database."""
        try:
            from core.models import Group
            groups = Group.objects.all().order_by('-selected', 'nickname')
            self._populate_table(groups)
        except Exception:
            pass

    def _populate_table(self, groups):
        """Populate the table with groups."""
        self.table.setRowCount(len(groups))
        selected_count = 0

        for i, group in enumerate(groups):
            # Name
            name_item = QTableWidgetItem(group.nickname or '(未命名)')
            self.table.setItem(i, 0, name_item)

            # Remarks
            remarks_item = QTableWidgetItem(group.remarks or '-')
            self.table.setItem(i, 1, remarks_item)

            # Room ID
            room_item = QTableWidgetItem(group.room_id)
            room_item.setForeground(Qt.GlobalColor.gray)
            self.table.setItem(i, 2, room_item)

            # Toggle switch
            toggle = ToggleSwitch(checked=group.selected)
            toggle.toggled.connect(lambda checked, rid=group.room_id: self._on_toggle(rid, checked))
            self.table.setCellWidget(i, 3, toggle)

            if group.selected:
                selected_count += 1

            # Knowledge base button
            doc_count = group.doc_count
            kb_btn = QPushButton(f'📚 选择知识库 ({doc_count}篇)' if doc_count else '📚 选择知识库')
            kb_btn.setStyleSheet(
                f'font-size: 12px; padding: 6px 16px; border: 1px solid {COLORS["border"]};'
                f'border-radius: 4px; background: transparent;'
            )
            kb_btn.setMinimumHeight(36)
            kb_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            kb_btn.clicked.connect(lambda checked, g=group: self._open_doc_selector(g))
            self.table.setCellWidget(i, 4, kb_btn)

        self.status_label.setText(f'共 {len(groups)} 个群，已选择 {selected_count} 个')

    def _on_toggle(self, room_id, checked):
        """Handle toggle switch change."""
        self.groupSelectionChanged.emit(room_id, checked)
        self.refresh()

    def _select_all(self):
        """Select all groups."""
        try:
            from core.models import Group
            Group.objects.all().update(selected=True)
            self.refresh()
        except Exception:
            pass

    def _select_none(self):
        """Deselect all groups."""
        try:
            from core.models import Group
            Group.objects.all().update(selected=False)
            self.refresh()
        except Exception:
            pass

    def _open_doc_selector(self, group):
        """Open document selector dialog for a group."""
        dialog = DocSelectorDialog(group, self)
        if dialog.exec() == DocSelectorDialog.DialogCode.Accepted:
            self.refresh()

    def _filter_groups(self, text):
        """Filter groups by search text."""
        try:
            from core.models import Group
            if text:
                groups = Group.objects.filter(
                    nickname__icontains=text
                ).order_by('-selected', 'nickname')
            else:
                groups = Group.objects.all().order_by('-selected', 'nickname')
            self._populate_table(groups)
        except Exception:
            pass
