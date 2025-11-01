"""
channel factory
"""
from config import config


def create_bot():
    """
    创建一个bot实例
    :return: bot实例
    """
    bot_type = (config.get("bot_type") or "ollama").lower()
    if bot_type == "ollama":
        from Agent.OllamaAgent.bot import OllamaBot
        return OllamaBot()
    else:
        raise RuntimeError(f"Invalid bot type: {bot_type}")
