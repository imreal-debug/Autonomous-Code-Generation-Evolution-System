import os
from dataclasses import dataclass


@dataclass
class LLMConfig:
    provider: str = "openai"
    model: str = "gpt-4o"
    api_key: str = ""
    temperature: float = 0.1
    max_tokens: int = 4096


@dataclass
class Config:
    llm: LLMConfig
    workspace_root: str = "workspace"
    max_retries: int = 3
    test_timeout: int = 120

    @classmethod
    def from_env(cls) -> "Config":
        provider = os.getenv("LLM_PROVIDER", "openai")
        api_key = os.getenv(
            "OPENAI_API_KEY" if provider == "openai" else "ANTHROPIC_API_KEY", ""
        )
        model = os.getenv("LLM_MODEL", "gpt-4o" if provider == "openai" else "claude-sonnet-4-20250514")
        return cls(
            llm=LLMConfig(
                provider=provider,
                model=model,
                api_key=api_key,
                temperature=float(os.getenv("LLM_TEMPERATURE", "0.1")),
                max_tokens=int(os.getenv("LLM_MAX_TOKENS", "4096")),
            ),
            workspace_root=os.getenv("WORKSPACE_ROOT", "workspace"),
            max_retries=int(os.getenv("MAX_RETRIES", "3")),
            test_timeout=int(os.getenv("TEST_TIMEOUT", "120")),
        )
