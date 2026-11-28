# EMAD Job Board — Back-end

API REST in **Python + FastAPI + SQLite** per la bacheca di annunci di lavoro (corso *Enterprise Mobile Application Development*).

## Avvio in locale
```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Documentazione interattiva (Swagger UI): `http://localhost:8000/docs`
