"""
Admin registration for core models.
"""
from django.contrib import admin
from .models import Document, Chunk, Group, Setting, BotLog


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'file_type', 'file_size', 'chunk_count', 'status', 'uploaded_at']
    list_filter = ['status', 'file_type']
    search_fields = ['title']
    readonly_fields = ['uploaded_at', 'processed_at']


@admin.register(Chunk)
class ChunkAdmin(admin.ModelAdmin):
    list_display = ['document', 'chunk_index', 'token_count', 'created_at']
    list_filter = ['document']
    search_fields = ['content']


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ['nickname', 'room_id', 'remarks', 'selected', 'member_count', 'updated_at']
    list_filter = ['selected']
    search_fields = ['nickname', 'room_id', 'remarks']
    list_editable = ['selected']


@admin.register(Setting)
class SettingAdmin(admin.ModelAdmin):
    list_display = ['key', 'value', 'updated_at']
    search_fields = ['key']


@admin.register(BotLog)
class BotLogAdmin(admin.ModelAdmin):
    list_display = ['level', 'message', 'created_at']
    list_filter = ['level']
    search_fields = ['message']
    readonly_fields = ['created_at']
