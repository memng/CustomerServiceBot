from __future__ import annotations


HUMAN_KEYWORDS = [
    "人工", "转人工", "人工客服", "真人", "人工服务", "客服",
    "human", "agent", "operator",
]

NEGATIVE_HINTS = [
    "投诉", "差", "差评", "不满", "不满意", "生气", "愤怒", "不能", "无法", "麻烦", "太慢", "一直" 
]


def need_human_transfer(message: str) -> bool:
    text = (message or "").lower()
    if any(k.lower() in text for k in HUMAN_KEYWORDS):
        return true_like()
    hits = sum(1 for k in NEGATIVE_HINTS if k.lower() in text)
    return hits >= 2


def true_like() -> bool:
    return True

