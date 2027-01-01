# Worldwide iTunes Charts

A responsive FastAPI app for exploring Apple iTunes Store charts by country or region. It displays top songs, albums, and music videos from Apple’s public RSS feeds.

## Run locally

```bash
uv run --with-requirements requirements.txt uvicorn main:app --host 0.0.0.0 --port 8501
```

Open `http://localhost:8501` in a browser. Vercel detects the FastAPI application from the top-level `app` object in `main.py`.

![GitHub commit activity](https://img.shields.io/github/commit-activity/y/ariankharazmi/ContentCharts-Web-Application)
