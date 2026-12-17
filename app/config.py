import os, json, pathlib
def _secrets():
    p = pathlib.Path(__file__).resolve().parents[1] / "secrets.json"
    if p.exists():
        try: return json.loads(p.read_text())
        except Exception: return {}
    return {}
_S = _secrets()
PROVIDERS = []
if os.getenv("NEXUS_API_KEY"):
    PROVIDERS.append({"name":"nexus","base":os.getenv("NEXUS_API_BASE","https://api.nexus.fireworks.ai/v1"),"key":os.getenv("NEXUS_API_KEY"),"model":"auto"})
if _S.get("LLM_API_KEY"):
    PROVIDERS.append({"name":"fallback","base":_S.get("LLM_BASE_URL",""),"key":_S["LLM_API_KEY"],"model":( (_S.get("LLM_MODELS") if isinstance(_S.get("LLM_MODELS"),list) else [_S.get("LLM_MODELS")] ) or [""])[0]})
