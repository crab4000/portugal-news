# 🇵🇹 Portugal News Aggregator

A Django-based news aggregator that collects Portuguese news from RTP (Rádio e Televisão de Portugal) RSS feeds, with AI-powered Chinese summaries.

## Features

- **RSS Feed Collection**: Auto-fetches news from RTP across multiple categories
- **Chinese Summaries**: AI-generated Chinese translations/summaries for each article
- **REST API**: JSON endpoints for articles and categories
- **Responsive UI**: Clean, mobile-friendly news feed with category filtering
- **Django Admin**: Full admin interface for managing sources and articles

## Quick Start

```bash
# Install dependencies
pip install django feedparser requests

# Setup database
python manage.py migrate

# Initialize RSS sources & fetch news
python manage.py fetch_news

# Generate Chinese summaries
python manage.py summarize_news

# Run development server (LAN accessible)
python manage.py runserver 0.0.0.0:8888
```

## API Endpoints

- `GET /api/articles/?category=Mundo&limit=20&offset=0` — List articles
- `GET /api/categories/` — List all categories

## RSS Sources

- RTP Notícias (General, País, Mundo, Política, Economia, Desporto, Cultura, Tecnologia)

## Tech Stack

- **Backend**: Django 4.2 + SQLite
- **Feed Parser**: feedparser
- **AI Summaries**: NVIDIA API / Anthropic Claude
- **Frontend**: Vanilla HTML/CSS (server-rendered)
