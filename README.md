# Nova Base

A small **114M-parameter** language model trained from scratch: its own tokenizer, pre-training on 2B tokens (Google TPU v5e), and assistant fine-tuning on 169K conversations. Qwen3-compatible architecture. Trained mostly on Russian text.

- 🌐 Website: https://yar1kk666.github.io/nova-base/ · https://nova-base.yar1kk.workers.dev
- 🤗 Space: https://huggingface.co/spaces/zyrex66/nova-base
- 🤗 Weights: https://huggingface.co/zyrex66/nova-base

## What's here

| Path | What it is |
|---|---|
| `index.html` | the whole website, including the chat. The model runs **in the visitor's browser** with transformers.js (WebGPU, or CPU as a fallback) — no server needed |
| `hfspace/` | the same page packaged as a static Hugging Face Space |

## Run locally

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000. The first visit downloads the model (~270 MB) from Hugging Face; after that it's cached by the browser.

## Honest note

This is an experimental model: good at step-by-step arithmetic and simple questions, but it mixes up facts, writes shaky code, often replies in Russian, and can go in circles on long answers.
