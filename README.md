# Nova Base

Маленькая языковая модель на **114 млн параметров**, обученная с нуля: свой токенизатор, предобучение на 2 млрд токенов (Google TPU v5e), обучение быть помощницей на 169 тыс. диалогов. Архитектура совместима с Qwen3.

- 🌐 Сайт: https://yar1kk666.github.io/nova-base/ · https://nova-base.yar1kk.workers.dev
- 💬 Чат с моделью: https://zyrex66-nova-base.hf.space
- 🤗 Веса: https://huggingface.co/zyrex66/nova-base

## Что здесь

| Папка | Что это |
|---|---|
| `index.html` | сайт (GitHub Pages и Cloudflare) — чат обращается к серверу на Hugging Face |
| `space/` | сервер чата для Hugging Face Space: FastAPI + transformers на CPU, ответы потоком |

## Запустить локально

```bash
cd space
pip install -r requirements.txt fastapi
MODEL_ID=zyrex66/nova-base uvicorn app:app --port 7860
```

Откройте http://localhost:7860.

## Честно

Это экспериментальная модель: хорошо считает столбиком и отвечает на простые вопросы, но путает факты, неуверенно пишет код и в длинных ответах может ходить по кругу.
