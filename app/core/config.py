import os
from dotenv import load_dotenv

load_dotenv()

MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_DB = os.getenv("MYSQL_DB", "shopping_mall")

# SMTP settings for Outlook
OUTLOOK_EMAIL    = os.getenv("OUTLOOK_EMAIL")
OUTLOOK_PASSWORD = os.getenv("OUTLOOK_PASSWORD")
OUTLOOK_HOST     = os.getenv("OUTLOOK_HOST", "smtp.office365.com")
OUTLOOK_PORT     = int(os.getenv("OUTLOOK_PORT", 587))