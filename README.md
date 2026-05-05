# Email WebUI

Simple web interface to send emails via SMTP to a local mail server.

## Quick Start

```bash
docker build -t email-webui .
docker run -p 3000:3000 --env-file .env email-webui
```

Open http://localhost:3000

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| MAIL_HOST | localhost | SMTP server host |
| MAIL_PORT | 1025 | SMTP server port |
| DEFAULT_RECIPIENT | self@signal.localdomain | Default recipient |
| PORT | 3000 | Web server port |