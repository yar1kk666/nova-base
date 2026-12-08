# Nova Base

A small **114M-parameter** language model trained from scratch: its own tokenizer, pre-training on 2B tokens (Google TPU v5e), and assistant fine-tuning on 169K conversations. Qwen3-compatible architecture. Trained mostly on Russian text.

- 🌐 Website: https://yar1kk666.github.io/nova-base/ · https://nova-base.yar1kk.workers.dev
- 💬 Live chat server: https://zyrex66-nova-base.hf.space
- 🤗 Weights: https://huggingface.co/zyrex66/nova-base

## What's here

| Path | What it is |
|---|---|
| `index.html` | the website (GitHub Pages and Cloudflare); its chat talks to the Hugging Face server |
| `space/` | the chat server for the Hugging Face Space: FastAPI + transformers on CPU, streamed replies |

## Run locally

```bash
cd space
pip install -r requirements.txt
MODEL_ID=zyrex66/nova-base uvicorn app:app --port 7860
```

Then open http://localhost:7860.

## Honest note

This is an experimental model: good at step-by-step arithmetic and simple questions, but it mixes up facts, writes shaky code, often replies in Russian, and can go in circles on long answers.
