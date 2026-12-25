import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .schemas import AnalyzeRequest, AnalyzeResponse, HumanizeRequest, HumanizeResponse
from .engine import optional_lm
from .engine.detector import analyze
from .engine.diff import word_diff
from .engine.humanizer import humanize
from .engine.signals import PROVIDERS

app = FastAPI(title="SelfDetect", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_methods=["*"], allow_headers=["*"])
providers = list(PROVIDERS)
if optional_lm.enabled():
    providers.append(optional_lm.BinocularsProvider())
SAMPLES = json.loads((Path(__file__).parent / "data/samples.json").read_text(encoding="utf-8"))

def run(text, domain):
    return analyze(text, domain, providers)

@app.get("/api/health")
def health():
    return {"ok": True}

@app.get("/api/samples")
def samples():
    return SAMPLES

@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_route(req: AnalyzeRequest):
    return run(req.text, req.domain)

@app.post("/api/humanize", response_model=HumanizeResponse)
def humanize_route(req: HumanizeRequest):
    res = humanize(req.text, req.mode)
    return {**res, "diff": word_diff(req.text, res["text"]),
            "before": run(req.text, req.domain), "after": run(res["text"], req.domain)}
