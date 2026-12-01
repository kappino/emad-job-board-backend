# System Design Document (SDD)
**Progetto:** Job Board Mobile App (Bacheca Annunci di Lavoro — MVP)  
**Versione:** 1.1  
**Data:** 2026-11-28

---

## 1. Architettura di Sistema

Il sistema segue un'architettura **Client-Server REST** a due livelli principali, con un reverse proxy HTTPS opzionale nel deploy su Proxmox.

```mermaid
flowchart LR
    subgraph Mobile["Smartphone (Client Flutter)"]
        UI["Schermate Material 3"]
        AUTH["AuthProvider (ChangeNotifier)"]
        API["ApiClient (http + Multipart)"]
        PREFS["SharedPreferences (Token)"]
        PDF["Cache Temp + OpenFilex"]
        UI --> AUTH
        UI --> API
        AUTH --> PREFS
        AUTH --> API
        UI --> PDF
    end

    subgraph Infra["Server Proxmox / Locale"]
        PROXY["Reverse Proxy HTTPS (Caddy/Nginx/CF Tunnel)"]
        subgraph BE["Backend FastAPI (Uvicorn)"]
            ROUTERS["Routers (auth, jobs, applications)"]
            DEPS["Auth & Ownership Dependencies"]
            SEC["Security (Argon2/Bcrypt, PDF Validator)"]
            ROUTERS --> DEPS
            ROUTERS --> SEC
        end
        DB[("SQLite (jobboard.db)")]
        FS[("Storage File (data/uploads/*.pdf)")]
        PROXY --> ROUTERS
        ROUTERS --> DB
        ROUTERS --> FS
    end

    API -- "HTTPS JSON / Multipart" --> PROXY
```

### Scelte architetturali principali
- **Front-end:** Flutter (`http`, `provider`, `shared_preferences`, `file_picker`, `path_provider`, `open_filex`), ispirato ai pattern del progetto di riferimento del corso (`Nytro`).
- **Back-end:** Python 3.11+ con **FastAPI** + **SQLite** (driver stdlib `sqlite3` con `row_factory`) + storage locale per i PDF.
- **Configurazione rete:** `API_BASE_URL` iniettato a build/run-time via `--dart-define=API_BASE_URL=...` per passare istantaneamente da `http://127.0.0.1:8000` (locale) a `https://<dominio-proxmox>` (produzione/demo).

---

## 2. Decomposizione in Sottosistemi

### 2.1 Back-end (`job-board-backend/`)
```text
job-board-backend/
├── app/
│   ├── main.py              # Istanza FastAPI, lifespan (init DB + uploads dir), CORS, router mount
│   ├── config.py            # Variabili ambiente (DB_PATH, UPLOAD_DIR, MAX_CV_BYTES)
│   ├── database.py          # Connessione SQLite, PRAGMA foreign_keys=ON, schema init
│   ├── security.py          # Hashing password (argon2/bcrypt), generazione token opachi, validazione PDF
│   ├── deps.py              # Depends(get_current_company) su Authorization: Bearer <token>
│   ├── schemas.py           # Modelli Pydantic (request/response)
│   └── routers/
│       ├── auth.py          # /api/auth/*
│       ├── jobs.py          # /api/jobs/* e /api/company/jobs
│       └── applications.py  # /api/jobs/{id}/applications e /api/company/applications/*
├── data/                    # Persistenza (volume Docker)
│   ├── jobboard.db
│   └── uploads/
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

### 2.2 Front-end (`job-board-frontend/`)
```text
job-board-frontend/
├── lib/
│   ├── main.dart                         # MultiProvider, tema Material 3, restoreSession, MaterialApp
│   ├── routes.dart                       # Rotte nominate + guard UX per area azienda
│   ├── config/
│   │   └── api_config.dart               # API_BASE_URL (--dart-define) + timeout
│   ├── models/
│   │   ├── company.dart
│   │   ├── job.dart
│   │   └── application.dart
│   ├── services/
│   │   └── api_client.dart               # GET/POST JSON, postMultipart, getBytes, gestione 401/errori
│   ├── providers/
│   │   └── auth_provider.dart            # Stato sessione azienda + SharedPreferences
│   ├── widgets/
│   │   └── error_view.dart               # Componenti riutilizzabili per errori/banner
│   └── screens/
│       ├── board_screen.dart             # R5: Bacheca pubblica
│       ├── job_detail_screen.dart        # R5: Dettaglio annuncio
│       ├── apply_screen.dart             # R6: Form candidatura + file_picker PDF
│       ├── login_screen.dart             # R2: Login azienda
│       ├── register_screen.dart          # R1: Registrazione azienda
│       ├── company_dashboard_screen.dart # R7 + R3: I miei annunci + Logout
│       ├── create_job_screen.dart        # R4: Nuovo annuncio
│       ├── job_applications_screen.dart  # R7: Candidature ricevute per annuncio
│       └── application_detail_screen.dart# R7: Dati candidato + download/apertura CV
└── pubspec.yaml
```

---

## 3. Modello Dati (SQLite)

```mermaid
erDiagram
    COMPANIES ||--o{ SESSIONS : "has"
    COMPANIES ||--o{ JOBS : "publishes"
    JOBS ||--o{ APPLICATIONS : "receives"

    COMPANIES {
        int id PK
        string name
        string email UK
        string password_hash
        string created_at
    }

    SESSIONS {
        string token_hash PK
        int company_id FK
        string created_at
        string expires_at
    }

    JOBS {
        int id PK
        int company_id FK
        string title
        string description
        string created_at
    }

    APPLICATIONS {
        int id PK
        int job_id FK
        string first_name
        string last_name
        string email
        string cv_original_name
        string cv_stored_name
        string created_at
    }
```

### DDL di riferimento
```sql
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;
PRAGMA busy_timeout = 5000;

CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    company_id INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL,
    cv_original_name TEXT NOT NULL,
    cv_stored_name TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE
);
```

---

## 4. Specifica delle API REST

Tutti gli errori — inclusi gli errori di validazione Pydantic (`422`) tramite `RequestValidationError` handler globale in `main.py` — restituiscono JSON uniforme `{"detail": "Messaggio leggibile"}`.

### 4.1 Autenticazione
- **`POST /api/auth/register`** *(Pubblico)*
  - Body: `{"name": "Acme Srl", "email": "hr@acme.it", "password": "..."}`
  - `201 Created`: `{"id": 1, "name": "Acme Srl", "email": "hr@acme.it", "created_at": "..."}`
  - Errori: `409 Conflict` (email già registrata), `422` (validazione).
- **`POST /api/auth/login`** *(Pubblico)*
  - Body: `{"email": "hr@acme.it", "password": "..."}`
  - `200 OK`: `{"token": "<opaque-token>", "company": {"id": 1, "name": "...", "email": "..."}}`
  - Errori: `401 Unauthorized` (credenziali non valide).
- **`GET /api/auth/me`** *(Bearer)*
  - `200 OK`: `{"id": 1, "name": "...", "email": "..."}`
- **`POST /api/auth/logout`** *(Bearer)*
  - Elimina il token dalla tabella `sessions`.
  - `204 No Content`.

### 4.2 Annunci
- **`GET /api/jobs`** *(Pubblico)*
  - `200 OK`: lista annunci ordinati per `created_at DESC`, ciascuno con `id`, `title`, `description`, `company_name`, `created_at`.
- **`GET /api/jobs/{job_id}`** *(Pubblico)*
  - `200 OK`: dettaglio singolo annuncio; `404` se inesistente.
- **`POST /api/jobs`** *(Bearer)*
  - Body: `{"title": "Flutter Developer", "description": "..."}`
  - `201 Created`: annuncio creato.
- **`GET /api/company/jobs`** *(Bearer)*
  - `200 OK`: lista dei **soli annunci dell'azienda autenticata**, con conteggio `applications_count`.

### 4.3 Candidature e CV
- **`POST /api/jobs/{job_id}/applications`** *(Pubblico, `multipart/form-data`)*
  - Form fields: `first_name`, `last_name`, `email`, file `cv` (PDF, max 5 MB).
  - `201 Created`: `{"id": 10, "job_id": 1, "first_name": "...", "last_name": "...", "email": "...", "cv_original_name": "cv.pdf", "created_at": "..."}`
  - Errori: `404` (annuncio inesistente), `400` (non PDF / magic bytes non validi), `413` (file > 5 MB).
- **`GET /api/company/jobs/{job_id}/applications`** *(Bearer + Ownership)*
  - Verifica che `jobs.company_id == current_company.id` (`404`/`403` altrimenti).
  - `200 OK`: lista candidature ordinate per `created_at DESC`.
- **`GET /api/company/applications/{app_id}/cv`** *(Bearer + Ownership)*
  - Verifica tramite `JOIN jobs` che la candidatura appartenga a un annuncio di `current_company.id`.
  - `200 OK`: `FileResponse` con `media_type="application/pdf"` e `Content-Disposition: inline; filename="..."`.

---

## 5. Sequence Diagram degli Scenari Critici

### S1 — Registrazione, Login e Pubblicazione Annuncio
```mermaid
sequenceDiagram
    actor Azienda
    participant App as Flutter App
    participant API as FastAPI Server
    participant DB as SQLite

    Azienda->>App: Compila RegisterScreen
    App->>API: POST /api/auth/register
    API->>DB: INSERT companies (password hash)
    API-->>App: 201 Created
    App-->>Azienda: Conferma + va a LoginScreen

    Azienda->>App: Compila LoginScreen
    App->>API: POST /api/auth/login
    API->>DB: Verifica hash + INSERT sessions(token)
    API-->>App: 200 OK {token, company}
    App->>App: Salva token in SharedPreferences
    App-->>Azienda: Mostra CompanyDashboardScreen

    Azienda->>App: Crea nuovo annuncio
    App->>API: POST /api/jobs (Bearer token)
    API->>DB: INSERT jobs(company_id, title, description)
    API-->>App: 201 Created
    App-->>Azienda: Annuncio visibile in dashboard e bacheca
```

### S2 — Consultazione Bacheca e Invio Candidatura con CV
```mermaid
sequenceDiagram
    actor Candidato
    participant App as Flutter App
    participant API as FastAPI Server
    participant DB as SQLite
    participant FS as Disk (uploads/)

    Candidato->>App: Apre app (non autenticato)
    App->>API: GET /api/jobs
    API->>DB: SELECT jobs JOIN companies
    API-->>App: 200 OK [annunci]
    App-->>Candidato: Mostra bacheca

    Candidato->>App: Seleziona annuncio + compila form + allega PDF
    App->>API: POST /api/jobs/{id}/applications (multipart/form-data)
    API->>API: Valida dimensione <= 5MB e magic bytes %PDF-
    API->>FS: Scrive data/uploads/{uuid}.pdf
    API->>DB: INSERT applications
    API-->>App: 201 Created
    App-->>Candidato: Mostra conferma invio
```

### S3 — Consultazione Candidature, Apertura CV e Logout
```mermaid
sequenceDiagram
    actor Azienda
    participant App as Flutter App
    participant API as FastAPI Server
    participant DB as SQLite
    participant FS as Disk (uploads/)

    Azienda->>App: Seleziona un proprio annuncio
    App->>API: GET /api/company/jobs/{id}/applications (Bearer)
    API->>DB: Verifica ownership + SELECT applications
    API-->>App: 200 OK [candidature]

    Azienda->>App: Seleziona candidatura + preme "Apri CV"
    App->>API: GET /api/company/applications/{app_id}/cv (Bearer)
    API->>DB: Verifica ownership (JOIN jobs)
    API->>FS: Legge {uuid}.pdf
    API-->>App: 200 OK (application/pdf bytes)
    App->>App: Salva in temp dir + apre con OpenFilex

    Azienda->>App: Preme Logout
    App->>API: POST /api/auth/logout (Bearer)
    API->>DB: DELETE FROM sessions WHERE token = ?
    API-->>App: 204 No Content
    App->>App: Rimuove token + pushNamedAndRemoveUntil("/")
    App-->>Azienda: Torna a BoardScreen (area riservata bloccata)
```

---

## 6. Security Design & Threat Model

| Minaccia | Mitigazione nel progetto |
|---|---|
| **Credential Stuffing / DB Leak** | Password hashate con `argon2`/`bcrypt` (salt univoco + costo computazionale). |
| **Token Hijacking / DB Leak Sessioni** | Token opachi generati con `secrets.token_urlsafe(32)` (256 bit di entropia), salvati in DB come `SHA-256(token)` (`token_hash`) con scadenza `expires_at` (+7 giorni) e revocati al logout (`DELETE FROM sessions`). |
| **IDOR (Broken Object Level Authorization)** | Ogni endpoint `/api/company/*` filtra esplicitamente per `company_id = current_company.id`. |
| **Path Traversal / Arbitrary File Upload / File Orfani** | Nome file su disco generato server-side (`uuid4().hex + ".pdf"`), verifica estensione + magic bytes `%PDF-`, limite 5 MB, e cleanup automatico del file in caso di errore DB. |
| **Sniffing su rete Wi-Fi pubblica/ateneo** | Deploy su Proxmox dietro reverse proxy HTTPS (TLS 1.2/1.3). |
| **Back-button bypass dopo Logout (Client)** | Rimozione token da memoria e `SharedPreferences` + `pushNamedAndRemoveUntil('/', (_) => false)` + route guard in `Routes.generate`. |

---

## 7. Strategia di Deploy

1. **Sviluppo & test locale:**
   - Backend: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
   - Client: `flutter run --dart-define=API_BASE_URL=http://<IP_LOCALE>:8000` (o `adb reverse tcp:8000 tcp:8000` con `http://127.0.0.1:8000`).
2. **Deploy su Proxmox + Dominio (Demo & Video):**
   - Container Docker (`docker compose up -d`) con volume persistente `./data:/app/data`.
   - Reverse proxy HTTPS (es. Nginx/Caddy/Traefik o Cloudflare Tunnel) che espone `https://<sottodominio>` verso porta `8000` del container.
   - Client: `flutter build apk --release --dart-define=API_BASE_URL=https://<sottodominio>` (o `flutter run --dart-define=...`).
