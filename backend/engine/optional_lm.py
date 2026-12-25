"""Optional Binoculars-style scorer. Off by default; needs torch and transformers.

Enable: SELFDETECT_LM=1, pip install torch transformers. First run downloads models.
Small default models only demonstrate the interface; the mapping is uncalibrated.
"""
import os
from .signals import Signal

def enabled() -> bool:
    return os.getenv("SELFDETECT_LM") == "1"

class BinocularsProvider:
    def __init__(self, observer="distilgpt2", performer="gpt2"):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(performer)
        self.obs = AutoModelForCausalLM.from_pretrained(observer).eval()
        self.perf = AutoModelForCausalLM.from_pretrained(performer).eval()

    def __call__(self, text, sentences) -> Signal:
        t = self.torch
        ids = self.tok(text, return_tensors="pt", truncation=True, max_length=512).input_ids
        if ids.shape[1] < 2:
            return Signal("lm", "Cross-perplexity", .5, {}, "Too short.")
        with t.no_grad():
            o = self.obs(ids).logits[0, :-1].log_softmax(-1)
            p = self.perf(ids).logits[0, :-1].log_softmax(-1)
        ppl = -o.gather(1, ids[0, 1:, None]).mean()
        cross = -(p.exp() * o).sum(-1).mean()
        ratio = float(ppl / cross)
        score = min(1.0, max(0.0, (1.1 - ratio) / .4))
        return Signal("lm", "Cross-perplexity", score, {"ratio": round(ratio, 3)}, f"Binoculars-style ratio {ratio:.2f}.")
