"""
WeChat bot: receives messages via webhook push, processes @mentions, and replies via PyWxRobot4 API.
"""
import time
import logging
import queue
import requests
from datetime import datetime, timedelta
from PyQt6.QtCore import QThread, pyqtSignal
from django.utils import timezone
from django.db import close_old_connections

from .models import Setting, Group, BotLog, Document, Chunk
from .bm25_engine import BM25Engine
from .deepseek_client import DeepSeekClient
from .document_parser import process_document

logger = logging.getLogger(__name__)


class WxBot(QThread):
    """微信机器人线程 - 通过webhook推送接收消息并处理@提及"""

    # Qt signals for UI updates
    statusChanged = pyqtSignal(str)        # bot status: running/stopped
    loginStatusChanged = pyqtSignal(dict)  # WeChat login info
    messageReceived = pyqtSignal(str)      # log message when message received
    replySent = pyqtSignal(str)            # log message when reply sent
    logMessage = pyqtSignal(str, str)      # (level, message) for UI log
    groupsUpdated = pyqtSignal()           # groups list refreshed

    def __init__(self, bm25_engine, message_queue=None, parent=None):
        super().__init__(parent)
        self.bm25_engine = bm25_engine
        self.message_queue = message_queue
        self._running = False
        self._wxpid = None
        self._login_nickname = ''
        self._login_wxid = ''

    @property
    def api_base(self):
        return Setting.get('wx_api_url', 'http://127.0.0.1:23235')

    def _api_get(self, path):
        """GET request to WeChat API"""
        try:
            resp = requests.get(f'{self.api_base}{path}', timeout=10)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f'API GET {path} failed: {e}')
            return None

    def _api_post(self, path, data=None):
        """POST request to WeChat API"""
        try:
            resp = requests.post(f'{self.api_base}{path}', json=data or {}, timeout=10)
            # 某些端点(如/other/chatmsgs)在无数据时返回404+JSON body，不是真正的错误
            if resp.status_code == 404:
                return resp.json()
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f'API POST {path} failed: {e}')
            return None

    def check_login(self):
        """检查微信登录状态"""
        users = self._api_get('/getusers')
        if users and len(users) > 0:
            user = users[0]
            self._wxpid = user.get('pid')
            self._login_nickname = user.get('nickname', '')
            self._login_wxid = user.get('wxid', '')
            self.loginStatusChanged.emit({
                'logined': user.get('logined') == 1,
                'nickname': user.get('nickname', ''),
                'wxid': user.get('wxid', ''),
                'phone': user.get('phone', ''),
            })
            return True
        else:
            self.loginStatusChanged.emit({'logined': False, 'nickname': '', 'wxid': '', 'phone': ''})
            return False

    def fetch_groups(self):
        """获取群列表并更新数据库"""
        data = self._api_post('/room/list')
        if not data or not isinstance(data, list):
            return 0

        saved_count = 0
        for room in data:
            room_id = room.get('wxid', '')
            if not room_id or '@chatroom' not in room_id:
                continue
            nickname = room.get('nickname', '')
            remarks = room.get('remarks', '')
            avatar = room.get('small_head_url', '')

            obj, created = Group.objects.update_or_create(
                room_id=room_id,
                defaults={
                    'nickname': nickname,
                    'remarks': remarks,
                    'avatar_url': avatar,
                }
            )
            saved_count += 1

        self.groupsUpdated.emit()
        return saved_count

    def send_text(self, room_id, content, atlist=None):
        """发送文本消息到群"""
        data = {
            'wxid': room_id,
            'content': content,
        }
        if self._wxpid:
            data['wxpid'] = self._wxpid
        if atlist:
            data['atlist'] = atlist

        result = self._api_post('/send/text', data)
        return result is not None

    def poll_group_messages(self, room_id):
        """轮询单个群的新消息"""
        now = int(time.time())
        # Get messages from last poll time or last 60 seconds
        start_time = self._last_poll_time.get(room_id, now - 60)

        data = {
            'wxid': room_id,
            'start_time': start_time,
            'end_time': now,
            'max_count': 100,
        }
        if self._wxpid:
            data['wxpid'] = self._wxpid

        result = self._api_post('/other/chatmsgs', data)
        self._last_poll_time[room_id] = now

        if not result or not isinstance(result, list):
            return []

        # Filter for text messages from others (not self)
        messages = []
        for msg in result:
            msg_type = msg.get('message_type', '')
            room_sender = msg.get('room_sender', '')
            # Skip messages sent by the bot itself
            if self._login_wxid and room_sender == self._login_wxid:
                continue
            # Only process text messages
            if msg_type != '文本':
                continue
            content = msg.get('message_content', '')
            if not content:
                continue
            sender_nick = msg.get('room_sender_nickname', '') or msg.get('sender_nickname', '')
            messages.append({
                'room_id': room_id,
                'content': content,
                'sender': room_sender,
                'sender_nick': sender_nick,
                'server_id': msg.get('server_id', ''),
                'create_time': msg.get('create_time', ''),
            })

        return messages

    def process_message(self, msg):
        """
        处理单条消息: 检查@提及 → BM25检索 → DeepSeek回答 → 发送回复

        仅通过微信原生@提及触发: 消息以 "@{机器人昵称}" 开头 (如 "@nfzwy 你好")
        不再使用自定义触发关键词。

        Args:
            msg: dict with room_id, content, sender, sender_nick
        """
        content = msg['content']

        # 检查是否以@机器人昵称开头 (微信原生@提及)
        question = None
        if not self._login_nickname:
            self.log_and_emit('warning', '未获取到登录昵称，无法匹配@提及，请重新启动机器人')
            return

        at_mention = f'@{self._login_nickname}'
        if content.startswith(at_mention):
            # 去掉@昵称，并处理微信特殊空格(\u2005等)
            question = content[len(at_mention):].lstrip('\u2005\u0020\u00a0\u3000').strip()
        else:
            # 调试日志: 帮助排查@不匹配的问题
            self.log_and_emit('info', f'消息未匹配@提及。期望: "{at_mention}", 实际: "{content[:50]}"')
            return

        # @提及后无实际内容
        if not question:
            return

        room_id = msg['room_id']
        sender_nick = msg.get('sender_nick', '')

        self.messageReceived.emit(
            f'📨 [{sender_nick}] 在群 {room_id} 提问: {question}'
        )
        self.log_and_emit('info', f'收到提问: {question}')

        # BM25 search
        top_k = int(Setting.get('top_k', '3'))
        results = self.bm25_engine.search(question, top_k=top_k)

        # 按群关联的知识库文档过滤搜索结果
        # 若群有关联文档，仅使用关联文档的检索结果；否则使用全部文档
        try:
            group = Group.objects.filter(room_id=room_id).first()
            if group:
                assigned_doc_ids = set(group.documents.values_list('id', flat=True))
                if assigned_doc_ids:
                    before_filter = len(results)
                    results = [r for r in results if r.get('document_id') in assigned_doc_ids]
                    if before_filter > len(results):
                        self.log_and_emit('info', f'知识库过滤: {before_filter}条 → {len(results)}条 (群关联{len(assigned_doc_ids)}篇文档)')
        except Exception:
            pass

        if results:
            ctx_titles = [r.get('document_title', '') for r in results]
            self.log_and_emit('info', f'BM25检索到 {len(results)} 条相关文本: {", ".join(set(ctx_titles))}')
        else:
            self.log_and_emit('info', 'BM25未检索到相关内容，将直接使用大模型回答')

        # Call DeepSeek API
        api_key = Setting.get('deepseek_api_key', '')
        if not api_key:
            reply = '抱歉，DeepSeek API Key未配置，请在设置中填写。'
            self.send_text(room_id, reply)
            self.replySent.emit(f'📤 回复 [{sender_nick}]: {reply}')
            return

        client = DeepSeekClient(
            api_key=api_key,
            base_url=Setting.get('deepseek_base_url', 'https://api.deepseek.com/chat/completions'),
            model=Setting.get('deepseek_model', 'deepseek-chat'),
            max_tokens=int(Setting.get('max_tokens', '1024')),
            temperature=float(Setting.get('temperature', '0.3')),
        )

        self.log_and_emit('info', '正在调用DeepSeek API生成回答...')
        reply = client.chat(question, results)

        # Send reply
        success = self.send_text(room_id, reply)
        if success:
            self.replySent.emit(f'📤 回复 [{sender_nick}]: {reply[:100]}...')
            self.log_and_emit('success', '回复发送成功')
        else:
            self.log_and_emit('error', '回复发送失败')

    def _handle_webhook_message(self, msg, selected_room_ids):
        """
        处理webhook推送的消息: 过滤群消息、过滤自己、过滤未选中群 → process_message

        webhook消息格式 (pywxrobot实际格式):
        {
            "content": "消息文本",             # 非 message_content
            "msg_type": 1,                     # 整数: 1=文本
            "sender": "room_id@chatroom",      # 群消息时为群ID
            "room_sender": "sender_wxid",      # 群内实际发送者wxid
            "room_sender_nickname": "nick",    # 发送者群昵称
            "msgid": "消息ID",
            "timestamp": 时间戳,
        }
        """
        content = msg.get('content', '')
        msg_type = msg.get('msg_type', 0)
        sender = msg.get('sender', '')
        room_sender = msg.get('room_sender', '')

        # 只处理文本消息 (msg_type=1)
        if msg_type != 1:
            self.log_and_emit('info', f'[过滤] 非文本消息 type={msg_type}, sender={sender}')
            return
        if not content:
            return

        # 群消息: sender是群ID(含@chatroom)，room_sender是实际发送者
        # 只处理群消息
        if '@chatroom' not in sender:
            self.log_and_emit('info', f'[过滤] 非群消息(无@chatroom) sender={sender}, content={content[:60]}')
            return

        room_id = sender

        # 检查群是否在监听列表中
        if room_id not in selected_room_ids:
            self.log_and_emit('info', f'[过滤] 群未选中 room_id={room_id}, selected={list(selected_room_ids)[:3]}')
            return

        # 过滤掉机器人自己发的消息
        if self._login_wxid and room_sender == self._login_wxid:
            return

        sender_nick = msg.get('room_sender_nickname', '') or msg.get('sender_nickname', '')

        # pywxrobot 群消息 content 格式: "sender_wxid:\n实际消息内容"
        # 例如: "wxid_pul281qjo6fn22:\n@nfzwy 今天天气怎么样"
        # 需要剥离此前缀，否则 process_message 的 startswith(@昵称) 匹配会失败
        clean_content = content
        prefix_marker = ':\n'
        if prefix_marker in content:
            # 分割出 "wxid:\n" 前缀后的实际消息
            _, clean_content = content.split(prefix_marker, 1)
            self.log_and_emit('info', f'[前缀剥离] 原content前50: "{content[:50]}", 清理后: "{clean_content[:50]}"')

        # 适配process_message的消息格式
        adapted_msg = {
            'room_id': room_id,
            'content': clean_content,
            'sender': room_sender,
            'sender_nick': sender_nick,
        }

        self.log_and_emit('info', f'收到群消息 [{sender_nick}]: {clean_content[:80]}')
        self.process_message(adapted_msg)

    def log_and_emit(self, level, message):
        """写入数据库日志并发送信号"""
        try:
            BotLog.objects.create(level=level, message=message)
        except Exception:
            pass
        self.logMessage.emit(level, message)

    def run(self):
        """主循环 - 通过webhook消息队列接收推送消息"""
        self._running = True
        self.statusChanged.emit('running')
        self.log_and_emit('info', f'机器人启动中... 微信API地址: {self.api_base}')

        # Check login
        if not self.check_login():
            self.log_and_emit('error', '微信未登录，请先登录微信')
            self.statusChanged.emit('stopped')
            self._running = False
            return

        self.log_and_emit('success', f'微信已登录，昵称: {self._login_nickname}')

        # 自动获取群列表
        self.log_and_emit('info', '正在获取群列表...')
        count = self.fetch_groups()
        if count:
            self.log_and_emit('success', f'已获取 {count} 个群')

        # 注入Hook
        self._api_get('/hook')
        self.log_and_emit('info', '已注入Hook')

        if not self.message_queue:
            self.log_and_emit('error', '消息队列未初始化，无法接收webhook消息')
            self.statusChanged.emit('stopped')
            self._running = False
            return

        # 排空停机期间积压的消息，只处理启动后收到的新消息
        if self.message_queue:
            drained = 0
            while True:
                try:
                    self.message_queue.get_nowait()
                    drained += 1
                except queue.Empty:
                    break
            if drained > 0:
                self.log_and_emit('info', f'启动时丢弃了 {drained} 条停机期间积压的消息')

        self.log_and_emit('info', '开始监听消息（webhook推送模式）...')

        while self._running:
            try:
                close_old_connections()

                # 获取选中的群ID列表
                selected_room_ids = set(
                    Group.objects.filter(selected=True).values_list('room_id', flat=True)
                )
                if not selected_room_ids:
                    if not getattr(self, '_no_groups_warned', False):
                        self.log_and_emit('warning', '未选择监听群，请在群管理中选择')
                        self._no_groups_warned = True
                    time.sleep(1)
                    continue
                self._no_groups_warned = False

                # 从消息队列消费消息（webhook推送的）
                try:
                    msg = self.message_queue.get(timeout=1)
                except queue.Empty:
                    continue

                # 处理消息
                try:
                    self._handle_webhook_message(msg, selected_room_ids)
                except Exception as e:
                    self.log_and_emit('error', f'消息处理异常: {e}')

            except Exception as e:
                self.log_and_emit('error', f'监听异常: {e}')

            time.sleep(0.1)

        self.statusChanged.emit('stopped')
        self.log_and_emit('info', '机器人已停止')

    def stop(self):
        """停止机器人"""
        self._running = False
        # 排空消息队列，丢弃停止期间积压的消息
        if self.message_queue:
            drained = 0
            while True:
                try:
                    self.message_queue.get_nowait()
                    drained += 1
                except queue.Empty:
                    break
            if drained > 0:
                self.log_and_emit('info', f'停止时丢弃了 {drained} 条积压消息')
