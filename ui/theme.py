"""
Dark theme QSS stylesheet for the application.
GitHub Dark inspired color scheme.
"""

# Color palette
COLORS = {
    'bg_main': '#0d1117',        # Main background
    'bg_card': '#161b22',        # Card/surface background
    'bg_sidebar': '#010409',     # Sidebar (darkest)
    'bg_hover': '#1f2937',       # Hover state
    'bg_input': '#0d1117',       # Input fields
    'accent': '#58a6ff',         # Primary accent (bright blue)
    'accent_hover': '#79b8ff',   # Accent hover
    'success': '#3fb950',        # Success (green)
    'warning': '#d29922',        # Warning (yellow)
    'error': '#f85149',          # Error (red)
    'text_primary': '#e6edf3',   # Primary text
    'text_secondary': '#8b949e', # Secondary text
    'text_muted': '#6e7681',     # Muted text
    'border': '#30363d',         # Borders
    'border_light': '#21262d',   # Lighter borders
}

QSS = f"""
/* ===== Global ===== */
QWidget {{
    background-color: {COLORS['bg_main']};
    color: {COLORS['text_primary']};
    font-family: 'Segoe UI', 'Microsoft YaHei UI', 'Microsoft YaHei', sans-serif;
    font-size: 14px;
}}

/* ===== Sidebar ===== */
#Sidebar {{
    background-color: {COLORS['bg_sidebar']};
    border-right: 1px solid {COLORS['border']};
}}

#LogoLabel {{
    color: {COLORS['accent']};
    font-size: 18px;
    font-weight: bold;
    padding: 8px;
}}

#NavButton {{
    text-align: left;
    padding: 10px 16px;
    border: none;
    border-radius: 6px;
    margin: 2px 8px;
    color: {COLORS['text_secondary']};
    background: transparent;
    font-size: 14px;
}}

#NavButton:hover {{
    background-color: {COLORS['bg_hover']};
    color: {COLORS['text_primary']};
}}

#NavButton:checked {{
    background-color: {COLORS['bg_hover']};
    color: {COLORS['accent']};
    border-left: 3px solid {COLORS['accent']};
    padding-left: 13px;
}}

#StartButton {{
    background-color: {COLORS['success']};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: bold;
    font-size: 14px;
}}

#StartButton:hover {{
    background-color: #2ea043;
}}

#StartButton:disabled {{
    background-color: {COLORS['border']};
    color: {COLORS['text_muted']};
}}

#StopButton {{
    background-color: {COLORS['error']};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: bold;
    font-size: 14px;
}}

#StopButton:hover {{
    background-color: #da3633;
}}

#StopButton:disabled {{
    background-color: {COLORS['border']};
    color: {COLORS['text_muted']};
}}

/* ===== Cards ===== */
#CardWidget {{
    background-color: {COLORS['bg_card']};
    border: 1px solid {COLORS['border']};
    border-radius: 12px;
    padding: 20px;
}}

#CardTitle {{
    font-size: 13px;
    color: {COLORS['text_secondary']};
    font-weight: normal;
}}

#CardValue {{
    font-size: 22px;
    color: {COLORS['text_primary']};
    font-weight: bold;
}}

#CardIcon {{
    font-size: 24px;
}}

/* ===== Page Title ===== */
#PageTitle {{
    font-size: 22px;
    font-weight: bold;
    color: {COLORS['text_primary']};
    padding: 0 0 8px 0;
}}

#PageSubtitle {{
    font-size: 13px;
    color: {COLORS['text_secondary']};
    padding-bottom: 16px;
}}

/* ===== Buttons ===== */
QPushButton {{
    background-color: {COLORS['bg_card']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
}}

QPushButton:hover {{
    background-color: {COLORS['bg_hover']};
    border-color: {COLORS['accent']};
}}

QPushButton:pressed {{
    background-color: {COLORS['border']};
}}

QPushButton:disabled {{
    color: {COLORS['text_muted']};
    background-color: {COLORS['bg_card']};
}}

#PrimaryButton {{
    background-color: {COLORS['accent']};
    color: white;
    border: none;
    font-weight: bold;
}}

#PrimaryButton:hover {{
    background-color: {COLORS['accent_hover']};
}}

#PrimaryButton:disabled {{
    background-color: {COLORS['border']};
    color: {COLORS['text_muted']};
}}

#DangerButton {{
    background-color: transparent;
    color: {COLORS['error']};
    border: 1px solid {COLORS['error']};
}}

#DangerButton:hover {{
    background-color: {COLORS['error']};
    color: white;
}}

/* ===== Input Fields ===== */
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
    background-color: {COLORS['bg_input']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    selection-background-color: {COLORS['accent']};
    selection-color: white;
}}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 1px solid {COLORS['accent']};
}}

QLineEdit:disabled {{
    color: {COLORS['text_muted']};
    background-color: {COLORS['bg_card']};
}}

/* ComboBox dropdown */
QComboBox::drop-down {{
    border: none;
    width: 30px;
}}

QComboBox::down-arrow {{
    image: none;
    width: 0;
    height: 0;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 6px solid {COLORS['text_secondary']};
    margin-right: 10px;
}}

QComboBox QAbstractItemView {{
    background-color: {COLORS['bg_card']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    selection-background-color: {COLORS['bg_hover']};
    selection-color: {COLORS['accent']};
    padding: 4px;
    outline: none;
}}

/* ===== Tables ===== */
QTableWidget {{
    background-color: {COLORS['bg_card']};
    alternate-background-color: {COLORS['bg_main']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    gridline-color: {COLORS['border_light']};
    outline: none;
}}

QTableWidget::item {{
    padding: 8px 12px;
    border-bottom: 1px solid {COLORS['border_light']};
}}

QTableWidget::item:selected {{
    background-color: {COLORS['bg_hover']};
    color: {COLORS['accent']};
}}

QHeaderView::section {{
    background-color: {COLORS['bg_sidebar']};
    color: {COLORS['text_secondary']};
    padding: 8px 12px;
    border: none;
    border-bottom: 1px solid {COLORS['border']};
    border-right: 1px solid {COLORS['border_light']};
    font-weight: bold;
    font-size: 12px;
}}

QTableWidget::item:hover {{
    background-color: {COLORS['bg_hover']};
}}

/* ===== Scroll Area ===== */
QScrollArea {{
    background-color: transparent;
    border: none;
}}

QScrollBar:vertical {{
    background-color: transparent;
    width: 10px;
    margin: 0;
    border-radius: 5px;
}}

QScrollBar::handle:vertical {{
    background-color: {COLORS['border']};
    min-height: 30px;
    border-radius: 5px;
    margin: 2px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {COLORS['text_muted']};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
    background: none;
}}

QScrollBar:horizontal {{
    background-color: transparent;
    height: 10px;
    margin: 0;
    border-radius: 5px;
}}

QScrollBar::handle:horizontal {{
    background-color: {COLORS['border']};
    min-width: 30px;
    border-radius: 5px;
    margin: 2px;
}}

QScrollBar::handle:horizontal:hover {{
    background-color: {COLORS['text_muted']};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0;
    background: none;
}}

/* ===== Labels ===== */
QLabel {{
    color: {COLORS['text_primary']};
    background: transparent;
}}

/* ===== Group Box ===== */
QGroupBox {{
    background-color: {COLORS['bg_card']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 16px;
    font-size: 14px;
    font-weight: bold;
    color: {COLORS['accent']};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    left: 16px;
}}

/* ===== CheckBox ===== */
QCheckBox {{
    color: {COLORS['text_primary']};
    spacing: 8px;
    background: transparent;
}}

QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border: 2px solid {COLORS['border']};
    border-radius: 4px;
    background-color: {COLORS['bg_input']};
}}

QCheckBox::indicator:hover {{
    border-color: {COLORS['accent']};
}}

QCheckBox::indicator:checked {{
    background-color: {COLORS['accent']};
    border-color: {COLORS['accent']};
    image: none;
}}

/* ===== Status indicators ===== */
#StatusDotOnline {{
    color: {COLORS['success']};
    font-size: 16px;
}}

#StatusDotOffline {{
    color: {COLORS['text_muted']};
    font-size: 16px;
}}

/* ===== Upload Area ===== */
#UploadArea {{
    background-color: {COLORS['bg_card']};
    border: 2px dashed {COLORS['border']};
    border-radius: 12px;
    padding: 40px;
    text-align: center;
}}

#UploadArea:hover {{
    border-color: {COLORS['accent']};
    background-color: {COLORS['bg_hover']};
}}

/* ===== Log Text Edit ===== */
#LogTextEdit {{
    background-color: {COLORS['bg_sidebar']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 12px;
    font-family: 'Cascadia Code', 'Consolas', 'Courier New', monospace;
    font-size: 12px;
}}

/* ===== Search Box ===== */
#SearchBox {{
    background-color: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 20px;
    padding: 8px 16px 8px 36px;
    font-size: 13px;
}}

#SearchBox:focus {{
    border: 1px solid {COLORS['accent']};
}}

/* ===== Tool Button ===== */
QToolButton {{
    background-color: transparent;
    color: {COLORS['text_secondary']};
    border: none;
    border-radius: 4px;
    padding: 4px 8px;
}}

QToolButton:hover {{
    background-color: {COLORS['bg_hover']};
    color: {COLORS['text_primary']};
}}
"""


def apply_theme(app):
    """Apply the dark theme to a QApplication."""
    app.setStyleSheet(QSS)
