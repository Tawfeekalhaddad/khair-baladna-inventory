# Khair Baladna – Inventory & Operations Web System

Web application and REST API built for managing warehouse stock, foundation activities, logistics movements, and automated critical shortage alerts.

## Features
- SQLite-backed inventory ledger (`items`, `movements`)
- Automatic critical shortage threshold monitoring (`quantity <= min_threshold`)
- Dark-mode operational dashboard served via Python HTTP server

## Run Locally
```bash
python app.py
python -m unittest discover -s tests
```
