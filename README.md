# 📰 Rassegna Stampa — Portfolio Companies

Sistema automatico di rassegna stampa giornaliera via email, basato su Google News RSS e GitHub Actions.

---

## Struttura del progetto

```
├── rassegna.py          # Script principale
├── companies.csv        # Lista delle tue portfolio companies
├── requirements.txt     # Dipendenze Python
└── .github/
    └── workflows/
        └── rassegna.yml # Scheduler GitHub Actions
```

---

## Setup (una tantum, ~10 minuti)

### 1. Crea il repository su GitHub
- Vai su github.com → **New repository** → nome es. `rassegna-stampa`
- Carica tutti i file di questo progetto

### 2. Configura Gmail App Password
1. Vai su [myaccount.google.com/security](https://myaccount.google.com/security)
2. Abilita **Verifica in due passaggi** (se non già attiva)
3. Cerca **"App password"** → crea una nuova password per "Mail"
4. Copia il codice di 16 caratteri generato

### 3. Aggiungi i Secrets su GitHub
Nel tuo repository → **Settings → Secrets and variables → Actions → New repository secret**

| Nome secret       | Valore                          |
|-------------------|---------------------------------|
| `GMAIL_USER`      | tuo@gmail.com                   |
| `GMAIL_APP_PASS`  | la app password di 16 caratteri |
| `RECIPIENT_EMAIL` | email dove ricevere la rassegna |

### 4. Personalizza companies.csv
Modifica il file con le tue portfolio companies reali:

```csv
name,sector,keywords,lang
NomeAzienda,Settore,keyword aggiuntive,it
```

- **name**: nome dell'azienda (usato nella ricerca)
- **sector**: settore (solo per la visualizzazione nell'email)
- **keywords**: parole chiave extra per affinare la ricerca (opzionale)
- **lang**: `it` per italiano, `en` per inglese

### 5. Attiva e testa
- Vai su **Actions** nel tuo repo GitHub
- Clicca su **"Rassegna Stampa Giornaliera"** → **"Run workflow"** per testare subito
- Se tutto funziona, l'email arriverà ogni mattina alle **07:00 CET** (lun-ven)

---

## Personalizzazioni

### Cambiare orario di invio
In `.github/workflows/rassegna.yml`, modifica la riga cron:
```yaml
- cron: "0 6 * * 1-5"   # 06:00 UTC = 07:00 CET / 08:00 CEST
- cron: "0 5 * * 1-5"   # 05:00 UTC = 06:00 CET
```

### Includere il weekend
```yaml
- cron: "0 6 * * *"   # tutti i giorni
```

### Cambiare numero di articoli per azienda
In `rassegna.py`, modifica:
```python
MAX_ARTICLES_PER_COMPANY = 3   # default
```

### Cercare notizie delle ultime N ore
```python
LOOKBACK_HOURS = 24   # default: ultime 24h
```

---

## Dipendenze
- `feedparser` — parsing RSS feed Google News
- Librerie standard Python: `smtplib`, `csv`, `urllib`, `email`

```
pip install feedparser
```

---

## Note
- Google News RSS è gratuito e non richiede API key
- GitHub Actions è gratuito fino a 2.000 minuti/mese (abbondanti per questo use case)
- L'email viene inviata solo nei giorni lavorativi (configurabile)
