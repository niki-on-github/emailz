import os
import smtplib
from email.message import EmailMessage
from email.policy import SMTP

from flask import Flask, request, jsonify, send_from_directory

from mcp import add_mcp_endpoint

app = Flask(__name__, static_folder='public')

MAIL_HOST = os.getenv('MAIL_HOST', 'localhost')
MAIL_PORT = int(os.getenv('MAIL_PORT', '1025'))
DEFAULT_RECIPIENT = os.getenv('DEFAULT_RECIPIENT', 'self@signal.localdomain')
PORT = int(os.getenv('PORT', '3000'))
MCP_SIGNAL_ENABLED = os.getenv('MCP_SIGNAL_ENABLED', 'false').lower() == 'true'
MCP_EMAIL_ENABLED = os.getenv('MCP_EMAIL_ENABLED', 'false').lower() == 'true'


def send_mail(to, subject, message):
    # Long line limit keeps the body as plain text instead of base64/quoted-printable
    mail = EmailMessage(policy=SMTP.clone(max_line_length=998))
    mail['From'] = DEFAULT_RECIPIENT
    mail['To'] = to
    mail['Subject'] = subject
    mail.set_content(message)
    with smtplib.SMTP(MAIL_HOST, MAIL_PORT, timeout=10) as server:
        server.send_message(mail, DEFAULT_RECIPIENT, [to])


def mcp_send_signal(message, subject='Message'):
    send_mail(DEFAULT_RECIPIENT, subject, message)
    return 'Signal message sent'


def mcp_send_email(to, subject, message):
    send_mail(to.strip(), subject, message)
    return f'Email sent to {to.strip()}'


add_mcp_endpoint(
    app, '/mcp/signal', MCP_SIGNAL_ENABLED,
    'send_signal_message', 'Send a Signal message to the preconfigured recipient.',
    {'message': 'Message text', 'subject': 'Optional subject'},
    ['message'], mcp_send_signal)
add_mcp_endpoint(
    app, '/mcp/email', MCP_EMAIL_ENABLED,
    'send_email', 'Send a plain text email to the given address.',
    {'to': 'Recipient email address', 'subject': 'Email subject', 'message': 'Email text'},
    ['to', 'subject', 'message'], mcp_send_email)


@app.route('/')
def index():
    return send_from_directory('public', 'index.html')


@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('public', filename)


@app.route('/api/send-email', methods=['POST'])
def send_email():
    try:
        data = request.get_json()

        subject = data.get('subject', '').strip()
        message = data.get('message', '').strip()
        to = data.get('to', '').strip() or DEFAULT_RECIPIENT

        if not subject:
            return jsonify({'success': False, 'error': 'Subject is required'}), 400
        if not message:
            return jsonify({'success': False, 'error': 'Message is required'}), 400

        send_mail(to, subject, message)

        return jsonify({'success': True, 'message': 'Email sent successfully'})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT)