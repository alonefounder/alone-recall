"""Provider chain: Fireworks Nexus Auto first, then any OpenAI-compatible fallback.
Nexus Auto picks a model per request; we mirror that with `model: auto`."""
import json, re, time, httpx
from .config import PROVIDERS

def chat(messages, max_tokens=4000, temperature=0.4):
    last = None
    for pr in PROVIDERS:
        try:
            r = httpx.post(
                f"{pr['base']}/chat/completions",
                headers={"Authorization": f"Bearer {pr['key']}"},
                json={"model": pr["model"], "messages": messages,
                      "max_tokens": max_tokens, "temperature": temperature},
                timeout=180,
            )
            r.raise_for_status()
            data = r.json()
            txt = data["choices"][0]["message"].get("content") or ""
            used = data.get("model", pr["model"])
            if txt.strip():
                return txt, {"provider": pr["name"], "model": used}
            last = "empty content"
        except Exception as e:
            last = e
    raise RuntimeError(f"no provider reachable: {last}")

def _loads_lenient(txt):
    txt = txt.strip()
    if txt.startswith("```"):
        txt = txt.strip("`")
        i = txt.find("{")
        if i > 0: txt = txt[i:]
    i = txt.find("{")
    if i < 0: raise ValueError("no JSON object in response")
    txt = txt[i:]
    try:
        obj, _ = json.JSONDecoder().raw_decode(txt)
        return obj
    except json.JSONDecodeError:
        pass
    txt2 = re.sub(r",\s*([}\]])", r"\1", txt)
    try:
        obj, _ = json.JSONDecoder().raw_decode(txt2)
        return obj
    except json.JSONDecodeError:
        j = txt2.rfind("}")
        obj, _ = json.JSONDecoder().raw_decode(txt2[:j+1])
        return obj

def ask_json(system, user, max_tokens=8000):
    last_err = ""
    for attempt in range(3):
        txt, meta = chat([{"role":"system","content":system},{"role":"user","content":user}], max_tokens=max_tokens + attempt*4000)
        try:
            return _loads_lenient(txt), meta
        except Exception as e:
            last_err = f"{e} | head={txt[:80]!r} len={len(txt)}"
            time.sleep(1.5)
    raise ValueError(f"model did not return JSON after retries: {last_err}")
