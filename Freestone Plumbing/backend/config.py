"""
Configuration settings for Freestone Plumbing Backend
Uses environment variables for sensitive data
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration class."""

    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY')
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

    # Database settings
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'quotes.db')

    # CORS settings - allowed origins for the frontend
    # Add your production domain here
    ALLOWED_ORIGINS = [
        'http://localhost:5500',      # VS Code Live Server
        'http://127.0.0.1:5500',
        'http://localhost:3000',
        'http://127.0.0.1:3000',
        # Add your production domain below:
        # 'https://freestoneplumbing.com',
        # 'https://www.freestoneplumbing.com',
    ]

    # Email settings (Gmail SMTP)
    SMTP_SERVER = 'smtp.gmail.com'
    SMTP_PORT = 587
    SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')  # Your Gmail address
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')  # Gmail App Password

    # Notification email - where quote requests are sent
    NOTIFICATION_EMAIL = os.getenv('NOTIFICATION_EMAIL')

    # Google reCAPTCHA settings
    RECAPTCHA_SITE_KEY = os.getenv('RECAPTCHA_SITE_KEY', '')
    RECAPTCHA_SECRET_KEY = os.getenv('RECAPTCHA_SECRET_KEY', '')
