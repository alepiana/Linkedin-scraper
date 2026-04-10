# LinkedIn Saved Posts Scraper & AI Analyzer

Sistema completo per estrarre i tuoi post salvati da LinkedIn e analizzarli con Claude AI.

## 📋 Overview

Questo progetto è composto da due componenti principali:

1. **Scraper** (`linkedin_scraper.py`): Estrae tutti i dati dai post salvati su LinkedIn
2. **Analyzer** (`linkedin_analyzer.py`): Analizza i dati estratti usando Claude AI

## 🎯 Cosa estrae lo scraper

Per ogni post salvato, lo scraper estrae:

- **Autore**: nome, headline, link profilo
- **Contenuto**: testo completo, timestamp, hashtag
- **Link**: tutti i link esterni e interni
- **Articoli condivisi**: titolo e URL
- **Media**: URL delle immagini
- **Engagement**: numero di reaction e commenti
- **Metadata**: data di estrazione

## 🚀 Setup

### 1. Installazione dipendenze

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configurazione API Key (per l'analyzer)

Crea un file `.env` nella stessa directory:

```bash
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

Oppure esporta come variabile d'ambiente:

```bash
export ANTHROPIC_API_KEY="sk-ant-xxxxxxxxxxxxx"
```

## 📖 Utilizzo

### Passo 1: Scraping dei post

```bash
python linkedin_scraper.py
```

Lo script ti chiederà:
- Email LinkedIn
- Password LinkedIn

**Configurazioni disponibili:**

```python
scraper = LinkedInScraper(headless=False)  # headless=True per eseguire senza GUI
output_file = scraper.run(
    email="tua@email.com",
    password="tua_password",
    max_scrolls=30  # numero massimo di scroll per caricare i post
)
```

**Output:** `linkedin_saved_posts.json` con tutti i dati estratti

### Passo 2: Analisi con AI

```bash
python linkedin_analyzer.py
```

Lo script offrirà un menu interattivo con le seguenti opzioni:

1. **Analyze trends and main topics** - Identifica temi ricorrenti e tendenze
2. **Categorize posts by theme** - Organizza i post in categorie tematiche
3. **Create learning path** - Genera un percorso di apprendimento personalizzato
4. **Get summary and key insights** - Sommario esecutivo dei contenuti
5. **Ask a specific question** - Fai domande specifiche sui post

## 📊 Esempio di output JSON

```json
{
  "extraction_date": "2026-02-12T14:30:00",
  "total_posts": 150,
  "posts": [
    {
      "author": {
        "name": "Andrew Ng",
        "headline": "Founder of DeepLearning.AI",
        "profile_url": "https://linkedin.com/in/andrewyng"
      },
      "content": {
        "text": "Excited to share our latest research...",
        "timestamp": "2 days ago",
        "hashtags": ["#AI", "#MachineLearning"],
        "shared_article": {
          "title": "New Transformer Architecture",
          "url": "https://arxiv.org/..."
        }
      },
      "engagement": {
        "reactions": "1,234",
        "comments": "56 comments"
      },
      "links": [...],
      "media": [...]
    }
  ]
}
```

## 🔧 Personalizzazione

### Modificare i selettori CSS

Se LinkedIn cambia la struttura HTML, puoi aggiornare i selettori in `linkedin_scraper.py`:

```python
# Esempio: modificare il selettore per il nome autore
author_name = post_element.locator('.update-components-actor__name').first
```

### Aggiungere nuovi tipi di analisi

In `linkedin_analyzer.py`, puoi creare nuovi metodi di analisi:

```python
def custom_analysis(self, posts_data: Dict) -> str:
    posts_text = self.format_posts_for_analysis(posts_data)
    
    prompt = f"""La tua analisi personalizzata...
    
    {posts_text}
    """
    
    message = self.client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}]
    )
    
    return message.content[0].text
```

## ⚠️ Note importanti

### Sicurezza
- **NON condividere** il file con le tue credenziali LinkedIn
- Usa variabili d'ambiente per API keys
- Considera l'uso di un password manager

### Termini di servizio LinkedIn
- Questo scraper è per **uso personale** dei tuoi dati
- LinkedIn potrebbe rilevare attività automatizzate
- Usa con moderazione e rispetto dei rate limits
- Non utilizzare per scraping di massa o dati di altri utenti

### Rate limiting
- Lo scraper include delay casuali per simulare comportamento umano
- Evita di eseguirlo troppo frequentemente (consigliato: max 1 volta al giorno)
- LinkedIn potrebbe temporaneamente bloccare l'accesso se rileva pattern sospetti

### Manutenzione
- LinkedIn può cambiare la struttura HTML in qualsiasi momento
- Potrebbe essere necessario aggiornare i selettori CSS
- Testa lo scraper periodicamente per verificare che funzioni

## 🐛 Troubleshooting

### Lo scraper non trova i post
- Verifica di essere nella sezione corretta (URL: `linkedin.com/my-items/saved-posts/`)
- Aumenta i delay: `self.human_delay(5, 8)` invece di `(2, 4)`
- Controlla i selettori CSS con DevTools del browser

### Login fallito
- Verifica credenziali
- LinkedIn potrebbe richiedere verifica 2FA (esegui manualmente una volta)
- Prova a eseguire in modalità non-headless per vedere cosa succede

### Analyzer non funziona
- Verifica che ANTHROPIC_API_KEY sia configurata correttamente
- Controlla di avere crediti API sufficienti
- Verifica il formato del file JSON

## 💡 Use Cases

### 1. Knowledge Base personale
Estrai e organizza tutti i contenuti interessanti per creare la tua knowledge base su AI/ML

### 2. Newsletter personale
Genera sommari settimanali dei contenuti salvati

### 3. Learning Path
Crea percorsi di apprendimento strutturati basati sui tuoi interessi

### 4. Trend Analysis
Identifica trend emergenti nel tuo campo di interesse

### 5. Content Curation
Seleziona i migliori contenuti per condividerli con il tuo team

## 📝 Prossimi miglioramenti possibili

- [ ] Export in formato Markdown/Notion
- [ ] Integrazione con database (PostgreSQL/MongoDB)
- [ ] Dashboard web per visualizzare analisi
- [ ] Scheduling automatico (cron job)
- [ ] Filtraggio per data/autore/keyword
- [ ] Export in PDF/DOCX
- [ ] Integrazione con strumenti di note-taking (Obsidian, Roam)
- [ ] Estrazione commenti rilevanti
- [ ] Sentiment analysis
- [ ] Network analysis degli autori

## 📄 Licenza

Uso personale. Rispetta i termini di servizio di LinkedIn.

## 🤝 Contributi

Questo è un progetto personale, ma sentiti libero di forkarlo e adattarlo alle tue esigenze!

## ⚡ Quick Start

```bash
# 1. Installa
pip install -r requirements.txt
playwright install chromium

# 2. Scraping
python linkedin_scraper.py

# 3. Analisi
export ANTHROPIC_API_KEY="sk-ant-xxx"
python linkedin_analyzer.py
```

---

**Buon scraping! 🚀**
