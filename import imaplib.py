import imaplib
import email
import os
from email.header import decode_header

EMAIL = "olleeoli@gmail.com"
PASSWORD = 'pimtyb-biwqo7-buzWyw'
IMAP_SERVER = 'imap.gmail.com'
SAVE_FOLDER = 'email_bodies'

# Setup Save Folder
os.makedirs(SAVE_FOLDER, exist_ok=True)

# Connect to Email Server
mail = imaplib.IMAP4_SSL(IMAP_SERVER)
mail.login(EMAIL, PASSWORD)
mail.select("inbox")