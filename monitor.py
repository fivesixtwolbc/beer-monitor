import os  # <--- ADD THIS AT THE VERY TOP
import requests
import smtplib
from email.message import EmailMessage

# --- CONFIGURATION ---
URL = "https://www.taphunter.com/location/bottlecraft-long-beach/6023723264114688"
TARGET_PRODUCT = "Pliny the Younger"

EMAIL_ADDRESS = "gabrcruz90@gmail.com"
# THIS LINE IS DIFFERENT NOW: It grabs the password from the Cloud Environment
EMAIL_PASSWORD = os.environ.get('EMAIL_PASS') 
NOTIFY_EMAIL = "gabrcruz90@gmail.com"

# --- THE REST OF THE CODE ---
# (Note: Remove the 'while True' and 'time.sleep' parts! 
# GitHub handles the timing for you.)
