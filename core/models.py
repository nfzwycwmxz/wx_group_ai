"""
Database models for WeChat Group AI Knowledge Base Assistant.

Tables: documents, chunks, groups, settings, bot_logs
"""
from django.db import models


class Document(models.Model):
    """上传的文档记录"""
    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('processing', '处理中'),
        ('ready', '就绪'),
        ('error', '错误'),
    ]

    title = models.CharField(max_length=255, verbose_name='文档标题')
    file_path = models.CharField(max_length=500, verbose_name='文件路径')
    file_type = models.CharField(max_length=10, verbose_name='文件类型')  # pdf, docx, txt
    file_size = models.BigIntegerField(default=0, verbose_name='文件大小(字节)')
    chunk_count = models.IntegerField(default=0, verbose_name='文本块数')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    error_message = models.TextField(blank=True, default='', verbose_name='错误信息')
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name='上传时间')
    processed_at = models.DateTimeField(null=True, blank=True, verbose_name='处理完成时间')

    class Meta:
        db_table = 'documents'
        ordering = ['-uploaded_at']
        verbose_name = '文档'
        verbose_name_plural = '文档'

    def __str__(self):
        return self.title


class Chunk(models.Model):
    """文档切分后的文本块"""
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chunks', verbose_name='所属文档')
    content = models.TextField(verbose_name='文本内容')
    chunk_index = models.IntegerField(verbose_name='块序号')
    token_count = models.IntegerField(default=0, verbose_name='Token数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'chunks'
        ordering = ['document', 'chunk_index']
        verbose_name = '文本块'
        verbose_name_plural = '文本块'

    def __str__(self):
        return f'{self.document.title} - 块{self.chunk_index}'


class Group(models.Model):
    """微信群组"""
    room_id = models.CharField(max_length=50, unique=True, verbose_name='群ID')  # e.g. 12345678@chatroom
    nickname = models.CharField(max_length=255, blank=True, default='', verbose_name='群名称')
    remarks = models.CharField(max_length=255, blank=True, default='', verbose_name='群备注')
    selected = models.BooleanField(default=False, verbose_name='是否选中监听')
    avatar_url = models.URLField(blank=True, default='', verbose_name='群头像')
    member_count = models.IntegerField(default=0, verbose_name='成员数')
    documents = models.ManyToManyField('Document', blank=True, related_name='groups', verbose_name='关联知识库')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'groups'
        ordering = ['nickname']
        verbose_name = '群组'
        verbose_name_plural = '群组'

    def __str__(self):
        return self.nickname or self.remarks or self.room_id

    @property
    def doc_count(self):
        """返回关联文档数量"""
        return self.documents.count()


class Setting(models.Model):
    """系统设置键值对"""
    key = models.CharField(max_length=100, primary_key=True, verbose_name='设置键')
    value = models.TextField(blank=True, default='', verbose_name='设置值')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'settings'
        verbose_name = '设置'
        verbose_name_plural = '设置'

    def __str__(self):
        return f'{self.key}={self.value[:50]}'

    @classmethod
    def get(cls, key, default=''):
        """获取设置值，不存在则返回默认值"""
        obj = cls.objects.filter(key=key).first()
        return obj.value if obj else default

    @classmethod
    def set(cls, key, value):
        """设置值，不存在则创建"""
        obj, created = cls.objects.update_or_create(
            key=key,
            defaults={'value': str(value)}
        )
        return obj

    @classmethod
    def get_defaults(cls):
        """获取所有默认设置"""
        return {
            'deepseek_api_key': '',
            'deepseek_model': 'deepseek-chat',
            'deepseek_base_url': 'https://api.deepseek.com/chat/completions',
            'wx_api_url': 'http://127.0.0.1:23235',
            'bot_trigger_keyword': '@AI',
            'top_k': '3',
            'max_tokens': '1024',
            'temperature': '0.3',
            'poll_interval': '3',
            'webhook_port': '9090',
        }


class BotLog(models.Model):
    """机器人运行日志"""
    LEVEL_CHOICES = [
        ('info', '信息'),
        ('warning', '警告'),
        ('error', '错误'),
        ('success', '成功'),
    ]

    level = models.CharField(max_length=10, choices=LEVEL_CHOICES, default='info', verbose_name='级别')
    message = models.TextField(verbose_name='日志内容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'bot_logs'
        ordering = ['-created_at']
        verbose_name = '日志'
        verbose_name_plural = '日志'

    def __str__(self):
        return f'[{self.level}] {self.message[:50]}'
