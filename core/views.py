"""
Views for core app: webhook endpoint for receiving WeChat messages.
"""
import json
import logging
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

logger = logging.getLogger(__name__)

# Global message queue for the bot to consume
# (set by the application entry point)
_message_queue = None


def set_message_queue(queue):
    """Set the message queue for webhook to push messages into."""
    global _message_queue
    _message_queue = queue


@csrf_exempt
@require_http_methods(['POST'])
def webhook_message(request):
    """
    Receive pushed messages from WeChat API service (pywxrobot).

    Actual pywxrobot webhook JSON format:
    {
        "content": "消息文本内容",         # 非 message_content
        "msg_type": 1,                     # 整数: 1=文本, 非字符串 "文本"
        "sender": "wxid或群ID@chatroom",
        "room_sender": "群内发送者wxid",
        "room_sender_nickname": "群昵称",
        "msgid": "消息ID",
        "timestamp": 时间戳,
        "wxpid": 微信进程PID,
        "local_type": 1,
        "voice": "",
        "msgsource": "...",
        "recipient": "接收者"
    }
    """
    try:
        raw_body = request.body
        data = json.loads(raw_body)
        # 记录原始payload，用于调试
        logger.info(f'Webhook received: {data}')

        # If it's a list, process each message
        messages = data if isinstance(data, list) else [data]

        from core.models import BotLog

        BotLog.objects.create(level='info', message=f'[Webhook-Raw] keys: {list(data.keys()) if isinstance(data, dict) else "list"} | body前200: {raw_body[:200]}')

        for msg in messages:
            msg_keys = list(msg.keys())
            # pywxrobot字段名: content(文本), msg_type(整数, 1=文本)
            msg_type = msg.get('msg_type', 0)
            content = msg.get('content', '')
            sender = msg.get('sender', '')
            BotLog.objects.create(level='info', message=f'[Webhook-Debug] keys={msg_keys} | msg_type={msg_type} | content={content[:80] if content else "EMPTY"} | sender={sender}')

            # Only process text messages (msg_type=1)
            if msg_type != 1:
                BotLog.objects.create(level='info', message=f'[Webhook] 非文本消息 msg_type={msg_type}, sender={sender}')
                continue
            if not content:
                BotLog.objects.create(level='info', message=f'[Webhook] 空内容消息 sender={sender}')
                continue

            # Push to message queue if available
            if _message_queue is not None:
                _message_queue.put(msg)
                BotLog.objects.create(level='info', message=f'[Webhook] 消息入队: sender={sender}, content={content[:60]}')
                logger.info(f'Message queued: {content[:50]}')

        return JsonResponse({'code': 0, 'msg': 'ok'})

    except json.JSONDecodeError:
        logger.error('Webhook: invalid JSON')
        return JsonResponse({'code': 1, 'msg': 'invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f'Webhook error: {e}')
        return JsonResponse({'code': 1, 'msg': str(e)}, status=500)


@require_http_methods(['GET'])
def health_check(request):
    """Health check endpoint."""
    return JsonResponse({'status': 'ok', 'service': 'wx-group-ai'})
