# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Personal portfolio site built with Django 5.2. Spanish-language UI (`LANGUAGE_CODE = 'es'`). Deployed on Railway at `josecalleja.dev`. Two apps: `portfolio` (home page, project showcase, contact form) and `blog` (renamed "Trabajos" in the UI).

## Commands

Activate the local venv first (`venv/`), or use `python` directly if already active.

```bash
python manage.py runserver          # dev server at http://127.0.0.1:8000
python manage.py migrate            # apply migrations
python manage.py makemigrations     # after model changes
python manage.py createsuperuser    # for /admin access
python manage.py collectstatic      # gather static into staticfiles/ (run in prod build)
python manage.py test               # run all tests
python manage.py test portfolio     # single app
python manage.py test portfolio.tests.SomeTest.test_method   # single test
```

Note: `portfolio/tests.py` and `blog/tests.py` are currently empty scaffolds.

## Environment & configuration

Settings live in `django_portfolio/settings.py`. Environment loading is deliberate and non-standard:

- **Local (default):** loads `.env.example` — the project runs out of the box with SQLite and console email, no `.env` needed.
- **Production:** set `DJANGO_ENV=production` (or `prod`), which loads `.env` and flips `DEBUG` off, uses SMTP email, and requires SSL for remote databases.
- Override the env file path with `DOTENV_PATH`. Platform-provided env vars always win (`override=False`).

Database selection (`settings.py`): if `DATABASE_URL` is set, uses PostgreSQL via `dj_database_url` (SSL auto-required for non-local hosts unless `DATABASE_SSL_REQUIRE` overrides); otherwise falls back to SQLite (`db.sqlite3`). `docker-compose.yml` provides a local Postgres 16 instance — set `DATABASE_URL=postgresql://postgres:postgres@localhost:5432/portfolio` to use it.

When editing `ALLOWED_HOSTS` / `CSRF_TRUSTED_ORIGINS`, both are hardcoded lists in `settings.py` (currently `josecalleja.dev`, `www.josecalleja.dev`, and the Railway URL).

## Deployment

Railway uses the `Procfile`: `collectstatic --noinput && gunicorn django_portfolio.wsgi`. Static files are served by WhiteNoise (`CompressedManifestStaticFilesStorage`) — no separate static host. Media uploads go to `media/` on the local filesystem (not persisted across Railway deploys).

## Architecture notes

- **Routing** is centralized in `django_portfolio/urls.py`; `blog` has its own `urls.py` with `app_name = 'blog'`. The blog was renamed to "Trabajos": `/trabajos/` is canonical, and old `/blog/...` paths are permanent `RedirectView` redirects. Preserve these redirects when touching URLs.
- **Home page** (`portfolio/views.py`) is `@never_cache` and renders projects plus a hardcoded `SKILLS` list defined at module level in the view — edit skills there, not in a template or DB.
- **Contact form** posts to `/contacto/` (`@require_POST`), validates via `portfolio/forms.py:ContactForm`, sends mail, and redirects back to `home#contacto` with a Django `messages` flash. Locally, emails print to the console.
- **Project model** (`portfolio/models.py`): `technologies` is a comma-separated `CharField`; use the `technology_list` property to split it (handles NULL/blank safely — see recent fix in git history).
- **Templates** extend `portfolio/templates/layout.html`; shared fragments live in `portfolio/templates/partials/`. Frontend assets are plain `portfolio/static/main.css` and `main.js` (no build step; Font Awesome icon classes drive the skills section).
