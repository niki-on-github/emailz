document.getElementById('emailForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const submitBtn = document.getElementById('submitBtn');
    const status = document.getElementById('status');
    const to = document.getElementById('to').value;
    const subject = document.getElementById('subject').value;
    const message = document.getElementById('message').value;

    submitBtn.disabled = true;
    submitBtn.textContent = 'Sending...';
    status.classList.add('hidden');

    try {
        const response = await fetch('/api/send-email', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ to, subject, message })
        });

        const data = await response.json();

        if (data.success) {
            status.textContent = 'Email sent successfully!';
            status.className = 'status success';
            document.getElementById('emailForm').reset();
        } else {
            status.textContent = data.error || 'Failed to send email';
            status.className = 'status error';
        }
    } catch (err) {
        status.textContent = 'Network error. Please try again.';
        status.className = 'status error';
    }

    status.classList.remove('hidden');
    submitBtn.disabled = false;
    submitBtn.textContent = 'Send Email';
});