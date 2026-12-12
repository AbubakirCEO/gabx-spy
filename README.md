
# GAB-X SPY

### GAB-X GLOBAL Corporation
**Intelligence & Cybersecurity Platform**

GAB-X SPY — open-source intelligence research and defensive cybersecurity platform.

## Features

- User registration and login
- JWT authentication
- OSINT public search
- Domain validation
- DNS analysis
- HTTPS checks
- SSL certificate inspection
- Security headers analysis
- Telegram bot integration
- CEO administration

## Technology

- Python 3.12
- FastAPI
- SQLAlchemy
- PostgreSQL
- Telegram Bot API
- HTML / CSS / JavaScript

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

Set environment variables:

- SECRET_KEY
- DATABASE_URL
- BOT_TOKEN
- CEO_ID

Run the server:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## API Documentation

After deployment:

`/docs`

Health check:

`/health`

## Deployment

Deploy using Render and the included render.yaml.

## Security

Use only authorized domains and public information sources.

## Developer

GAB-X GLOBAL Corporation

**Project:** GAB-X SPY  
**Version:** 1.0.0
