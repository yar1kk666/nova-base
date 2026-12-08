"""Nova Base — чат-сервер для Hugging Face Space (CPU).

GET  /            — сайт (static/index.html)
GET  /api/health  — модель загружена?
POST /api/chat    — {"messages": [{"role": "user"|"assistant", "content": "..."}]} → поток текста (text/plain)
"""
import os, threading, time
from pathlib import Path

import torch
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria, StoppingCriteriaList, TextIteratorStreamer

MODEL_ID = os.environ.get("MODEL_ID", "nova-base")
SYSTEM = "Ты — Nova, умная помощница на Mac. Отвечай по-русски (или на языке вопроса), точно и по делу."
MAX_NEW = int(os.environ.get("MAX_NEW", "600"))
MAX_CTX = 1800

torch.set_num_threads(max(1, os.cpu_count() or 1))
tok = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32).eval()
END = [tok.convert_tokens_to_ids("<|im_end|>"), tok.convert_tokens_to_ids("<|endoftext|>")]
lock = threading.Lock()  # один ответ за раз: у бесплатного сервера всего 2 ядра

app = FastAPI(title="Nova Base")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
STATIC = Path(__file__).parent / "static"


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/health")
def health():
    return {"ok": True, "model": "Nova Base", "params": sum(p.numel() for p in model.parameters())}


def prompt_ids(messages):
    msgs = [m for m in messages if m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str)][-8:]
    msgs = [{"role": m["role"], "content": m["content"][:2000]} for m in msgs]
    while True:
        text = tok.apply_chat_template([{"role": "system", "content": SYSTEM}] + msgs, add_generation_prompt=True, tokenize=False)
        ids = tok(text, return_tensors="pt").input_ids
        if ids.shape[1] + MAX_NEW <= MAX_CTX or len(msgs) <= 1:
            return ids[:, -(MAX_CTX - MAX_NEW):]
        msgs = msgs[2:] if len(msgs) > 2 else msgs[1:]


@app.post("/api/chat")
async def chat(req: Request):
    body = await req.json()
    msgs = body.get("messages") or []
    if not msgs or msgs[-1].get("role") != "user":
        return JSONResponse({"error": "нужно сообщение пользователя"}, status_code=400)
    ids = prompt_ids(msgs)
    stop = threading.Event()

    class Stop(StoppingCriteria):
        def __call__(self, *a, **k):
            return stop.is_set()

    streamer = TextIteratorStreamer(tok, skip_prompt=True, skip_special_tokens=False, timeout=120)
    kw = dict(input_ids=ids, attention_mask=torch.ones_like(ids), streamer=streamer, max_new_tokens=MAX_NEW,
              do_sample=True, temperature=0.3, top_p=0.9, repetition_penalty=1.1, eos_token_id=END, pad_token_id=END[1],
              stopping_criteria=StoppingCriteriaList([Stop()]))

    def run():
        with lock, torch.inference_mode():
            model.generate(**kw)

    threading.Thread(target=run, daemon=True).start()

    def gen():
        # маленькая модель иногда зацикливается: если строка или фраза повторяется — заканчиваем ответ
        text, seen = "", {}
        try:
            for piece in streamer:
                for t in ("<|im_end|>", "<|endoftext|>"):
                    piece = piece.replace(t, "")
                if not piece:
                    continue
                text += piece
                yield piece
                if "</think>" not in text:
                    continue
                answer = text.split("</think>")[-1]
                parts = [x.strip() for x in answer.replace(". ", ".\n").split("\n")[:-1] if len(x.strip()) > 20]
                if parts:
                    last = parts[-1]
                    if parts.count(last) >= 3 or (len(parts) >= 2 and parts.count(last) >= 2 and len(last) > 60):
                        stop.set()
                        break
        finally:
            stop.set()

    return StreamingResponse(gen(), media_type="text/plain; charset=utf-8", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
