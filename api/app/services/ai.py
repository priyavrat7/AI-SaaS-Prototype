"""AI service layer: mock by default, LangChain + OpenAI / HuggingFace when enabled."""

from dataclasses import dataclass
from typing import Any, Dict, Optional, TYPE_CHECKING
import os

if TYPE_CHECKING:
    # Only imported for type checking; real imports are lazy to keep dependencies optional.
    from langchain_openai import ChatOpenAI  # pyright: ignore[reportMissingImports]
    from langchain_groq import ChatGroq  # pyright: ignore[reportMissingImports]
    from langchain_core.prompts import ChatPromptTemplate  # pyright: ignore[reportMissingImports]


@dataclass
class AIResponse:
    recommendation: str
    confidence: float
    model: str
    latency_ms: int


class AIClient:
    def __init__(
        self,
        provider: str = "mock",
        model: str = "gpt-4o-mini",
        api_key: Optional[str] = None,
        hf_api_key: Optional[str] = None,
    ):
        # Raw config
        self.provider = provider
        self.model = model
        self.api_key = api_key or os.getenv("AI_API_KEY")  # OpenAI key
        self.hf_api_key = hf_api_key or os.getenv("HUGGINGFACE_API_KEY")  # HuggingFace token
        self.groq_api_key = os.getenv("GROQ_API_KEY")  # Groq key

        # Effective provider selection:
        # 1) If AI_MOCK_ENABLED is true -> mock.
        # 2) If provider is explicitly set (not empty/auto) -> honor it.
        # 3) If provider is empty/auto -> choose based on available keys: OpenAI > HuggingFace > Groq > mock.
        mock_flag = os.getenv("AI_MOCK_ENABLED", "false").lower() == "true"
        if mock_flag:
            self.provider = "mock"
        elif not provider or provider == "auto":
            has_openai = bool(self.api_key and str(self.api_key).strip())
            has_hf = bool(self.hf_api_key and str(self.hf_api_key).strip())
            has_groq = bool(self.groq_api_key and str(self.groq_api_key).strip())

            if has_openai:
                self.provider = "openai"
            elif has_hf:
                self.provider = "huggingface"
            elif has_groq:
                self.provider = "groq"
            else:
                self.provider = "mock"

        self._llm = None
        self._langchain_available = None  # Lazy-check if LangChain can be imported

    def _ensure_langchain(self) -> bool:
        """Lazy import LangChain. Returns True if available, False otherwise."""
        if self._langchain_available is not None:
            return self._langchain_available

        try:
            # Common prompt class (used in multiple providers)
            from langchain_core.prompts import ChatPromptTemplate  # pyright: ignore[reportMissingImports]

            # OpenAI chat model
            if self.provider == "openai":
                from langchain_openai import ChatOpenAI  # pyright: ignore[reportMissingImports]

                api_key_valid = self.api_key and isinstance(self.api_key, str) and self.api_key.strip()
                if api_key_valid and not self._llm:
                    self._llm = ChatOpenAI(
                        model=self.model,
                        api_key=self.api_key,
                        temperature=0.2,
                    )

            # Groq chat model
            elif self.provider == "groq":
                # ChatGroq reads GROQ_API_KEY from the environment by default.
                from langchain_groq import ChatGroq  # pyright: ignore[reportMissingImports]

                if not self._llm:
                    self._llm = ChatGroq(
                        model=self.model,
                        temperature=0.2,
                    )

            # HuggingFace: Mark as available, we'll use LangChain prompts with HTTP calls
            elif self.provider == "huggingface":
                # We use LangChain's ChatPromptTemplate for prompt formatting
                # but make direct HTTP calls due to HF API compatibility issues
                self._langchain_available = True
                return True

            self._langchain_available = self._llm is not None
            return self._langchain_available
        except (ImportError, Exception) as e:
            # LangChain / provider backend not available or incompatible.
            import warnings

            warnings.warn(
                f"LangChain provider '{self.provider}' not available ({e}), falling back to mock mode.",
                RuntimeWarning,
            )
            self._langchain_available = False
            return False

    async def suggest(self, payload: Dict[str, Any]) -> AIResponse:
        # Deterministic mock (current vertical slice default or if LangChain unavailable)
        # Check: provider must be a real provider AND corresponding key must be non-empty.
        api_key_valid = self.api_key and isinstance(self.api_key, str) and self.api_key.strip()
        hf_key_valid = self.hf_api_key and isinstance(self.hf_api_key, str) and self.hf_api_key.strip()
        using_openai = self.provider == "openai" and api_key_valid
        using_groq = self.provider == "groq"  # Groq reads key from env
        using_hf = self.provider == "huggingface" and hf_key_valid

        if self.provider == "mock" or not (using_openai or using_groq or using_hf):
            prompt_hash = hash(tuple(sorted(payload.items())))
            return AIResponse(
                recommendation=f"Mix at {payload.get('temperature_c', 20)}°C; prompt={prompt_hash}",
                confidence=0.42,
                model="mock-deterministic",
                latency_ms=120,
            )

        # Try to use LangChain + selected provider
        if not self._ensure_langchain():
            # Fallback to mock if LangChain unavailable
            prompt_hash = hash(tuple(sorted(payload.items())))
            return AIResponse(
                recommendation=f"Mix at {payload.get('temperature_c', 20)}°C; prompt={prompt_hash} (LangChain unavailable, using mock)",
                confidence=0.42,
                model="mock-deterministic",
                latency_ms=120,
            )

        # Provider-specific API calls
        import time
        latency_ms = 180  # Default latency
        
        try:
            if self.provider == "openai":
                # OpenAI via LangChain
                from langchain_core.prompts import ChatPromptTemplate  # pyright: ignore[reportMissingImports]

                start_time = time.time()
                prompt = ChatPromptTemplate.from_messages(
                    [
                        (
                            "system",
                            "You are an assistant helping a materials scientist tune component mixing ratios and temperature.",
                        ),
                        (
                            "human",
                            (
                                "Given this experiment:\n"
                                "- operator: {operator}\n"
                                "- component_a_ratio: {component_a_ratio}\n"
                                "- component_b_ratio: {component_b_ratio}\n"
                                "- temperature_c: {temperature_c}\n"
                                "- notes: {notes}\n\n"
                                "Return one short recommendation sentence."
                            ),
                        ),
                    ]
                )

                chain = prompt | self._llm
                result = await chain.ainvoke(payload)
                text = getattr(result, "content", str(result))
                latency_ms = int((time.time() - start_time) * 1000)

            elif self.provider == "groq":
                # Groq via LangChain (ChatGroq) + same prompt structure
                from langchain_core.prompts import ChatPromptTemplate  # pyright: ignore[reportMissingImports]

                start_time = time.time()
                prompt = ChatPromptTemplate.from_messages(
                    [
                        (
                            "system",
                            "You are an assistant helping a materials scientist tune component mixing ratios and temperature.",
                        ),
                        (
                            "human",
                            (
                                "Given this experiment:\n"
                                "- operator: {operator}\n"
                                "- component_a_ratio: {component_a_ratio}\n"
                                "- component_b_ratio: {component_b_ratio}\n"
                                "- temperature_c: {temperature_c}\n"
                                "- notes: {notes}\n\n"
                                "Return one short recommendation sentence."
                            ),
                        ),
                    ]
                )

                chain = prompt | self._llm
                result = await chain.ainvoke(payload)
                text = getattr(result, "content", str(result))
                latency_ms = int((time.time() - start_time) * 1000)

            elif self.provider == "huggingface":
                # HuggingFace via LangChain prompt templates + direct HTTP (LangChain-compatible approach)
                from langchain_core.prompts import ChatPromptTemplate  # pyright: ignore[reportMissingImports]
                import httpx  # pyright: ignore[reportMissingImports]

                # Use LangChain's ChatPromptTemplate for prompt formatting
                prompt = ChatPromptTemplate.from_messages(
                    [
                        (
                            "system",
                            "You are an assistant helping a materials scientist tune component mixing ratios and temperature.",
                        ),
                        (
                            "human",
                            (
                                "Given this experiment:\n"
                                "- operator: {operator}\n"
                                "- component_a_ratio: {component_a_ratio}\n"
                                "- component_b_ratio: {component_b_ratio}\n"
                                "- temperature_c: {temperature_c}\n"
                                "- notes: {notes}\n\n"
                                "Return one short recommendation sentence."
                            ),
                        ),
                    ]
                )

                # Format the prompt using LangChain
                formatted_messages = await prompt.aformat_messages(**payload)
                # Convert to text prompt for HF API
                prompt_text = "\n\n".join(
                    f"{msg.type.capitalize()}: {msg.content}" 
                    if hasattr(msg, 'type') and hasattr(msg, 'content')
                    else str(msg)
                    for msg in formatted_messages
                )

                # Call HuggingFace Inference API
                api_url = f"https://api-inference.huggingface.co/models/{self.model}"
                headers = {"Authorization": f"Bearer {self.hf_api_key}"}
                
                start_time = time.time()
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(
                        api_url,
                        headers=headers,
                        json={
                            "inputs": prompt_text,
                            "parameters": {
                                "temperature": 0.2,
                                "max_new_tokens": 150,
                                "return_full_text": False
                            }
                        },
                    )
                    latency_ms = int((time.time() - start_time) * 1000)

                if response.status_code == 410:
                    raise Exception("Hugging Face Inference API endpoint is deprecated. Please use a different model or mock mode.")
                elif response.status_code != 200:
                    raise Exception(f"HF API error {response.status_code}: {response.text[:200]}")

                result_data = response.json()
                if isinstance(result_data, list) and len(result_data) > 0:
                    text = result_data[0].get("generated_text", str(result_data[0]))
                else:
                    text = str(result_data).strip()
                
                # Clean up the response
                if prompt_text in text:
                    text = text.replace(prompt_text, "").strip()
                text = text.strip()

            else:
                raise ValueError(f"Unknown provider: {self.provider}")

            # Confidence/latency are illustrative; in a real system we'd derive them from metadata.
            return AIResponse(
                recommendation=text[:500],  # Limit length
                confidence=0.7,
                model=f"{self.provider}:{self.model}",
                latency_ms=latency_ms,
            )
        except Exception as e:
            # Catch invalid API keys, network errors, rate limits, etc.
            import warnings

            error_type = type(e).__name__
            warnings.warn(
                f"AI provider '{self.provider}' call failed ({error_type}): {str(e)[:100]}. Falling back to mock mode.",
                RuntimeWarning,
            )

            # Fallback to mock on any error
            prompt_hash = hash(tuple(sorted(payload.items())))
            return AIResponse(
                recommendation=f"Mix at {payload.get('temperature_c', 20)}°C; prompt={prompt_hash} (AI provider error, using mock)",
                confidence=0.42,
                model="mock-deterministic",
                latency_ms=120,
            )


def get_ai_client() -> AIClient:
    # Provider can be "mock", "openai", "huggingface", or "auto"/empty for auto-detect.
    provider = os.getenv("AI_PROVIDER", "auto").lower()
    model = os.getenv("AI_MODEL", "gpt-4o-mini")
    api_key = os.getenv("AI_API_KEY")
    hf_api_key = os.getenv("HUGGINGFACE_API_KEY")
    return AIClient(provider=provider, model=model, api_key=api_key, hf_api_key=hf_api_key)

