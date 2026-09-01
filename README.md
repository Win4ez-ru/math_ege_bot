# Math EGE Bot

[![CI](https://github.com/Win4ez-ru/math_ege_bot/actions/workflows/ci.yml/badge.svg)](https://github.com/Win4ez-ru/math_ege_bot/actions/workflows/ci.yml)

Telegram bot for preparing for Russian EGE and OGE mathematics exams. It combines student practice, quizzes, homework workflows, learning materials, and teacher-facing progress tools in one bot.

> Security note: runtime credentials, user records, homework submissions, and uploaded learning materials are intentionally excluded from this repository.

## Features

- EGE profile, EGE basic, OGE, and school-level topic navigation.
- Topic quizzes with generated answer options and progress tracking.
- Teacher mode for students, materials, homework, statistics, and quiz creation.
- Homework submission and review workflows with document and image support.
- Lightweight health endpoint for deployments that require an HTTP service.

## Stack

- Python 3.11+
- `python-telegram-bot` 20
- Flask health endpoint
- JSON persistence for a small single-process deployment

## Project structure

```text
bot/          Telegram handlers, keyboards, and quiz data
config/       Environment-backed settings and exam configuration
database/     Persistence layer
scripts/      Maintenance utilities
main.py       Application entry point
keep_alive.py HTTP health endpoint
```

## Local setup

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Create the local environment file:

   ```bash
   cp .env.example .env
   ```

4. Add a fresh Telegram bot token and your Telegram user ID to `.env`, then run:

   ```bash
   python main.py
   ```

The app creates local `data/` and `uploads/` content at runtime. These paths are ignored by Git and must not contain portfolio fixtures or production data.

## Checks

```bash
python -m compileall -q bot config database scripts main.py keep_alive.py
python -m pytest
```

GitHub Actions runs the same checks for every push and pull request.

## Production notes

- Use one application process while JSON persistence is enabled.
- Store `BOT_TOKEN` and `ADMIN_ID` in the deployment platform's secret manager.
- Back up runtime data outside the repository.
- Replace JSON storage with PostgreSQL or another transactional database before scaling to multiple workers.
- Do not log message bodies, Telegram IDs, or uploaded file contents.

## Roadmap

- Transactional database storage and migrations.
- Structured application logging and monitoring.
- More unit tests for quiz and homework workflows.
- Containerized deployment and release automation.
