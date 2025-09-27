from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple, Optional
import logging
import os
from app.core.config import get_settings

from app.core.database import AsyncSessionLocal
from .memory import ConversationMemory
from .rag import RAGRetriever
from app.core.config import get_settings


@dataclass
class AIResponse:
    text: str
    metadata: Dict[str, Any]


class AIAgent:
    """Minimal AI agent placeholder.

    In production, replace with LangChain/LangGraph pipeline with memory & RAG.
    """

    def __init__(self) -> None:
        self.memory = ConversationMemory()
        self.retriever = RAGRetriever()

    async def generate_reply(self, tenant_id: int, session_id: str, message: str) -> AIResponse:
        """Generate an AI reply using RAG context + optional OpenAI LLM.

        - Always records memory.
        - If OpenAI is configured and langchain-openai is installed, uses ChatOpenAI with
          retrieved context and recent conversation turns. Falls back to a templated reply otherwise.
        """
        # Store user message in memory first
        await self.memory.append(session_id, "user", message)

        # Retrieve context from knowledge docs
        snippets: List[str] = []
        async with AsyncSessionLocal() as session:
            try:
                snippets = await self.retriever.retrieve(session, tenant_id, message, top_k=3)
            except Exception:
                snippets = []

        # Attempt LLM generation if configured
        llm_reply: Optional[str] = None
        cfg = get_settings()
        api_key = cfg.openai_api_key or os.environ.get("OPENAI_API_KEY")
        model = cfg.openai_model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        base_url = cfg.openai_base_url or os.environ.get("OPENAI_BASE_URL")
        if api_key:
            try:
                from langchain_openai import ChatOpenAI
                from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

                sys_prompt = (
                    "你是一个专业的中文客服助理（AI Agent）。结合提供的知识库上下文，"
                    "用简洁、友好的语气回答用户问题；若知识不足以确定答案，明确说明，并给出下一步建议。"
                )
                context_text = "\n".join(snippets) if snippets else "(无上下文命中)"
                # last 6 turns memory
                history: List[Tuple[str, str]] = await self.memory.last(session_id, 6)
                messages = [SystemMessage(content=sys_prompt)]
                messages.append(SystemMessage(content=f"知识库上下文：\n{context_text}"))
                for role, content in history:
                    if role == "user":
                        messages.append(HumanMessage(content=content))
                    else:
                        messages.append(AIMessage(content=content))
                # current user message (ensure it's the last human turn)
                messages.append(HumanMessage(content=message))

                llm = ChatOpenAI(model=model, api_key=api_key, base_url=base_url, temperature=0.2)
                result = await llm.ainvoke(messages)
                llm_reply = result.content if hasattr(result, "content") else str(result)
                logging.getLogger(__name__).debug("LLM reply generated via LangChain-OpenAI")
            except Exception as e:
                logging.getLogger(__name__).warning("LangChain-OpenAI failed: %s", e)
                llm_reply = None

            # Fallback to OpenAI SDK if LangChain pathway isn't available
            if llm_reply is None:
                try:
                    # openai>=1.x API
                    from openai import AsyncOpenAI

                    client = AsyncOpenAI(api_key=api_key, base_url=base_url) if base_url else AsyncOpenAI(api_key=api_key)
                    sys_prompt = (
                        "你是一个专业的中文客服助理（AI Agent）。结合提供的知识库上下文，"
                        "用简洁、友好的语气回答用户问题；若知识不足以确定答案，明确说明，并给出下一步建议。"
                    )
                    context_text = "\n".join(snippets) if snippets else "(无上下文命中)"
                    history: List[Tuple[str, str]] = await self.memory.last(session_id, 6)
                    msgs: List[dict] = [
                        {"role": "system", "content": sys_prompt},
                        {"role": "system", "content": f"知识库上下文：\n{context_text}"},
                    ]
                    for role, content in history:
                        msgs.append({"role": "user" if role == "user" else "assistant", "content": content})
                    msgs.append({"role": "user", "content": message})

                    resp = await client.chat.completions.create(model=model, messages=msgs, temperature=0.2)
                    llm_reply = resp.choices[0].message.content if resp and resp.choices else None
                    logging.getLogger(__name__).debug("LLM reply generated via OpenAI SDK")
                except Exception as e2:
                    logging.getLogger(__name__).warning("OpenAI SDK failed: %s", e2)
        
        # Fallback or compose reply
        if llm_reply:
            logging.getLogger(__name__).info("AI reply generated via LLM (model=%s, ctx=%d)", model, len(snippets))
            reply = llm_reply
            if not snippets:
                reply += "\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）"
        else:
            if not api_key:
                logging.getLogger(__name__).info("OPENAI_API_KEY not set; using fallback template reply")
            if snippets:
                context_block = "\n".join(f"- {s}" for s in snippets)
                reply = (
                    "我找到了与你问题相关的信息：\n"
                    f"{context_block}\n\n"
                    "基于以上信息，我的建议是：请参考上述要点。如需人工，请输入‘人工’。"
                )
            else:
                reply = (
                    f"目前知识库未命中相关信息。你的原话是：{message}。"
                    "如需人工，请输入‘人工’。"
                )

        await self.memory.append(session_id, "ai", reply)
        return AIResponse(text=reply, metadata={"tenant_id": tenant_id, "session_id": session_id})

    async def generate_reply_stream(
        self,
        tenant_id: int,
        session_id: str,
        message: str,
        on_token,
    ) -> AIResponse:
        """Stream AI reply token-by-token via LangChain callbacks.

        - Calls `on_token(delta: str)` for each token piece.
        - Returns the final AIResponse when completed.
        - Falls back to non-streaming generation if streaming not configured.
        """
        # Record user message in memory
        await self.memory.append(session_id, "user", message)

        # Retrieve RAG context
        snippets: List[str] = []
        async with AsyncSessionLocal() as session:
            try:
                snippets = await self.retriever.retrieve(session, tenant_id, message, top_k=3)
            except Exception:
                snippets = []

        cfg = get_settings()
        api_key = cfg.openai_api_key or os.environ.get("OPENAI_API_KEY")
        model = cfg.openai_model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        base_url = cfg.openai_base_url or os.environ.get("OPENAI_BASE_URL")

        reply_full: List[str] = []
        if api_key:
            try:
                # LangChain streaming via AsyncCallbackHandler
                from langchain_openai import ChatOpenAI
                from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
                from langchain_core.callbacks import AsyncCallbackHandler

                class _CB(AsyncCallbackHandler):
                    async def on_llm_new_token(self, token: str, **kwargs) -> None:  # type: ignore[override]
                        try:
                            if token:
                                reply_full.append(token)
                                await on_token(token)
                        except Exception:
                            pass

                sys_prompt = (
                    "你是一个专业的中文客服助理（AI Agent）。结合提供的知识库上下文，"
                    "用简洁、友好的语气回答用户问题；若知识不足以确定答案，明确说明，并给出下一步建议。"
                )
                context_text = "\n".join(snippets) if snippets else "(无上下文命中)"
                history: List[Tuple[str, str]] = await self.memory.last(session_id, 6)
                messages = [SystemMessage(content=sys_prompt)]
                messages.append(SystemMessage(content=f"知识库上下文：\n{context_text}"))
                for role, content in history:
                    if role == "user":
                        messages.append(HumanMessage(content=content))
                    else:
                        messages.append(AIMessage(content=content))
                messages.append(HumanMessage(content=message))

                llm = ChatOpenAI(
                    model=model,
                    api_key=api_key,
                    base_url=base_url,
                    temperature=0.2,
                    streaming=True,
                    callbacks=[_CB()],
                )
                # Invoke and stream via callbacks; await completion
                _ = await llm.ainvoke(messages)
                final_text = "".join(reply_full)
                if not snippets and final_text:
                    final_text += "\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）"
                await self.memory.append(session_id, "ai", final_text)
                return AIResponse(text=final_text, metadata={"tenant_id": tenant_id, "session_id": session_id})
            except Exception:
                pass

        # Fallback to non-streaming
        resp = await self.generate_reply(tenant_id, session_id, message)
        # push once via on_token so前端至少收到一帧
        try:
            await on_token(resp.text)
        except Exception:
            pass
        return resp

    async def generate_title(self, user_text: str) -> str:
        """Generate a short conversation title from user's first message.

        Tries LLM when configured; falls back to heuristic truncation.
        Output is concise (<= 20 Chinese chars or ~6 words).
        """
        text = (user_text or "").strip()
        if not text:
            return "新对话"

        cfg = get_settings()
        api_key = cfg.openai_api_key or os.environ.get("OPENAI_API_KEY")
        model = cfg.openai_model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        base_url = cfg.openai_base_url or os.environ.get("OPENAI_BASE_URL")

        prompt = (
            "请为以下用户问题生成一个中文会话标题，简洁、明确，避免标点，最多20个汉字：\n" + text
        )

        if api_key:
            # Best-effort via OpenAI SDK first to avoid LangChain dependency here
            try:
                from openai import AsyncOpenAI

                client = AsyncOpenAI(api_key=api_key, base_url=base_url) if base_url else AsyncOpenAI(api_key=api_key)
                resp = await client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "你是标题生成器。"},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.2,
                    max_tokens=50,
                )
                title = resp.choices[0].message.content.strip() if resp and resp.choices else None
                if title:
                    return title[:20]
            except Exception:
                pass

            try:
                from langchain_openai import ChatOpenAI

                llm = ChatOpenAI(model=model, api_key=api_key, base_url=base_url, temperature=0.2)
                result = await llm.ainvoke(prompt)
                title = getattr(result, "content", None) or str(result)
                if title:
                    return title.strip()[:20]
            except Exception:
                pass

        # Heuristic fallback: take first sentence or first 20 chars
        for sep in ["。", "！", "!", "？", "?", "\n"]:
            if sep in text:
                text = text.split(sep)[0]
                break
        # remove surrounding punctuation/spaces
        text = text.strip().strip("-—:：,，.。!?？！")
        return (text or "新对话")[:20]
