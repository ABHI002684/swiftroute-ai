import asyncio
import re
import json
import time

import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.ai_assistant.tool_registry import (
    tool_registry,
)


class LLMServiceError(Exception):
    """Raised when the configured LLM cannot complete a request."""


class LLMService:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.timeout = settings.LLM_TIMEOUT

        if self.provider == "cloud":
            self.base_url = settings.LLM_CLOUD_BASE_URL.rstrip("/")
            self.model = settings.LLM_CLOUD_MODEL
            self.api_key = settings.LLM_API_KEY

        elif self.provider == "groq":
            self.base_url = settings.GROQ_BASE_URL.rstrip("/")
            self.model = settings.GROQ_MODEL
            self.api_key = settings.GROQ_API_KEY

        elif self.provider == "openrouter":
            self.base_url = settings.OPENROUTER_BASE_URL.rstrip("/")
            self.model = settings.OPENROUTER_MODEL
            self.api_key = settings.OPENROUTER_API_KEY

        else:
            self.base_url = settings.LLM_LOCAL_BASE_URL.rstrip("/")
            self.model = settings.LLM_LOCAL_MODEL
            self.api_key = None

        if self.provider == "groq":
            configured_keys = settings.GROQ_API_KEYS or settings.GROQ_API_KEY or ""

            self.api_keys = list(dict.fromkeys(
                key.strip()
                for key in configured_keys.split(",")
                if key.strip()
            ))
        else:
            self.api_keys = [self.api_key] if self.api_key else [None]

        self._key_index = 0
        self._key_cooldowns: dict[str, float] = {}
        self._key_lock = asyncio.Lock()

    @staticmethod
    def _extract_response_text(result: dict) -> str:
        parts = []

        for item in result.get("output", []):
            if item.get("type") != "message":
                continue

            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    text = content.get("text", "")
                    if text:
                        parts.append(text)

        return "\n".join(parts).strip()

    async def generate_with_tools(
        self,
        db: Session,
        messages: list[dict],
    ) -> str:
        if self.provider == "cloud":
            return await self._generate_cloud(db, messages)

        return await self._generate_local(db, messages)


    @staticmethod
    def _get_retry_delay(
        response: httpx.Response,
        detail: str,
        attempt: int,
    ) -> float:
        for header in (
            "retry-after",
            "x-ratelimit-reset-tokens",
        ):
            value = response.headers.get(header)

            if value:
                match = re.search(
                    r"(\d+(?:\.\d+)?)\s*(ms|s|m)?",
                    value,
                    re.IGNORECASE,
                )

                if match:
                    delay = float(match.group(1))
                    unit = (match.group(2) or "s").lower()

                    if unit == "ms":
                        return delay / 1000
                    if unit == "m":
                        return delay * 60

                    return delay

        match = re.search(
            r"try again in\s+(\d+(?:\.\d+)?)\s*s",
            detail,
            re.IGNORECASE,
        )

        if match:
            return float(match.group(1))

        return min(2 ** attempt, 8)

    async def _get_api_key(self) -> tuple[str | None, float]:
        async with self._key_lock:
            now = time.monotonic()

            for offset in range(len(self.api_keys)):
                index = (self._key_index + offset) % len(self.api_keys)
                key = self.api_keys[index]

                cooldown_until = (
                    self._key_cooldowns.get(key, 0)
                    if key else 0
                )

                if cooldown_until <= now:
                    self._key_index = (index + 1) % len(self.api_keys)
                    return key, 0

            earliest = min(
                self._key_cooldowns.get(key, 0)
                for key in self.api_keys
                if key
            )

            return None, max(0, earliest - now)

    async def _mark_key_rate_limited(
        self,
        key: str | None,
        delay: float,
    ) -> None:
        if not key:
            return

        async with self._key_lock:
            self._key_cooldowns[key] = (
                time.monotonic() + delay
            )



    async def _post(
        self,
        url: str,
        payload: dict,
    ) -> dict:
        max_attempts = max(3, len(self.api_keys) * 2)

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:

                for attempt in range(max_attempts):
                    api_key, wait_time = await self._get_api_key()

                    while wait_time > 0:
                        await asyncio.sleep(wait_time)
                        api_key, wait_time = await self._get_api_key()

                    headers = {
                        "Content-Type": "application/json",
                        "Accept": "application/json",
                    }

                    if api_key:
                        headers["Authorization"] = f"Bearer {api_key}"

                    response = await client.post(
                        url,
                        headers=headers,
                        json=payload,
                    )

                    if response.status_code == 429:
                        try:
                            error_data = response.json()
                            detail = error_data.get(
                                "error", {}
                            ).get("message", "")
                        except (ValueError, AttributeError):
                            detail = ""

                        delay = self._get_retry_delay(
                            response,
                            detail,
                            attempt,
                        )

                        await self._mark_key_rate_limited(
                            api_key,
                            delay,
                        )

                        if attempt < max_attempts - 1:
                            continue

                    response.raise_for_status()
                    return response.json()

        except httpx.TimeoutException as exc:
            raise LLMServiceError(
                "The LLM request timed out."
            ) from exc

        except httpx.HTTPStatusError as exc:
            detail = "LLM API request failed."

            try:
                error_data = exc.response.json()
                detail = error_data.get("error", {}).get(
                    "message",
                    detail,
                )
            except (ValueError, AttributeError):
                pass

            raise LLMServiceError(
                f"LLM API returned HTTP "
                f"{exc.response.status_code}: {detail}"
            ) from exc

        except httpx.RequestError as exc:
            raise LLMServiceError(
                "Unable to connect to the configured LLM endpoint."
            ) from exc

        except ValueError as exc:
            raise LLMServiceError(
                "The LLM returned invalid JSON."
            ) from exc

        raise LLMServiceError(
            "The LLM request could not be completed."
        )



    @staticmethod
    def _parse_arguments(arguments: str) -> dict:
        try:
            parsed = json.loads(arguments)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "The model returned invalid tool arguments."
            ) from exc

        if not isinstance(parsed, dict):
            raise ValueError("Tool arguments must be a JSON object.")

        return parsed

    @staticmethod
    def _execute_tool(
        db: Session,
        name: str,
        arguments: str,
    ) -> str:
        try:
            parsed_arguments = LLMService._parse_arguments(arguments)

            return tool_registry.execute(
                db,
                name,
                parsed_arguments,
            )

        except Exception as exc:
            return json.dumps({
                "error": str(exc),
                "tool": name,
            })

    async def _generate_cloud(
        self,
        db: Session,
        messages: list[dict],
    ) -> str:
        system_message = next(
            (
                message["content"]
                for message in messages
                if message["role"] == "system"
            ),
            "",
        )

        input_messages = [
            message
            for message in messages
            if message["role"] != "system"
        ]

        response_tools = []

        for item in tool_registry.get_definitions():
            function = item["function"]

            response_tools.append({
                "type": "function",
                "name": function["name"],
                "description": function["description"],
                "parameters": function["parameters"],
            })

        url = f"{self.base_url}/responses"

        for iteration in range(settings.LLM_MAX_TOOL_ITERATIONS + 1):
            payload = {
                "model": self.model,
                "instructions": system_message,
                "input": input_messages,
                "tools": response_tools,
                "tool_choice": "auto",
                "max_output_tokens": settings.LLM_MAX_OUTPUT_TOKENS,
            }

            result = await self._post(url, payload)

            output_items = result.get("output", [])

            if not isinstance(output_items, list):
                raise LLMServiceError(
                    "The cloud model returned an invalid output."
                )

            function_calls = [
                item
                for item in output_items
                if item.get("type") == "function_call"
            ]

            if not function_calls:
                answer = self._extract_response_text(result)

                if not answer:
                    raise LLMServiceError(
                        "The cloud model returned an empty response."
                    )

                return answer.strip()

            if iteration >= settings.LLM_MAX_TOOL_ITERATIONS:
                raise LLMServiceError(
                    "The maximum number of tool iterations was reached."
                )

            input_messages.extend(output_items)

            for call in function_calls:
                call_id = call.get("call_id")
                name = call.get("name")
                arguments = call.get("arguments", "{}")

                if not call_id or not name:
                    raise LLMServiceError(
                        "The cloud model returned an invalid function call."
                    )

                tool_result = self._execute_tool(
                    db,
                    name,
                    arguments,
                )

                input_messages.append({
                    "type": "function_call_output",
                    "call_id": call_id,
                    "output": tool_result,
                })

        raise LLMServiceError("Unable to complete the cloud request.")

    async def _generate_local(
        self,
        db: Session,
        messages: list[dict],
    ) -> str:
        url = f"{self.base_url}/chat/completions"

        conversation = list(messages)

        for iteration in range(settings.LLM_MAX_TOOL_ITERATIONS + 1):
            payload = {
                "model": self.model,
                "messages": conversation,
                "tools": tool_registry.get_definitions(),
                "tool_choice": "auto",
                "max_tokens": settings.LLM_MAX_OUTPUT_TOKENS,
                "temperature": 0.2,
            }

            result = await self._post(url, payload)

            try:
                assistant_message = result["choices"][0]["message"]
            except (KeyError, IndexError, TypeError) as exc:
                raise LLMServiceError(
                    "The local model returned an invalid response."
                ) from exc

            tool_calls = assistant_message.get("tool_calls") or []

            if not tool_calls:
                answer = assistant_message.get("content")

                if not isinstance(answer, str) or not answer.strip():
                    raise LLMServiceError(
                        "The local model returned an empty response."
                    )

                return answer.strip()

            if iteration >= settings.LLM_MAX_TOOL_ITERATIONS:
                raise LLMServiceError(
                    "The maximum number of tool iterations was reached."
                )

            conversation.append(assistant_message)

            for call in tool_calls:
                function = call.get("function", {})
                name = function.get("name")
                arguments = function.get("arguments", "{}")

                if not name:
                    raise LLMServiceError(
                        "The local model returned an invalid tool call."
                    )

                tool_result = self._execute_tool(
                    db,
                    name,
                    arguments,
                )

                conversation.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": tool_result,
                })

        raise LLMServiceError("Unable to complete the local request.")


llm_service = LLMService()
