"""
DeepSeek API client (OpenAI-compatible format).
"""
import requests
import json
import logging

logger = logging.getLogger(__name__)


class DeepSeekClient:
    """DeepSeek API 客户端"""

    def __init__(self, api_key, base_url='https://api.deepseek.com/chat/completions',
                 model='deepseek-chat', max_tokens=1024, temperature=0.3):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature

    def chat(self, question, contexts, **kwargs):
        """
        构造Prompt并调用DeepSeek API

        Args:
            question: 用户问题
            contexts: BM25检索到的上下文文本块列表

        Returns:
            str: AI回答文本
        """
        # Build context text
        context_text = ''
        for i, ctx in enumerate(contexts, 1):
            content = ctx.get('content', ctx) if isinstance(ctx, dict) else str(ctx)
            context_text += f'【参考资料{i}】\n{content}\n\n'

        system_prompt = (
            '你是一个智能助手，可以根据参考资料或自身知识回答用户的问题。\n'
            '如果有参考资料：请根据参考资料总结回答，引用资料中的关键信息。\n'
            '如果没有参考资料或参考资料与问题无关：请使用你自己的知识直接回答，给出准确有用的答案。\n'
            '回答要简洁、自然、有帮助。不要说"知识库中没有"、"未找到"之类的话。'
        )

        if context_text.strip():
            user_prompt = f'{context_text}\n用户问题：{question}'
        else:
            user_prompt = f'用户问题：{question}'

        messages = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt},
        ]

        return self._call_api(messages, **kwargs)

    def _call_api(self, messages, **kwargs):
        """调用DeepSeek API"""
        url = self.base_url
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}',
        }
        payload = {
            'model': kwargs.get('model', self.model),
            'messages': messages,
            'max_tokens': kwargs.get('max_tokens', self.max_tokens),
            'temperature': kwargs.get('temperature', self.temperature),
            'stream': False,
        }

        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            return data['choices'][0]['message']['content']
        except requests.exceptions.Timeout:
            logger.error('DeepSeek API timeout')
            return '抱歉，AI回复超时，请稍后再试。'
        except requests.exceptions.ConnectionError:
            logger.error('DeepSeek API connection error')
            return '抱歉，无法连接AI服务，请检查网络和API配置。'
        except requests.exceptions.HTTPError as e:
            logger.error(f'DeepSeek API HTTP error: {e}')
            if resp.status_code == 401:
                return '抱歉，API Key无效，请在设置中检查配置。'
            elif resp.status_code == 429:
                return '抱歉，API调用频率超限，请稍后再试。'
            return f'抱歉，AI服务返回错误: {resp.status_code}'
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            logger.error(f'DeepSeek API response parse error: {e}')
            return '抱歉，AI回复格式异常。'
