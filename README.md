# EMAD Job Board — Back-end

API REST in **Python + FastAPI + SQLite** per la gestione di una bacheca di annunci di lavoro (progetto MVP per il corso *Enterprise Mobile Application Development*, Università degli Studi di Salerno).

- **Front-end (Flutter):** [`kappino/emad-job-board-frontend`](https://github.com/kappino/emad-job-board-frontend)
- **Documentazione di progetto:** [Requirements Analysis Document (RAD)](docs/RAD.md) · [System Design Document (SDD)](docs/SDD.md)

---

## Architettura e Sicurezza

- **Persistenza:** SQLite (`data/jobboard.db`) con `PRAGMA foreign_keys = ON`, `journal_mode = WAL` e `busy_timeout = 5000`; file CV salvati su disco in `data/uploads/`.
- **Password & Sessioni:**
  - Password hashate con **Argon2** (`argon2-cffi`).
  - Token Bearer opachi (256 bit di entropia via `secrets.token_urlsafe(32)`), salvati su DB come **`SHA-256(token)`** (`token_hash`) con scadenza configurabile (`SESSION_TTL_DAYS=7`) e revoca immediata al logout (`DELETE FROM sessions`).
- **Protezione anti-IDOR (BOLA):** tutti gli endpoint `/api/company/*` verificano che `jobs.company_id == current_company.id` (ricavato dal Bearer token), restituendo `404` su risorse appartenenti ad altre aziende.
- **Upload sicuro CV PDF:** controllo estensione `.pdf`, dimensione massima (`5 MB`, `413`), verifica **magic bytes** `%PDF-`, salvataggio con nome `uuid4().hex + ".pdf"` (prevenzione *Path Traversal*) e cleanup automatico del file in caso di errore DB.
- **Errori uniformi:** `RequestValidationError` handler globale che normalizza anche i `422` Pydantic in `{"detail": "..."}`.

---

## Endpoint REST

| Metodo | Endpoint | Auth | Requisito |
|---|---|---|---|
| `GET` | `/api/health` | Pubblico | Healthcheck |
| `POST` | `/api/auth/register` | Pubblico | R1 – Registrazione azienda |
| `POST` | `/api/auth/login` | Pubblico | R2 – Login azienda |
| `GET` | `/api/auth/me` | Bearer | Ripristino sessione |
| `POST` | `/api/auth/logout` | Bearer | R3 – Logout e revoca token |
| `GET` | `/api/jobs` | Pubblico | R5 – Bacheca annunci |
| `GET` | `/api/jobs/{job_id}` | Pubblico | R5 – Dettaglio annuncio |
| `POST` | `/api/jobs` | Bearer | R4 – Pubblicazione annuncio |
| `GET` | `/api/company/jobs` | Bearer | R7 – I propri annunci (con conteggio candidature) |
| `POST` | `/api/jobs/{job_id}/applications` | Pubblico (`multipart/form-data`) | R6 – Invio candidatura + CV PDF |
| `GET` | `/api/company/jobs/{job_id}/applications` | Bearer + Ownership | R7 – Candidature ricevute per un proprio annuncio |
| `GET` | `/api/company/applications/{application_id}/cv` | Bearer + Ownership | R7 – Download CV PDF protetto |

---

## 1. Avvio in locale

### Opzione A — con `uv` (consigliata)
```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Opzione B — con `python3 -m venv` standard (Python 3.11/3.12)
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- Documentazione interattiva **Swagger UI**: `http://localhost:8000/docs`
- Healthcheck: `http://localhost:8000/api/health`

---

## 2. Deploy su server (Docker / Proxmox + HTTPS)

Il progetto include [Dockerfile](Dockerfile) (eseguito come utente non-root `appuser`) e [docker-compose.yml](docker-compose.yml) con volume persistente `./data:/app/data`.

```bash
git clone https://github.com/kappino/emad-job-board-backend.git
cd emad-job-board-backend
docker compose up -d --build
```

Per esporre il servizio su un dominio pubblico in **HTTPS** (es. dietro Caddy, Nginx Proxy Manager, Traefik o Cloudflare Tunnel su Proxmox):
- Inoltra il traffico HTTPS del tuo sottodominio (es. `https://jobs-api.tuodominio.it`) verso `http://<IP_CONTAINER>:8000`.
- Verifica da remoto con:
  ```bash
  curl https://jobs-api.tuodominio.it/api/health
  ```
- Compila/avvia il client Flutter passando `--dart-define=API_BASE_URL=https://jobs-api.tuodominio.it`.

### Variabili d'ambiente supportate
| Variabile | Default | Descrizione |
|---|---|---|
| `DATA_DIR` | `./data` (`/app/data` in Docker) | Cartella base per DB SQLite e upload PDF |
| `MAX_CV_BYTES` | `5242880` (5 MB) | Dimensione massima del file CV |
| `SESSION_TTL_DAYS` | `7` | Durata in giorni dei token di sessione |
