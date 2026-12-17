"""Provider chain: Fireworks Nexus Auto first, then any OpenAI-compatible fallback.
Nexus Auto picks a model per request; we mirror that with `model: auto`."""
import json, httpx
from .config import PROVIDERS

def chat(messages, max_tokens=900, temperature=0.4):
    last = None
    for pr in PROVIDERS:
        try:
            r = httpx.post(
                f"{pr['base']}/chat/completions",
                headers={"Authorization": f"Bearer {pr['key']}"},
                json={"model": pr["model"], "messages": messages,
                      "max_tokens": max_tokens, "temperature": temperature},
                timeout=60,
            )
            r.raise_for_status()
            data = r.json()
            txt = data["choices"][0]["message"]["content"]
            used = data.get("model", pr["model"])
            return txt, {"provider": pr["name"], "model": used}
        except Exception as e:
            last = e
    raise RuntimeError(f"no provider reachable: {last}")

def ask_json(system, user, max_tokens=1200):
    txt, meta = chat([{"role":"system","content":system},{"role":"user","content":user}], max_tokens=max_tokens)
    txt = txt.strip()
    if txt.startswith("```"):
        txt = txt.strip("`")
        txt = txt[txt.find("{"):] if "{" in txt else txt
    start, end = txt.find("{"), txt.rfind("}")
    if start >= 0 and end > start:
        try: return json.loads(txt[start:end+1]), meta
        except Exception: pass
    raise ValueError("model did not return JSON")
