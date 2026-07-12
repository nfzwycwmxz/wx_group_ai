"""
Custom reusable widgets for the application.
"""
from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton,
    QFrame, QSizePolicy, QGraphicsDropShadowEffect, QLineEdit
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QColor, QIcon


class CardWidget(QFrame):
    """A card container with title, value, and icon."""

    def __init__(self, title='', value='', icon='', color='#58a6ff', parent=None):
        super().__init__(parent)
        self.setObjectName('CardWidget')
        self.setMinimumHeight(110)
        self.setMinimumWidth(160)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)

        # Left: title + value
        left = QVBoxLayout()
        left.setSpacing(4)

        self.title_label = QLabel(title)
        self.title_label.setObjectName('CardTitle')
        left.addWidget(self.title_label)

        self.value_label = QLabel(value)
        self.value_label.setObjectName('CardValue')
        self.value_label.setWordWrap(True)
        left.addWidget(self.value_label)

        layout.addLayout(left)
        layout.addStretch()

        # Right: icon
        self.icon_label = QLabel(icon)
        self.icon_label.setObjectName('CardIcon')
        self.icon_label.setStyleSheet(f'color: {color}; font-size: 32px;')
        layout.addWidget(self.icon_label)

        # Shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)

    def set_value(self, value):
        self.value_label.setText(str(value))

    def set_title(self, title):
        self.title_label.setText(title)


class ToggleSwitch(QWidget):
    """A custom toggle switch widget."""

    toggled = pyqtSignal(bool)

    def __init__(self, checked=False, parent=None):
        super().__init__(parent)
        self._checked = checked
        self.setFixedSize(44, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def paintEvent(self, event):
        from PyQt6.QtGui import QPainter, QPen, QBrush
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Background
        if self._checked:
            color = QColor('#238636')
        else:
            color = QColor('#30363d')

        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(0, 0, 44, 24, 12, 12)

        # Circle
        if self._checked:
            x = 22
        else:
            x = 2
        painter.setBrush(QBrush(QColor('#e6edf3')))
        painter.drawEllipse(x, 2, 20, 20)

    def mousePressEvent(self, event):
        self._checked = not self._checked
        self.toggled.emit(self._checked)
        self.update()

    def isChecked(self):
        return self._checked

    def setChecked(self, checked):
        self._checked = checked
        self.toggled.emit(self._checked)
        self.update()


class SidebarButton(QPushButton):
    """A sidebar navigation button with icon support."""

    def __init__(self, text='', icon='', parent=None):
        super().__init__(parent)
        self.setObjectName('NavButton')
        self.setText(f'  {icon}  {text}' if icon else text)
        self.setCheckable(True)
        self.setMinimumHeight(40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)


class SearchBox(QLineEdit):
    """A search input box with rounded corners."""

    def __init__(self, placeholder='搜索...', parent=None):
        super().__init__(parent)
        self.setObjectName('SearchBox')
        self.setPlaceholderText(placeholder)
        self.setMinimumHeight(36)


class Badge(QLabel):
    """A small badge/pill label."""

    def __init__(self, text='', color='#3fb950', bg='rgba(63, 185, 80, 0.15)', parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"""
            color: {color};
            background-color: {bg};
            border-radius: 10px;
            padding: 2px 10px;
            font-size: 11px;
            font-weight: bold;
        """)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFixedHeight(20)
