"""Local language-model reporting with constrained decoding over verified facts."""
from functools import lru_cache
import numpy as np
from enterprise_agent.io import ROOT


@lru_cache(maxsize=1)
def runtime():
    import onnxruntime as ort
    from tokenizers import Tokenizer
    folder = ROOT / "models" / "smollm2"
    if not (folder / "model_int8.onnx").exists():
        raise RuntimeError("Run python tools/fetch_model.py to install the local reporting model.")
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    model = ort.InferenceSession(str(folder / "model_int8.onnx"), opts, providers=["CPUExecutionProvider"])
    return model, Tokenizer.from_file(str(folder / "tokenizer.json"))


def handoff(department: str, facts: list[str], received: list[str] | None = None) -> str:
    """Generate a short handoff. Each decoding branch is an attested sentence.
    A forced suffix needs no further inference once only one candidate remains.
    """
    model, tokenizer = runtime()
    prompt = (f"<|im_start|>system\nYou represent {department}. Give the next department a concise factual handoff."
              f"<|im_end|>\n<|im_start|>user\n" + "\n".join((received or []) + facts) + "<|im_end|>\n<|im_start|>assistant\n")
    candidates = [tokenizer.encode(f, add_special_tokens=False).ids for f in facts]
    ids = tokenizer.encode(prompt, add_special_tokens=False).ids
    feed = {i.name: np.empty((1, 3, 0, 64), dtype=np.float32)
            for i in model.get_inputs() if i.name.startswith("past_key_values")}
    emitted = []
    past = 0
    while len(candidates) > 1:
        feed.update(input_ids=np.array([ids], dtype=np.int64),
                    position_ids=np.arange(past, past + len(ids), dtype=np.int64)[None, :],
                    attention_mask=np.ones((1, past + len(ids)), dtype=np.int64))
        logits, *cache = model.run(None, feed)
        choices = {c[len(emitted)] if len(c) > len(emitted) else 2 for c in candidates}
        token = max(sorted(choices), key=lambda t: logits[0, -1, t])
        if token == 2:
            return tokenizer.decode(emitted)
        candidates = [c for c in candidates if len(c) > len(emitted) and c[len(emitted)] == token]
        emitted.append(token)
        past += len(ids)
        ids = [token]
        feed = dict(zip((i.name for i in model.get_inputs() if i.name.startswith("past_key_values")), cache))
    return tokenizer.decode(candidates[0])


def report(run: dict) -> list[dict]:
    notes = []
    for department in ("HR", "Finance", "Administration", "IT"):
        events = [e for e in run["events"] if e["department"] == department]
        if events:
            names = ", ".join(e["name"] for e in events)
            last = events[-1]
            facts = [f"{department} completed {names}.",
                     f"{last['actor']} finished {last['name']} at slot {last['finish']}.",
                     f"{department} finished {len(events)} scheduled tasks by slot {last['finish']}."]
            notes.append({"agent": department, "text": handoff(department, facts, [e["message"] for e in events])})
    summary = run["reason"]
    candidates = [summary, f"{run['status']}. {summary}"]
    # Manager receives minimal department handoffs. Verified status constrains its output.
    received = [n["text"] for n in notes]
    overview = handoff("Management", candidates, received)
    if received:
        overview += " " + handoff("Management selecting a department update for the final report",
                                  received, [summary])
    notes.append({"agent": "Management", "text": overview})
    return notes

