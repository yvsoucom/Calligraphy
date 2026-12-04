"""Optional OpenAI-compatible chat-completions adapter (standard library only)."""
import json, os, urllib.request, urllib.error

class LLMUnavailable(RuntimeError):
    pass

class OpenAICompatibleLLM:
    def __init__(self, base_url=None, model=None, api_key=None, api_key_env="CWSR_LLM_API_KEY", timeout=90):
        self.base_url = (base_url or os.getenv("CWSR_LLM_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.model = model or os.getenv("CWSR_LLM_MODEL")
        self.api_key = api_key or os.getenv(api_key_env)
        self.timeout = timeout

    def complete_json(self, system_prompt, user_prompt):
        if not self.api_key or not self.model:
            raise LLMUnavailable("Set CWSR_LLM_API_KEY and CWSR_LLM_MODEL to enable the LLM.")
        body = json.dumps({
            "model": self.model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        }).encode("utf-8")
        req = urllib.request.Request(
            self.base_url + "/chat/completions", data=body,
            headers={"Authorization": "Bearer " + self.api_key,
                     "Content-Type": "application/json"},
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
            content = result["choices"][0]["message"]["content"]
            return json.loads(content)
        except (urllib.error.URLError, KeyError, ValueError, IndexError) as exc:
            raise LLMUnavailable(f"LLM request or JSON parsing failed: {exc}") from exc
