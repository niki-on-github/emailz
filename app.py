import os
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder='public')

MAIL_HOST = os.getenv('MAIL_HOST', 'localhost')
MAIL_PORT = int(os.getenv('MAIL_PORT', '1025'))
DEFAULT_RECIPIENT = os.getenv('DEFAULT_RECIPIENT', 'self@signal.localdomain')
PORT = int(os.getenv('PORT', '3000'))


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

        import smtplib
        email_body = f"Subject: {subject}\n\n{message}"

        with smtplib.SMTP(MAIL_HOST, MAIL_PORT) as server:
            server.sendmail(DEFAULT_RECIPIENT, to, email_body)

        return jsonify({'success': True, 'message': 'Email sent successfully'})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT)