# Worldwide iTunes Charts

A responsive FastAPI app for exploring Apple iTunes Store charts by country or region. It displays top songs, albums, and music videos from Apple’s public RSS feeds.

## Run locally

```bash
uv run --with-requirements requirements.txt uvicorn main:app --host 0.0.0.0 --port 8501
```

Open `http://localhost:8501` in a browser. Vercel detects the FastAPI application from the top-level `app` object in `main.py`.

## Scheduled chart history scans

The Live Filter page stays idle until **Scan all charts** is clicked. A scan captures songs, albums, and music videos across every available storefront, regardless of the artist/release filter. The GitHub Actions workflow in `.github/workflows/chart-history-scan.yml` also runs every six hours and can be started manually with **Run workflow**. Add a repository Actions secret named `DATABASE_URL` containing the Neon connection string before enabling the workflow. Edit the workflow's `schedule` cron expression to change its cadence.

![GitHub commit activity](https://img.shields.io/github/commit-activity/y/ariankharazmi/ContentCharts-Web-Application)
