
import os
import requests

def get_response(prompt, strategy_context=None):
    '''
    Wrapper to call an LLM. Configure either a local llama.cpp endpoint or remote API via environment variables.
    '''
    # Try remote OpenAI-style first
    api_url = os.environ.get("LLM_API_URL")
    api_key = os.environ.get("LLM_API_KEY")
    if api_url and api_key:
        try:
            r = requests.post(api_url, json={
                "prompt": prompt,
                "context": strategy_context or {}
            }, headers={"Authorization": f"Bearer {api_key}"}, timeout=10)
            if r.ok:
                data = r.json()
                return data.get("response") or data.get("text") or ""
        except Exception:
            pass
    # Fallback naive echo / rule based
    return f"[LLM stub] Je peux suggérer : {prompt[:200].strip()}..."
