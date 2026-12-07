# Freestone Plumbing - Backend Setup and Deployment Guide

This is the Flask backend for the Freestone Plumbing website. It handles quote request form submissions, stores submissions in a SQLite database, sends email notifications, and provides Google reCAPTCHA spam protection. 

## Features

- Receives quote requests from the contact form
- Stores submissions in SQLite database
- Sends email notifications via Gmail SMTP
- Google reCAPTCHA v2 spam protection
- CORS support for frontend integration
- Health check endpoint

## Prerequisites

For local development:
- Python 3.8 or higher
- A Gmail account (for sending notifications)
- Google reCAPTCHA v2 keys

For production:
- A domain name
- Web hosting that supports Python/Flask
- Access to the hosting provider's DNS settings
- Gmail account with an App Password
- Google reCAPTCHA v2 production keys 

## Setup Instructions

### 1. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Create Environment File

Copy the example environment file and fill in your values:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```
SECRET_KEY=your-secret-key-here-change-this
FLASK_DEBUG=False

DATABASE_PATH=quotes.db

SMTP_USERNAME=gmail@gmail.com
SMTP_PASSWORD=your-gmail-app-password

NOTIFICATION_EMAIL=owner-email@example.com

BUSINESS_TIMEZONE=America/Vancouver

RECAPTCHA_SECRET_KEY=your-recaptcha-secret-key
```

### 3. Set Up Gmail App Password

Gmail requires an "App Password" for SMTP access:

1. Go to your [Google Account](https://myaccount.google.com/)
2. Navigate to **Security** > **2-Step Verification** (enable if not already)
3. Scroll down to **App passwords**
4. Create a new app password for "Mail"
5. Copy the 16-character password to your `.env` file as `SMTP_PASSWORD`

### 4. Set Up Google reCAPTCHA

1. Go to the [reCAPTCHA Admin Console](https://www.google.com/recaptcha/admin)
2. Click the **+** button to create a new site
3. Choose **reCAPTCHA v2** > **"I'm not a robot" Checkbox**
4. Add your domains (e.g., `localhost`, `freestoneplumbing.com`)
5. Copy the **Site Key** and **Secret Key** to your `.env` file
6. Update the `data-sitekey` attribute in `contact.html`:
   ```html
   <div class="g-recaptcha" data-sitekey="YOUR_SITE_KEY_HERE"></div>
   ```

### 5. Run the Development Server

```bash
python app.py
```

The server will start at `http://localhost:5000`

### 6. Update Frontend API URL

In `script.js`, update the `API_URL` variable for production:

```javascript
const API_URL = 'https://your-domain.com/api/quote';
```

If the frontend and backend are hosted on different domains, the backend's CORS configuration must allow the frontend domain.

# Production Deployment

The website is not production-ready until the following components have been configured:

- Domain name
- Web hosting
- DNS records
- Flask backend
- Environment variables
- Gmail SMTP
- Google reCAPTCHA
- CORS
- HTTPS/SSL
- Production testing

## Purchase the Domain
The client should purchase and own the website domain.
For example:

freestoneplumbing.com

The domain should be registered using an account controlled by the client/business.
After purchasing the domain, keep the following information available:

- Domain registrar login
- Domain name
- DNS management access
- Renewal information

## Choose Web Hosting
The Flask backend requires hosting that can run a Python application. 
Possible hosting options include:

- cPanel hosting with Python support
- A VPS such as DigitalOcean, Linode, or similar
- Another managed hosting provider that supports Flask/Python

## Upload/Deploy the Website
The production deployment should contain the website files and Flask backend.

If using Git, clone the repository on the server:

```bash
git clone YOUR_REPOSITORY_URL
cd YOUR_PROJECT_DIRECTORY
``` 

Create a Python virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```
Install the required packages:

```bash
pip install -r requirements.txt
```

Do not upload or commit the local .env file to Git.

Instead, configure the production environment variables through the hosting provider.

## Run Flask using a Production Server
The Flask development server should not be used for production.

Use a production WSGI server such as Gunicorn:

gunicorn -w 4 -b 0.0.0.0:5000 app:app

The hosting environment may provide its own method for starting the application. If so, use the hosting provider's recommended configuration.

For VPS hosting, Gunicorn is commonly placed behind Nginx.

## Connect Domain to the Hosting Provider
After purchasing the domain and setting up hosting, the domain must be connected to the hosting server.

The hosting provider will provide the required DNS information.

Depending on the hosting provider, this may involve either:

- Changing the domain's nameservers to the hosting provider's nameservers, or
- Adding DNS records manually.

## Final Production Checklist
Before considering the website fully deployed, verify each item below. 
### Domain

- Domain has been purchased
- Domain is owned by the client
- DNS records are configured
- freestoneplumbing.com works
- www.freestoneplumbing.com works

### Hosting

- Python/Flask hosting is configured
- Dependencies are installed
- Production environment variables are configured
- FLASK_DEBUG=False
- Production WSGI server is running
- SQLite database has persistent storage

### HTTPS

- SSL certificate is active
- Website loads using HTTPS
- HTTP redirects to HTTPS
- Both www and non-www versions are tested
- No mixed-content browser errors occur

### Quote Form

- Quote form loads correctly
- Required fields are validated
- reCAPTCHA works
- Quote submission succeeds
- Quote is saved to the database
- Email notification is received
- Error handling works

### Frontend / Backend

- Production API URL is configured
- CORS allows the production frontend
- Browser console shows no API/CORS errors
- Website works on mobile
- Website works on desktop

## API Endpoints

### POST /api/quote

Submit a quote request.

**Request Body:**
```json
{
  "first_name": "John",
  "last_name": "Smith",
  "email": "john@example.com",
  "phone": "(555) 123-4567",
  "address": "123 Main St, Santa Fe, NM",
  "service_type": "repair",
  "preferred_date": "2025-01-15",
  "preferred_time": "morning",
  "message": "Leaky faucet in kitchen",
  "referral": "google",
  "recaptcha_token": "..."
}
```

**Success Response:**
```json
{
  "success": true,
  "message": "Thank you! Your quote request has been submitted.",
  "quote_id": 1,
  "email_sent": true
}
```

### GET /api/health

Health check endpoint used to verify that the backend is running.

## Deployment on Traditional Web Hosting

### Option A: Using cPanel with Python

1. Log in to cPanel
2. Find **Setup Python App** or **Python Selector**
3. Create a new Python application (3.8+)
4. Set the application root to the `backend` folder
5. Set the application startup file to `app.py`
6. Install dependencies via the cPanel interface
7. Create and configure your `.env` file

### Option B: Using a VPS (DigitalOcean, Linode, etc.)

1. SSH into your server
2. Install Python 3 and pip
3. Clone your repository
4. Set up a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
5. Configure your `.env` file
6. Use Gunicorn as the production server:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```
7. Set up Nginx as a reverse proxy
8. Use systemd or supervisor to keep the app running

### CORS Configuration

For production, update the `ALLOWED_ORIGINS` in `config.py`:

```python
ALLOWED_ORIGINS = [
    'https://freestoneplumbing.com',
    'https://www.freestoneplumbing.com',
]
```

## Database

The SQLite database (`quotes.db`) is created automatically on first run. To view submissions:

```bash
sqlite3 quotes.db
sqlite> SELECT * FROM quotes;
```

## Troubleshooting

### Email not sending
- Verify Gmail App Password is correct
- Check that 2-Step Verification is enabled
- Ensure "Less secure app access" is not being used (use App Password instead)

### reCAPTCHA failing
- Verify both site key and secret key are correct
- Check that your domain is registered in reCAPTCHA admin
- For localhost testing, add `localhost` to allowed domains

### CORS errors
- Add your frontend domain to `ALLOWED_ORIGINS` in `config.py`
- Ensure the protocol matches (http vs https)
- Verify the www and non-www versions are configured correctly.
- Check the browser developer console for the exact CORS error.

### Website Works on HTTP but Not HTTPS
- Verify the SSL certificate is installed.
- Verify the domain is pointing to the correct hosting server.
- Verify HTTPS is enabled for both the root and www domain.
- Check for mixed-content errors.
- Make sure the frontend API URL uses https://.

### Quote Form Does Not Submit
Check the following:
- The Flask application is running.
- /api/quote is accessible.
- API_URL in script.js points to the correct production API.
- CORS is configured correctly.
- reCAPTCHA is configured for the production domain.
- The production environment variables are present.
- The database is writable.
- The application logs do not show errors.
