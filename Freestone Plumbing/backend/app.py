"""
Freestone Plumbing - Quote Request Backend
Flask application for handling quote form submissions
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import sqlite3
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

# Import configuration
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
CORS(app, origins=Config.ALLOWED_ORIGINS)

# Database setup
def get_db_connection():
    """Create a database connection."""
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with the quotes table."""
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT,
            service_type TEXT NOT NULL,
            preferred_date TEXT,
            preferred_time TEXT,
            message TEXT NOT NULL,
            referral TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'new'
        )
    ''')
    conn.commit()
    conn.close()

def verify_recaptcha(token):
    """Verify Google reCAPTCHA token."""
    if not Config.RECAPTCHA_SECRET_KEY:
        # Skip verification if no key configured (development mode)
        return True

    try:
        response = requests.post(
            'https://www.google.com/recaptcha/api/siteverify',
            data={
                'secret': Config.RECAPTCHA_SECRET_KEY,
                'response': token
            }
        )
        result = response.json()
        return result.get('success', False)
    except Exception as e:
        print(f"reCAPTCHA verification error: {e}")
        return False

def send_email_notification(quote_data):
    """Send email notification for new quote request."""
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"New Quote Request - {quote_data['service_type']}"
        msg['From'] = Config.SMTP_USERNAME
        msg['To'] = Config.NOTIFICATION_EMAIL

        # Plain text version
        text_content = f"""
New Quote Request from Freestone Plumbing Website

Customer Information:
---------------------
Name: {quote_data['first_name']} {quote_data['last_name']}
Email: {quote_data['email']}
Phone: {quote_data['phone']}
Address: {quote_data.get('address', 'Not provided')}

Service Details:
----------------
Service Type: {quote_data['service_type']}
Preferred Date: {quote_data.get('preferred_date', 'No preference')}
Preferred Time: {quote_data.get('preferred_time', 'No preference')}

Description:
------------
{quote_data['message']}

Referral Source: {quote_data.get('referral', 'Not specified')}

---
Submitted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """

        # Prepare message for HTML (replace newlines with <br>)
        message_html = str(quote_data['message']).replace('\n', '<br>')

        # HTML version
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background-color: #2d5a4a; color: white; padding: 20px; text-align: center;">
                <h1 style="margin: 0;">New Quote Request</h1>
            </div>

            <div style="padding: 20px; background-color: #f5f5f0;">
                <h2 style="color: #2d5a4a; border-bottom: 2px solid #2d5a4a; padding-bottom: 10px;">
                    Customer Information
                </h2>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="padding: 8px 0; font-weight: bold; width: 140px;">Name:</td>
                        <td style="padding: 8px 0;">{quote_data['first_name']} {quote_data['last_name']}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Email:</td>
                        <td style="padding: 8px 0;"><a href="mailto:{quote_data['email']}">{quote_data['email']}</a></td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Phone:</td>
                        <td style="padding: 8px 0;"><a href="tel:{quote_data['phone']}">{quote_data['phone']}</a></td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Address:</td>
                        <td style="padding: 8px 0;">{quote_data.get('address') or 'Not provided'}</td>
                    </tr>
                </table>

                <h2 style="color: #2d5a4a; border-bottom: 2px solid #2d5a4a; padding-bottom: 10px; margin-top: 30px;">
                    Service Details
                </h2>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="padding: 8px 0; font-weight: bold; width: 140px;">Service Type:</td>
                        <td style="padding: 8px 0;"><strong style="color: #b85c38;">{quote_data['service_type']}</strong></td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Preferred Date:</td>
                        <td style="padding: 8px 0;">{quote_data.get('preferred_date') or 'No preference'}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Preferred Time:</td>
                        <td style="padding: 8px 0;">{quote_data.get('preferred_time') or 'No preference'}</td>
                    </tr>
                </table>

                <h2 style="color: #2d5a4a; border-bottom: 2px solid #2d5a4a; padding-bottom: 10px; margin-top: 30px;">
                    Description
                </h2>
                <div style="background-color: white; padding: 15px; border-radius: 5px; border-left: 4px solid #2d5a4a;">
                    {message_html}
                </div>

                <p style="margin-top: 20px; color: #666; font-size: 14px;">
                    <strong>Referral Source:</strong> {quote_data.get('referral') or 'Not specified'}
                </p>
            </div>

            <div style="background-color: #333; color: white; padding: 15px; text-align: center; font-size: 12px;">
                Submitted on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
            </div>
        </body>
        </html>
        """

        part1 = MIMEText(text_content, 'plain')
        part2 = MIMEText(html_content, 'html')
        msg.attach(part1)
        msg.attach(part2)

        # Send email via Gmail SMTP
        with smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT) as server:
            server.starttls()
            username = str(Config.SMTP_USERNAME)
            password = str(Config.SMTP_PASSWORD)
            server.login(username, password)
            server.send_message(msg)

        return True
    except Exception as e:
        import traceback
        print(f"Email sending error: {e}")
        traceback.print_exc()
        return False

def save_to_database(quote_data):
    """Save quote request to database."""
    try:
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO quotes (
                first_name, last_name, email, phone, address,
                service_type, preferred_date, preferred_time,
                message, referral
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            quote_data['first_name'],
            quote_data['last_name'],
            quote_data['email'],
            quote_data['phone'],
            quote_data.get('address'),
            quote_data['service_type'],
            quote_data.get('preferred_date'),
            quote_data.get('preferred_time'),
            quote_data['message'],
            quote_data.get('referral')
        ))
        conn.commit()
        quote_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
        conn.close()
        return quote_id
    except Exception as e:
        print(f"Database error: {e}")
        return None

@app.route('/api/quote', methods=['POST'])
def submit_quote():
    """Handle quote form submission."""
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['first_name', 'last_name', 'email', 'phone', 'service_type', 'message']
        missing_fields = [field for field in required_fields if not data.get(field)]

        if missing_fields:
            return jsonify({
                'success': False,
                'error': f"Missing required fields: {', '.join(missing_fields)}"
            }), 400

        # Verify reCAPTCHA
        recaptcha_token = data.get('recaptcha_token')
        if Config.RECAPTCHA_SECRET_KEY and not verify_recaptcha(recaptcha_token):
            return jsonify({
                'success': False,
                'error': 'reCAPTCHA verification failed. Please try again.'
            }), 400

        # Prepare quote data
        quote_data = {
            'first_name': data['first_name'].strip(),
            'last_name': data['last_name'].strip(),
            'email': data['email'].strip(),
            'phone': data['phone'].strip(),
            'address': data.get('address', '').strip() or None,
            'service_type': data['service_type'],
            'preferred_date': data.get('preferred_date') or None,
            'preferred_time': data.get('preferred_time') or None,
            'message': data['message'].strip(),
            'referral': data.get('referral') or None
        }

        # Save to database
        quote_id = save_to_database(quote_data)
        if not quote_id:
            return jsonify({
                'success': False,
                'error': 'Failed to save your request. Please try again.'
            }), 500

        # Send email notification
        email_sent = send_email_notification(quote_data)

        return jsonify({
            'success': True,
            'message': 'Thank you! Your quote request has been submitted. We will contact you within 24 hours.',
            'quote_id': quote_id,
            'email_sent': email_sent
        })

    except Exception as e:
        print(f"Error processing quote: {e}")
        return jsonify({
            'success': False,
            'error': 'An unexpected error occurred. Please try again later.'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

# Initialize database on startup
with app.app_context():
    init_db()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
