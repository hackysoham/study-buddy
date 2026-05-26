"""
LLM Service — Groq API wrapper for all AI interactions.

Uses Groq's ultra-fast inference with Llama models.
- llama-3.3-70b-versatile: Complex reasoning, planning, explanations
- llama-3.1-8b-instant: Lightweight routing, classification
"""

import logging
from groq import AsyncGroq
from api.core.config import GROQ_API_KEY, GROQ_MODEL, GROQ_FAST_MODEL

logger = logging.getLogger(__name__)


class LLMService:
    """Async Groq API client for LLM interactions."""

    def __init__(self):
        self.client = AsyncGroq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL
        self.fast_model = GROQ_FAST_MODEL

    async def call(
        self,
        system_prompt: str,
        user_message: str,
        max_tokens: int = 1024,
        temperature: float = 0.7,
        use_fast_model: bool = False,
    ) -> str:
        """
        Basic LLM call — send a system prompt + user message, get text back.

        Args:
            system_prompt: Instructions for the model's behavior.
            user_message: The user's input/question.
            max_tokens: Maximum tokens in the response.
            temperature: Creativity (0.0 = deterministic, 1.0 = creative).
            use_fast_model: If True, uses the smaller/faster model.

        Returns:
            The model's text response.
        """
        model = self.fast_model if use_fast_model else self.model

        try:
            response = await self.client.chat.completions.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
            )
            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Groq API call failed: {e}")
            raise

    async def call_with_history(
        self,
        system_prompt: str,
        messages: list[dict],
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> str:
        """
        LLM call with full conversation history.

        Args:
            system_prompt: Instructions for the model's behavior.
            messages: List of {"role": "user"|"assistant", "content": "..."} dicts.
            max_tokens: Maximum tokens in the response.
            temperature: Creativity control.

        Returns:
            The model's text response.
        """
        full_messages = [{"role": "system", "content": system_prompt}] + messages

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=full_messages,
            )
            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Groq API call with history failed: {e}")
            raise

    async def call_with_tools(
        self,
        system_prompt: str,
        user_message: str,
        tools: list[dict],
        max_tokens: int = 2048,
        temperature: float = 0.3,
    ) -> dict:
        """
        LLM call with function/tool calling support.

        Args:
            system_prompt: Instructions for the model.
            user_message: The user's input.
            tools: List of tool definitions in OpenAI format.
            max_tokens: Maximum tokens in the response.
            temperature: Lower is better for tool calling accuracy.

        Returns:
            Full response object with potential tool_calls.
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                tools=tools,
                tool_choice="auto",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
            )

            message = response.choices[0].message

            return {
                "content": message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "function_name": tc.function.name,
                        "arguments": tc.function.arguments,
                    }
                    for tc in (message.tool_calls or [])
                ],
            }

        except Exception as e:
            logger.error(f"Groq API tool call failed: {e}")
            raise

    async def classify(self, text: str, categories: list[str]) -> str:
        """
        Quick classification using the fast model.
        Returns one of the provided category names.
        """
        categories_str = ", ".join(categories)
        prompt = (
            f"Classify the following text into exactly ONE of these categories: "
            f"{categories_str}\n\n"
            f"Text: \"{text}\"\n\n"
            f"Respond with ONLY the category name, nothing else."
        )

        response = await self.call(
            system_prompt="You are a precise text classifier. Respond with only the category name.",
            user_message=prompt,
            max_tokens=50,
            temperature=0.0,
            use_fast_model=True,
        )

        return response.strip()
