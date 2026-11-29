
import httpx

from app.core.config import settings


class LLMServiceError(Exception):
    """Raised when the configured LLM cannot complete a request."""


class LLMService:
    def __init__(self):
        self.base_url = settings.LLM_BASE_URL.rstrip("/")
        self.model = settings.LLM_MODEL
        self.timeout = settings.LLM_TIMEOUT
        self.api_key = settings.LLM_API_KEY

    async def generate_response(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 800,
    ) -> str:
        url = f"{self.base_url}/chat/completions"

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:
                response = await client.post(
                    url,
                    headers=headers,
                    json=payload,
                )

                response.raise_for_status()
                result = response.json()

            content = result["choices"][0]["message"]["content"]

            if not isinstance(content, str) or not content.strip():
                raise LLMServiceError(
                    "The LLM returned an empty response."
                )

            return content.strip()

        except httpx.TimeoutException as exc:
            raise LLMServiceError(
                "The LLM request timed out."
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise LLMServiceError(
                f"LLM API returned HTTP {exc.response.status_code}."
            ) from exc

        except httpx.RequestError as exc:
            raise LLMServiceError(
                "Unable to connect to the configured LLM endpoint."
            ) from exc

        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise LLMServiceError(
                "The LLM returned an invalid response."
            ) from exc


llm_service = LLMService()
