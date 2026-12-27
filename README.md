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
| MCP_SIGNAL_ENABLED | false | Enable the `/mcp/signal` endpoint |
| MCP_EMAIL_ENABLED | false | Enable the `/mcp/email` endpoint |

## MCP

Two optional MCP endpoints (Streamable HTTP), each enabled on its own via the variables above:

| Endpoint | Tool | Description |
|----------|------|-------------|
| `/mcp/signal` | `send_signal_message(message, subject?)` | Always sends to `DEFAULT_RECIPIENT` |
| `/mcp/email` | `send_email(to, subject, message)` | Sends to the given address |

There is no authentication or rate limiting, so only expose them on a trusted network.

Example client config:

```json
{
  "mcpServers": {
    "signal": { "type": "http", "url": "http://localhost:3000/mcp/signal" },
    "email": { "type": "http", "url": "http://localhost:3000/mcp/email" }
  }
}
```
