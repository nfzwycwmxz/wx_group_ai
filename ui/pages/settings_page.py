"""
Settings page: configure DeepSeek API, WeChat API, and bot settings.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QGroupBox,
    QFormLayout, QScrollArea, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from ..theme import COLORS


class SettingsPage(QWidget):
    """Application settings page."""

    settingsSaved = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(32, 24, 32, 24)
        content_layout.setSpacing(20)

        # Title
        title = QLabel('设置')
        title.setObjectName('PageTitle')
        content_layout.addWidget(title)

        subtitle = QLabel('配置AI接口、微信接口和机器人参数')
        subtitle.setObjectName('PageSubtitle')
        content_layout.addWidget(subtitle)

        # ===== DeepSeek API Settings =====
        ds_group = QGroupBox('DeepSeek API 配置')
        ds_form = QFormLayout(ds_group)
        ds_form.setSpacing(12)
        ds_form.setContentsMargins(16, 20, 16, 16)

        self.input_api_key = QLineEdit()
        self.input_api_key.setPlaceholderText('sk-xxxxxxxxxxxxxxxx')
        self.input_api_key.setEchoMode(QLineEdit.EchoMode.Password)
        ds_form.addRow('API Key:', self.input_api_key)

        self.input_base_url = QLineEdit()
        self.input_base_url.setPlaceholderText('https://api.deepseek.com')
        ds_form.addRow('Base URL:', self.input_base_url)

        self.combo_model = QComboBox()
        self.combo_model.setEditable(True)
        self.combo_model.addItems(['deepseek-chat', 'deepseek-reasoner'])
        self.combo_model.setPlaceholderText('deepseek-chat')
        ds_form.addRow('模型:', self.combo_model)

        self.spin_max_tokens = QSpinBox()
        self.spin_max_tokens.setRange(100, 8192)
        self.spin_max_tokens.setValue(1024)
        ds_form.addRow('Max Tokens:', self.spin_max_tokens)

        self.spin_temperature = QDoubleSpinBox()
        self.spin_temperature.setRange(0.0, 2.0)
        self.spin_temperature.setSingleStep(0.1)
        self.spin_temperature.setValue(0.3)
        ds_form.addRow('Temperature:', self.spin_temperature)

        content_layout.addWidget(ds_group)

        # ===== WeChat API Settings =====
        wx_group = QGroupBox('微信 API 配置')
        wx_form = QFormLayout(wx_group)
        wx_form.setSpacing(12)
        wx_form.setContentsMargins(16, 20, 16, 16)

        self.input_wx_url = QLineEdit()
        self.input_wx_url.setPlaceholderText('http://127.0.0.1:23235')
        wx_form.addRow('API地址:', self.input_wx_url)

        self.spin_poll_interval = QSpinBox()
        self.spin_poll_interval.setRange(1, 60)
        self.spin_poll_interval.setValue(3)
        self.spin_poll_interval.setSuffix(' 秒')
        wx_form.addRow('轮询间隔:', self.spin_poll_interval)

        self.spin_webhook_port = QSpinBox()
        self.spin_webhook_port.setRange(1024, 65535)
        self.spin_webhook_port.setValue(9090)
        self.spin_webhook_port.valueChanged.connect(self._update_webhook_url)
        wx_form.addRow('Webhook端口:', self.spin_webhook_port)

        # Webhook callback URL display
        self.lbl_webhook_url = QLabel()
        self.lbl_webhook_url.setStyleSheet(
            f'color: {COLORS["accent"]}; font-size: 12px; font-family: Consolas, monospace;'
            f'background-color: {COLORS["bg_input"]}; padding: 6px 10px; border-radius: 4px;'
        )
        self.lbl_webhook_url.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        wx_form.addRow('回调地址:', self.lbl_webhook_url)

        # Hint label
        webhook_hint = QLabel('※ 端口修改后需重启应用生效；回调地址需在微信API服务中配置')
        webhook_hint.setObjectName('PageSubtitle')
        webhook_hint.setContentsMargins(0, 0, 0, 0)
        wx_form.addRow('', webhook_hint)

        content_layout.addWidget(wx_group)

        # ===== Bot Settings =====
        bot_group = QGroupBox('机器人配置')
        bot_form = QFormLayout(bot_group)
        bot_form.setSpacing(12)
        bot_form.setContentsMargins(16, 20, 16, 16)

        trigger_hint = QLabel('※ 群内@机器人即自动触发，无需设置关键词')
        trigger_hint.setObjectName('PageSubtitle')
        trigger_hint.setContentsMargins(0, 0, 0, 0)
        bot_form.addRow('触发方式:', trigger_hint)

        self.spin_top_k = QSpinBox()
        self.spin_top_k.setRange(1, 10)
        self.spin_top_k.setValue(3)
        bot_form.addRow('Top-K 检索数:', self.spin_top_k)

        content_layout.addWidget(bot_group)

        content_layout.addStretch()

        # Save button
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.btn_save = QPushButton('💾 保存设置')
        self.btn_save.setObjectName('PrimaryButton')
        self.btn_save.setMinimumWidth(160)
        self.btn_save.setMinimumHeight(40)
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.clicked.connect(self._save_settings)
        btn_layout.addWidget(self.btn_save)
        content_layout.addLayout(btn_layout)

        scroll.setWidget(content)

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.addWidget(scroll)

    def load_settings(self):
        """Load settings from database into the form.

        Each field is loaded independently so one corrupt/missing value
        does not cause all other fields to keep their constructor defaults,
        which would then overwrite the database on the next save.
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            from core.models import Setting
        except Exception as e:
            logger.error('load_settings: 无法导入Setting模型: %s', e)
            return

        def _safe(key, default, converter, setter):
            try:
                setter(converter(Setting.get(key, default)))
            except Exception as e:
                logger.warning('load_settings: 加载 %s 失败, 使用默认值 %s: %s', key, default, e)

        _safe('deepseek_api_key', '', str, self.input_api_key.setText)
        _safe('deepseek_base_url', 'https://api.deepseek.com/chat/completions', str, self.input_base_url.setText)
        _safe('deepseek_model', 'deepseek-chat', str, self.combo_model.setCurrentText)
        _safe('max_tokens', '1024', int, self.spin_max_tokens.setValue)
        _safe('temperature', '0.3', float, self.spin_temperature.setValue)
        _safe('wx_api_url', 'http://127.0.0.1:23235', str, self.input_wx_url.setText)
        _safe('poll_interval', '3', int, self.spin_poll_interval.setValue)
        _safe('webhook_port', '9090', int, self.spin_webhook_port.setValue)
        _safe('top_k', '3', int, self.spin_top_k.setValue)

        try:
            self._update_webhook_url()
        except Exception as e:
            logger.warning('load_settings: 更新webhook URL显示失败: %s', e)

    def _update_webhook_url(self):
        """Update the displayed webhook callback URL based on current port value."""
        port = self.spin_webhook_port.value()
        self.lbl_webhook_url.setText(f'http://127.0.0.1:{port}/api/webhook/message/')

    def _save_settings(self):
        """Save settings from form to database."""
        settings = {
            'deepseek_api_key': self.input_api_key.text().strip(),
            'deepseek_base_url': self.input_base_url.text().strip() or 'https://api.deepseek.com/chat/completions',
            'deepseek_model': self.combo_model.currentText(),
            'max_tokens': str(self.spin_max_tokens.value()),
            'temperature': str(self.spin_temperature.value()),
            'wx_api_url': self.input_wx_url.text().strip() or 'http://127.0.0.1:23235',
            'poll_interval': str(self.spin_poll_interval.value()),
            'webhook_port': str(self.spin_webhook_port.value()),
            'top_k': str(self.spin_top_k.value()),
        }
        self.settingsSaved.emit(settings)
