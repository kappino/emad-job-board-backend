# Requirements Analysis Document (RAD)
**Progetto:** Job Board Mobile App (Bacheca Annunci di Lavoro — MVP)  
**Corso:** Enterprise Mobile Application Development (EMAD)  
**Versione:** 1.1  
**Data:** 2026-11-28

---

## 1. Introduzione

### 1.1 Scopo del sistema
Sviluppare un **Minimum Viable Product (MVP)** client-server per la gestione di una bacheca di annunci di lavoro:
- Le **aziende registrate** pubblicano offerte di lavoro e consultano le candidature ricevute (incluso il curriculum allegato).
- I **candidati** consultano liberamente la bacheca senza registrazione né login e inviano la propria candidatura allegando il CV.

### 1.2 Vincoli di consegna e tecnologici
- **Front-end:** applicazione mobile sviluppata in **Flutter**, eseguita su smartphone reale per la registrazione delle demo.
- **Back-end:** servizio custom sviluppato in proprio (nessun BaaS come Firebase o Supabase), con persistenza reale di dati e file.
- **Deliverable:**
  1. Due repository GitHub pubblici distinti (front-end e back-end).
  2. Tre video registrati su smartphone reale che dimostrano end-to-end gli scenari **S1**, **S2** e **S3**.

---

## 2. Attori e Modello di Dominio

### 2.1 Attori
| Attore | Autenticazione | Responsabilità |
|---|---|---|
| **Azienda** | Registrata (email + password) | Crea account, accede, pubblica annunci, consulta le candidature ricevute per i propri annunci, apre i CV, esegue logout. Non si candida. |
| **Candidato** | Nessuna (anonimo) | Consulta la bacheca pubblica, legge il dettaglio degli annunci, invia candidatura con generalità e file CV. |

### 2.2 Entità di dominio
- **Azienda (`Company`)**: `id`, `name` (ragione sociale), `email` (univoca), `password_hash`, `created_at`.
- **Annuncio (`Job`)**: `id`, `company_id`, `title`, `description`, `created_at`.
- **Candidatura (`Application`)**: `id`, `job_id`, `first_name`, `last_name`, `email`, `cv_original_name`, `cv_stored_name`, `created_at`.

---

## 3. Requisiti Funzionali (R1–R7)

| ID | Requisito | Attore | Descrizione |
|---|---|---|---|
| **R1** | Registrazione | Azienda | Crea un nuovo account fornendo nome azienda, email univoca e password. |
| **R2** | Login | Azienda | Accede con email e password ottenendo l'accesso all'area riservata. |
| **R3** | Logout | Azienda | Termina la sessione corrente, revoca il token e rende inaccessibile l'area riservata. |
| **R4** | Pubblicazione annuncio | Azienda | Crea un nuovo annuncio con titolo e descrizione; l'annuncio diventa visibile nella bacheca pubblica. |
| **R5** | Consultazione bacheca | Candidato | Visualizza l'elenco degli annunci pubblicati e apre il dettaglio di un singolo annuncio. |
| **R6** | Candidatura | Candidato | Invia una candidatura per un annuncio compilando nome, cognome, email e allegando un file CV (PDF). |
| **R7** | Consultazione candidature | Azienda | Visualizza l'elenco dei propri annunci, seleziona un annuncio per vederne le candidature ricevute, apre il dettaglio del candidato e visualizza il CV allegato. |

---

## 4. Scenari / Use Case (S1–S3)

```mermaid
flowchart LR
    subgraph Public["Area Pubblica (Candidato)"]
        B["Bacheca Annunci (R5)"] --> D["Dettaglio Annuncio (R5)"]
        D --> A["Form Candidatura + CV PDF (R6)"]
    end

    subgraph Auth["Autenticazione Azienda"]
        REG["Registrazione (R1)"] --> LOG["Login (R2)"]
    end

    subgraph Private["Area Riservata (Azienda Autenticata)"]
        DASH["I Miei Annunci (R7)"] --> NEW["Nuovo Annuncio (R4)"]
        DASH --> APPS["Lista Candidature (R7)"]
        APPS --> APPD["Dettaglio Candidato + Apri CV (R7)"]
        DASH --> OUT["Logout (R3)"]
    end

    B --> LOG
    LOG --> DASH
    NEW -. "pubblica in" .-> B
    OUT -. "reset stack" .-> B
```

### S1 — Pubblicare un annuncio (R1, R2, R4)
- **Precondizione:** L'azienda non possiede ancora un account.
- **Flusso principale:**
  1. L'azienda apre la schermata di registrazione, inserisce ragione sociale, email e password, e conferma.
  2. Il sistema valida i dati, crea l'account, mostra conferma e indirizza alla schermata di login.
  3. L'azienda esegue il login con email e password.
  4. Il sistema autentica l'azienda e mostra l'area riservata (*I miei annunci*) con una `NavigationBar` per passare tra **I miei annunci** e la **Bacheca** pubblica.
  5. L'azienda avvia la creazione di un nuovo annuncio, inserisce titolo e descrizione, e conferma.
  6. Il sistema salva l'annuncio in modo persistente; l'annuncio compare sia nell'elenco *I miei annunci* sia nella tab **Bacheca** pubblica (dove il pulsante *Candidati* resta nascosto all'azienda autenticata, poiché l'azienda non si candida).
- **Flussi alternativi / errori:** Email già registrata (`409`), credenziali errate (`401`), campi mancanti/non validi (`400`/`422`).
- **Postcondizione:** Account azienda e nuovo annuncio persistiti sul server.

### S2 — Candidarsi a un annuncio (R5, R6)
- **Precondizione:** Il candidato apre l'app senza autenticarsi; esiste almeno un annuncio pubblicato.
- **Flusso principale:**
  1. L'app mostra la bacheca pubblica con l'elenco degli annunci.
  2. Il candidato seleziona un annuncio e visualizza il dettaglio completo (titolo, azienda, descrizione, data).
  3. Il candidato preme *Candidati*, compila nome, cognome, email, seleziona un file PDF come curriculum e conferma l'invio.
  4. Il server salva candidatura e file PDF su disco; l'app mostra un messaggio di conferma e torna al dettaglio/bacheca.
- **Flussi alternativi / errori:** File non selezionato, formato diverso da PDF, dimensione oltre limite (`413`), errore di rete.
- **Postcondizione:** Candidatura persistita nel DB e file CV archiviato sul server.

### S3 — Consultare le candidature e uscire (R7, R3)
- **Precondizione:** L'azienda è autenticata e possiede almeno un annuncio con almeno una candidatura ricevuta.
- **Flusso principale:**
  1. Dall'area riservata, l'azienda vede l'elenco dei **propri** annunci e ne seleziona uno.
  2. L'app mostra l'elenco delle candidature ricevute per quell'annuncio.
  3. L'azienda seleziona una candidatura, visualizza i dati del candidato (nome, cognome, email, nome file CV) e apre il CV allegato.
  4. L'azienda esegue il **Logout**.
  5. Il sistema revoca il token, cancella lo stato locale e riporta alla bacheca pubblica azzerando lo stack di navigazione.
- **Postcondizione:** Sessione terminata; l'area riservata non è più accessibile né tramite navigazione né con il tasto *Indietro*.

---

## 5. Requisiti Non Funzionali (NFR)

| Categoria | Requisito |
|---|---|
| **Persistenza** | Dati (aziende, annunci, candidature, sessioni) e file CV sopravvivono a chiusura dell'app e riavvio del server. |
| **Sicurezza — Credenziali** | Password salvate con hashing adattivo (`argon2` o `bcrypt`), mai in chiaro né con hash veloce senza salt. |
| **Sicurezza — Autorizzazione** | Controllo di proprietà (**anti-IDOR**): un'azienda può consultare solo le candidature e i CV dei propri annunci. |
| **Sicurezza — Upload** | Validazione estensione `.pdf` + magic bytes `%PDF-`, limite dimensione (5 MB), salvataggio con nome UUID (prevenzione *Path Traversal*). |
| **Sicurezza — Trasporto** | Supporto HTTPS (TLS) in deploy su server Proxmox con dominio pubblico; configurazione base URL parametrizzata (`--dart-define`). |
| **Usabilità & Resilienza** | Gestione esplicita di stati *loading*, *lista vuota*, *errore di rete* (timeout) e *sessione scaduta (401)*. |
| **Portabilità** | Il back-end deve essere avviabile sia in container su Proxmox sia in locale su qualunque PC con un comando documentato. |

---

## 6. Matrice di Tracciabilità

| Req | Scenario | Endpoint Backend | Schermata Flutter |
|---|---|---|---|
| R1 | S1 | `POST /api/auth/register` | `RegisterScreen` |
| R2 | S1 | `POST /api/auth/login`, `GET /api/auth/me` | `LoginScreen` |
| R3 | S3 | `POST /api/auth/logout` | `CompanyDashboardScreen` (azione Logout) |
| R4 | S1 | `POST /api/jobs` | `CreateJobScreen` |
| R5 | S2 | `GET /api/jobs`, `GET /api/jobs/{id}` | `BoardScreen`, `JobDetailScreen` |
| R6 | S2 | `POST /api/jobs/{id}/applications` | `ApplyScreen` |
| R7 | S3 | `GET /api/company/jobs`, `GET /api/company/jobs/{id}/applications`, `GET /api/company/applications/{id}/cv` | `CompanyDashboardScreen`, `JobApplicationsScreen`, `ApplicationDetailScreen` |
