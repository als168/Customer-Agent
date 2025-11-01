import json
from typing import Dict, List

import requests

from Agent.bot import Bot
from bridge.context import Context
from bridge.reply import Reply, ReplyType
from config import config
from utils.logger import get_logger


class OllamaBot(Bot):
    """使用本地 Ollama 模型的 AI 客服机器人"""

    def __init__(self):
        super().__init__()
        self.logger = get_logger("OllamaBot")
        self.base_url = (config.get("ollama_base_url") or "http://127.0.0.1:11434").rstrip("/")
        self.model = config.get("ollama_model") or "llama3.1"
        self.system_prompt = (config.get("ollama_system_prompt", "") or "").strip()
        self.timeout = self._safe_int(config.get("ollama_timeout"), 60)
        self.max_history = max(1, self._safe_int(config.get("ollama_max_history"), 6))
        self.sessions: Dict[str, List[Dict[str, str]]] = {}

    def reply(self, context: Context) -> Reply:
        try:
            session_id = self._build_session_id(context)
            message_text = self._extract_plain_text(context.content)

            if not message_text:
                self.logger.warning("收到空白消息，无法生成回复")
                return Reply(ReplyType.TEXT, "抱歉，我暂时无法理解您的问题。请换种方式描述一下。")

            history = self._ensure_session_history(session_id)
            history.append({"role": "user", "content": message_text})
            request_messages = self._build_request_messages(history)

            assistant_reply = self._request_ollama(request_messages)
            if assistant_reply:
                history.append({"role": "assistant", "content": assistant_reply})
                self._trim_session_history(history)
                return Reply(ReplyType.TEXT, assistant_reply.strip())

            self._trim_session_history(history)
            self.logger.error("Ollama 未返回有效回复")
            return Reply(ReplyType.TEXT, "抱歉，本地AI服务暂时不可用，请稍后再试。")

        except Exception as exc:
            self.logger.error(f"处理消息异常: {exc}", exc_info=True)
            return Reply(ReplyType.TEXT, "抱歉，处理消息时发生错误，请稍后再试。")

    def _build_session_id(self, context: Context) -> str:
        shop_id = context.kwargs.get("shop_id")
        from_uid = context.kwargs.get("from_uid")
        user_id = context.kwargs.get("user_id")
        if shop_id and from_uid:
            return f"{shop_id}_{from_uid}"
        if user_id:
            return str(user_id)
        if from_uid:
            return str(from_uid)
        return "default"

    def _ensure_session_history(self, session_id: str) -> List[Dict[str, str]]:
        history = self.sessions.get(session_id)
        if history is None:
            history = []
            if self.system_prompt:
                history.append({"role": "system", "content": self.system_prompt})
            self.sessions[session_id] = history
        return history

    def _build_request_messages(self, history: List[Dict[str, str]]):
        if self.max_history <= 0:
            return list(history)

        system_messages = [msg for msg in history if msg.get("role") == "system"]
        conversation = [msg for msg in history if msg.get("role") != "system"]
        keep = self.max_history * 2
        if keep > 0 and len(conversation) > keep:
            conversation = conversation[-keep:]
        return [*system_messages, *conversation]

    def _trim_session_history(self, history: List[Dict[str, str]]):
        if self.max_history <= 0:
            return
        system_messages = [msg for msg in history if msg.get("role") == "system"]
        conversation = [msg for msg in history if msg.get("role") != "system"]
        keep = self.max_history * 2
        if keep > 0 and len(conversation) > keep:
            conversation = conversation[-keep:]
        history[:] = [*system_messages, *conversation]

    def _extract_plain_text(self, content) -> str:
        if content is None:
            return ""

        if isinstance(content, str):
            stripped = content.strip()
            if not stripped:
                return ""
            try:
                parsed = json.loads(stripped)
            except json.JSONDecodeError:
                return stripped
            return self._flatten_text(parsed)

        if isinstance(content, (list, dict)):
            return self._flatten_text(content)

        return str(content)

    def _flatten_text(self, payload) -> str:
        texts: List[str] = []

        def _collect(data):
            if isinstance(data, str):
                if data.strip():
                    texts.append(data.strip())
            elif isinstance(data, dict):
                if "text" in data and isinstance(data["text"], str):
                    _collect(data["text"])
                elif "content" in data and isinstance(data["content"], str):
                    _collect(data["content"])
                else:
                    for value in data.values():
                        _collect(value)
            elif isinstance(data, list):
                for item in data:
                    _collect(item)

        _collect(payload)
        return "\n".join(texts).strip()

    def _request_ollama(self, messages: List[Dict[str, str]]):
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }
        try:
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
        except requests.exceptions.RequestException as exc:
            self.logger.error(f"请求 Ollama 失败: {exc}")
            return None

        try:
            data = response.json()
        except ValueError:
            self.logger.error("Ollama 返回了无效的 JSON 响应")
            return None

        message = data.get("message")
        if isinstance(message, dict):
            content = message.get("content", "").strip()
            if content:
                return content

        messages_list = data.get("messages")
        if isinstance(messages_list, list):
            parts = [item.get("content") for item in messages_list if isinstance(item, dict) and item.get("role") == "assistant"]
            combined = "\n".join(part for part in parts if part)
            if combined.strip():
                return combined.strip()

        return None

    @staticmethod
    def _safe_int(value, default: int) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return default
