# Freestone Plumbing - Backend Setup and Deployment Guide

This is the Flask backend for the Freestone Plumbing website. It receives quote
requests from the contact form, stores them in a SQLite database, sends an email
notification for each one, and checks Google reCAPTCHA to block spam.

## Features

- Receives quote requests from the contact form (`frontend/contact.html`)
- Stores submissions in a SQLite database
- Sends email notifications through Gmail SMTP
- Google reCAPTCHA v2 spam protection
- CORS support so the frontend can call the API
- Health check endpoint

## Project Layout

```
frontend/        Static website (HTML, CSS, JS). This is the web root.
  contact.html   Quote form. Holds the public reCAPTCHA site key.
  script.js      Sends the form to the backend. Holds API_URL.
backend/         Flask API (this folder)
  app.py         Application (WSGI entry point: app:app)
  config.py      Settings, including ALLOWED_ORIGINS for CORS
  .env.example   Template for environment variables
  requirements.txt
```

## Prerequisites

For local development:
- Python 3.8 or higher
- A Gmail account with 2-Step Verification on (for sending notifications)
- Google reCAPTCHA v2 keys

For production:
- A domain name
- Web hosting that can run a Python (WSGI) application
- Access to the domain's DNS settings
- A Gmail account with an App Password
- Google reCAPTCHA v2 keys with the production domain added

---

# Local Setup

All commands below are run from the `backend/` folder unless stated otherwise.

### 1. Create a Virtual Environment and Install Dependencies

```bash
cd backend
python -m venv venv
```

Activate it:

```bash
# Windows (PowerShell)
venv\Scripts\Activate.ps1

# macOS / Linux
source venv/bin/activate
```

Install the packages:

```bash
pip install -r requirements.txt
```

### 2. Create the Environment File

Copy the template and fill in your values:

```bash
cp .env.example .env
```

`.env` settings:

```
SECRET_KEY=generate-a-random-secret-key
FLASK_DEBUG=False

DATABASE_PATH=quotes.db

SMTP_USERNAME=your-gmail@gmail.com
SMTP_PASSWORD=your-16-character-app-password

NOTIFICATION_EMAIL=where-quote-emails-should-go@example.com

BUSINESS_UTC_OFFSET_HOURS=-7
BUSINESS_TZ_LABEL=PT

RECAPTCHA_SECRET_KEY=your-recaptcha-secret-key
```

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Flask secret key. The API does not use sessions yet, but set it to a random value anyway. To make one, run `python -c "import secrets; print(secrets.token_hex(32))"` |
| `FLASK_DEBUG` | Kept for future use. **Note:** `python app.py` currently always starts in debug mode, whatever this is set to. Never use `python app.py` in production. |
| `DATABASE_PATH` | Location of the SQLite file. A relative path such as `quotes.db` is relative to the folder the app is **started from**. In production, use an absolute path. |
| `SMTP_USERNAME` | The Gmail address that sends the notifications |
| `SMTP_PASSWORD` | Gmail **App Password**, not the normal account password (see step 3) |
| `NOTIFICATION_EMAIL` | The address that receives the quote request emails |
| `BUSINESS_UTC_OFFSET_HOURS` / `BUSINESS_TZ_LABEL` | Time zone for the submission times shown in emails (see below) |
| `RECAPTCHA_SECRET_KEY` | reCAPTCHA **secret** key (see step 4) |

The `.env` file holds only the reCAPTCHA **secret** key. The public **site** key
goes directly in `frontend/contact.html`. It is safe to make public, and the
widget will not appear without it. If you change keys, update both places.

**Time zone:** emails use a fixed UTC offset with no daylight saving time.
British Columbia stopped changing its clocks in 2026 and now stays on UTC−7 all
year ("Pacific Time"), so use `-7` / `PT`. The database stores times in UTC and
converts them only when showing them, so the emails are correct whatever time
zone the server uses.

> **Important:** if `RECAPTCHA_SECRET_KEY` is empty, the backend **skips**
> reCAPTCHA checks without warning. That is fine for local testing. In
> production it must always be set.

### 3. Set Up a Gmail App Password

Gmail SMTP needs an App Password. Your normal Gmail password will not work, and
Google has fully removed "Less secure app access".

1. Turn on **2-Step Verification** for the Gmail account at
   [Google Account > Security](https://myaccount.google.com/security).
2. Open [App passwords](https://myaccount.google.com/apppasswords). You can also
   search "App passwords" in the Google Account search bar.
3. Type a name, for example `Freestone Website`, and click **Create**.
4. Copy the 16-character password into `.env` as `SMTP_PASSWORD`. You can leave
   the spaces out.

Notes:
- If the Gmail account's main password is changed, its App Passwords are
  revoked. You will need to create a new one.

### 4. Set Up Google reCAPTCHA

1. Go to the [reCAPTCHA Admin Console](https://www.google.com/recaptcha/admin).
2. Click **+** to create a new site, or open the existing site's settings.
3. Choose **reCAPTCHA v2** > **"I'm not a robot" Checkbox**.
4. Add your domains, for example `localhost`, `freestoneplumbing.com` and
   `www.freestoneplumbing.com`.
5. Copy the **Secret Key** into `.env` as `RECAPTCHA_SECRET_KEY`.
6. Copy the **Site Key** into the `data-sitekey` attribute in `frontend/contact.html`:
   ```html
   <div class="g-recaptcha" data-sitekey="YOUR_SITE_KEY_HERE"></div>
   ```

### 5. Run the Backend

```bash
python app.py
```

The API starts at `http://localhost:5000`. To check it, open
`http://localhost:5000/api/health`.

### 6. Serve the Frontend

Serve the frontend over HTTP. Opening `contact.html` directly as a file
(`file://`) breaks both CORS and reCAPTCHA. Use one of these options:

- **VS Code Live Server:** the workspace is already set to serve `frontend/` on
  `http://localhost:5500`.
- **Python:** from the `frontend/` folder, run `python -m http.server 5500`, then
  open `http://localhost:5500/contact.html`.

Use `localhost`, not `127.0.0.1`, unless you have also added `127.0.0.1` to the
reCAPTCHA domains. The backend already accepts requests from `localhost` and
`127.0.0.1` on ports 5500 and 3000 (see `ALLOWED_ORIGINS` in `config.py`).

---

# Production Deployment

The website is not ready for production until all of these are configured:

- Domain name
- Web hosting
- DNS records
- Flask backend running under a production WSGI server
- Environment variables
- Gmail SMTP
- Google reCAPTCHA (production domain added)
- Frontend `API_URL`
- CORS
- HTTPS/SSL
- Production testing

## 1. Purchase the Domain

The client should buy and own the website domain, for example
`freestoneplumbing.com`. Register it with an account that the client or business
controls.

Keep the following details available:

- Domain registrar login
- Domain name
- DNS management access
- Renewal information

## 2. Choose Web Hosting

The backend needs hosting that can run a Python WSGI application. Two common
options:

- **cPanel hosting with "Setup Python App"** (see Option A)
- **A VPS** such as DigitalOcean or Linode (see Option B)

Other managed hosts that support Flask also work. Follow their instructions for
starting a WSGI app. The entry point is `app:app` in the `backend/` folder.

## 3. Production Environment Variables

Set the same variables as in local setup, with production values. You can do
this in one of two ways:

- Use the hosting provider's environment variable settings, **or**
- Create a `backend/.env` file directly on the server. The app finds it
  automatically.

Never commit `.env` to Git. It is already listed in `.gitignore`.

Production requirements:
- `RECAPTCHA_SECRET_KEY` **must** be set. If it is empty, spam protection is off.
- `DATABASE_PATH` should be an **absolute** path to a location that:
  - persists across deployments,
  - is outside the public web root, and
  - can be written to by the user the app runs as. SQLite also needs write access
    to the **folder** that holds the file.

  Example: `/home/freestone/data/quotes.db`.

## 4. Update the Frontend and CORS

**Frontend API URL:** in `frontend/script.js`, change `API_URL` to the production
API address. Example for the VPS setup in Option B:

```javascript
const API_URL = 'https://freestoneplumbing.com/api/quote';
```

**CORS:** in `backend/config.py`, uncomment or add the production domains in
`ALLOWED_ORIGINS`:

```python
ALLOWED_ORIGINS = [
    'https://freestoneplumbing.com',
    'https://www.freestoneplumbing.com',
    # ...the localhost entries can stay for local development
]
```

Include **both** the www and non-www addresses. To the browser they are
different origins. CORS applies whenever the page and the API are on different
origins, for example a page on `www.` calling an API on the bare domain, or an
API on a subdomain such as `api.freestoneplumbing.com`.

## Option A: cPanel ("Setup Python App")

1. Upload the project. Put the contents of `frontend/` in the domain's document
   root (usually `public_html/`). Put `backend/` **outside** `public_html`, for
   example `/home/USER/freestone-backend`.
2. In cPanel, open **Setup Python App** and click **Create Application**.
3. Python version: 3.8 or higher.
4. **Application root:** the backend folder, for example `freestone-backend`.
5. **Application URL:** a subdomain works best, for example
   `api.freestoneplumbing.com`. Create the subdomain first under **Domains**.
6. **Application startup file:** `app.py`
7. **Application Entry point:** `app`
8. Click **Create**. Then, in the **Configuration files** box, enter
   `requirements.txt` and click **Run Pip Install**.
9. Add the environment variables in the app's **Environment variables** section,
   or upload a `.env` file to the backend folder.
10. Click **Restart**. Do this again after every code or setting change.
11. Set `API_URL` in `frontend/script.js` to
    `https://api.freestoneplumbing.com/api/quote`. Make sure both site addresses
    are in `ALLOWED_ORIGINS`.

cPanel runs the app with its own server (Passenger), so you do not need Gunicorn
on cPanel.

## Option B: VPS (Nginx + Gunicorn)

On this setup, Nginx serves `frontend/` and forwards `/api/` to Gunicorn. The
page and the API share one domain.

1. SSH into the server and install Python 3, `python3-venv`, Nginx and Git.
2. Clone the repository and install the dependencies:
   ```bash
   git clone YOUR_REPOSITORY_URL /srv/freestone
   cd /srv/freestone/backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Create `/srv/freestone/backend/.env` with the production values (see section 3).
4. Test Gunicorn by hand from the `backend/` folder:
   ```bash
   gunicorn -w 2 -b 127.0.0.1:5000 app:app
   ```
   Bind to `127.0.0.1`, not `0.0.0.0`, so the only public access is through Nginx.
5. Keep it running with systemd. Create `/etc/systemd/system/freestone.service`:
   ```ini
   [Unit]
   Description=Freestone Plumbing backend
   After=network.target

   [Service]
   User=www-data
   WorkingDirectory=/srv/freestone/backend
   ExecStart=/srv/freestone/backend/venv/bin/gunicorn -w 2 -b 127.0.0.1:5000 app:app
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```
   Then run:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now freestone
   ```
   Make sure the `User` can write to the database location.
6. Configure Nginx, for example in `/etc/nginx/sites-available/freestone`:
   ```nginx
   server {
       listen 80;
       server_name freestoneplumbing.com www.freestoneplumbing.com;

       root /srv/freestone/frontend;
       index index.html;

       location /api/ {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```
   Enable the site and reload Nginx:
   ```bash
   sudo ln -s /etc/nginx/sites-available/freestone /etc/nginx/sites-enabled/
   sudo nginx -t && sudo systemctl reload nginx
   ```
7. Turn on HTTPS with Let's Encrypt. This also sets up the HTTP to HTTPS redirect:
   ```bash
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d freestoneplumbing.com -d www.freestoneplumbing.com
   ```
8. Set `API_URL` in `frontend/script.js` to
   `https://freestoneplumbing.com/api/quote`.

After a code update, run `git pull`, then `sudo systemctl restart freestone`.

## 5. Connect the Domain to the Hosting

The hosting provider will give you the DNS details. Depending on the provider,
you will do one of the following:

- Change the domain's **nameservers** to the hosting provider's nameservers, or
- Add DNS records yourself: an `A` record for `@` pointing to the server's IP
  address, plus an `A` record for `www` or a `CNAME` record pointing `www` to the
  root domain. On cPanel with an `api.` subdomain, add a record for `api` as well.

DNS changes can take a few hours to spread. Request the SSL certificate only
after the domain points to the server.

## Final Production Checklist

### Domain
- [ ] Domain has been purchased and is owned by the client
- [ ] DNS records are configured
- [ ] `https://freestoneplumbing.com` works
- [ ] `https://www.freestoneplumbing.com` works

### Hosting
- [ ] Python app is set up and dependencies are installed
- [ ] Production environment variables are set, including `RECAPTCHA_SECRET_KEY`
- [ ] App runs under Gunicorn or cPanel/Passenger, **not** `python app.py`
- [ ] App restarts automatically after a server reboot
- [ ] `DATABASE_PATH` is an absolute, persistent, writable location outside the web root

### HTTPS
- [ ] SSL certificate is active for every hostname in use (root, www, api)
- [ ] HTTP redirects to HTTPS
- [ ] No mixed-content errors in the browser (`API_URL` uses `https://`)

### Quote Form
- [ ] `https://YOUR-API-HOST/api/health` returns `"status": "healthy"`
- [ ] Quote form loads and the reCAPTCHA checkbox appears
- [ ] Required fields are validated
- [ ] A test submission succeeds
- [ ] The quote is saved to the database
- [ ] The notification email arrives at `NOTIFICATION_EMAIL` with the correct time

### Frontend / Backend
- [ ] `API_URL` in `frontend/script.js` points to the production API
- [ ] `ALLOWED_ORIGINS` includes the production domains (www and non-www)
- [ ] Browser console shows no API or CORS errors
- [ ] Site works on mobile and desktop

---

## API Endpoints

### POST /api/quote

Submits a quote request. Required fields: `first_name`, `last_name`, `email`,
`phone`, `service_type`, `message`.

**Request body:**
```json
{
  "first_name": "John",
  "last_name": "Smith",
  "email": "john@example.com",
  "phone": "(604) 555-1234",
  "address": "123 Main St, Vancouver, BC",
  "service_type": "repair",
  "preferred_date": "2027-01-15",
  "preferred_time": "morning",
  "message": "Leaky faucet in kitchen",
  "referral": "google",
  "recaptcha_token": "..."
}
```

**Success response (200):**
```json
{
  "success": true,
  "message": "Thank you! Your quote request has been submitted. We will contact you within 24 hours.",
  "quote_id": 1,
  "email_sent": true
}
```

`email_sent` is `false` if the quote was saved but the email could not be sent.
The submission still counts as a success.

**Error response (400 or 500):**
```json
{
  "success": false,
  "error": "Missing required fields: phone"
}
```

### GET /api/health

Checks that the backend is running.

```json
{
  "status": "healthy",
  "timestamp": "2026-12-10T14:30:00.123456"
}
```

## Database

The SQLite database is created automatically at `DATABASE_PATH` when the app
first starts. Database files are listed in `.gitignore`, so they are never
committed. Back up the production file regularly.

To view submissions with the `sqlite3` command-line tool, if it is installed:

```bash
sqlite3 /path/to/quotes.db "SELECT id, created_at, first_name, last_name, service_type, status FROM quotes;"
```

`created_at` is stored in UTC.

If `sqlite3` is not installed, use Python instead:

```bash
python -c "import sqlite3; [print(tuple(r)) for r in sqlite3.connect('/path/to/quotes.db').execute('SELECT * FROM quotes')]"
```

## Troubleshooting

The backend prints errors to its log:
- **cPanel:** the app's log file, or the `stderr.log` in the app folder
- **systemd:** run `journalctl -u freestone -f`

### Email not sending (`"email_sent": false`)
- Make sure `SMTP_PASSWORD` is an **App Password**, not the account password
- Make sure 2-Step Verification is still on and the App Password has not been
  revoked (changing the account password revokes it)
- Make sure `SMTP_USERNAME` and `NOTIFICATION_EMAIL` are set
- Some hosts block outgoing SMTP on port 587. Ask the hosting provider whether it
  is allowed.

### reCAPTCHA failing
- Make sure the site key (`contact.html`) and the secret key (`.env`) come from
  the **same** reCAPTCHA site
- Make sure the domain you are using is listed in the reCAPTCHA admin console
- For local testing, add `localhost` and browse to `http://localhost:...`

### CORS errors
- Add the frontend's exact origin to `ALLOWED_ORIGINS` in `config.py`, then
  restart the app
- The protocol (`http` vs `https`), the `www` prefix and the port must all match
  exactly
- Check the browser developer console for the exact CORS error

### Site works on HTTP but not HTTPS
- Make sure the SSL certificate is installed for every hostname (root, www, api)
- Make sure DNS points to the correct server
- Make sure `API_URL` uses `https://`. Without it, the browser blocks the request
  as mixed content.

### Quote form does not submit
- `/api/health` responds from the production URL
- `API_URL` in `frontend/script.js` is correct
- CORS is configured for the page's origin
- reCAPTCHA includes the production domain
- Production environment variables are present
- The database file **and its folder** can be written to by the app's user
- The application log shows no errors
