import os
import requests
import smtplib
from email.message import EmailMessage
import datetime

# --- CONFIGURATION ---
URL = "https://www.taphunter.com/location/bottlecraft-long-beach/6023723264114688"
TARGET_PRODUCT = "Pliny the Younger"

EMAIL_ADDRESS = "gabrcruz90@gmail.com"
# This looks for the "Secret" you created in GitHub Settings
EMAIL_PASSWORD = os.environ.get('EMAIL_PASS') 
NOTIFY_EMAIL = "gabrcruz90@gmail.com"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def check_beer():
    print(f"[{datetime.datetime.now()}] Cloud check starting...")
    
    try:
        response = requests.get(URL, headers=headers)
        # Convert to lowercase to be safe
        page_text = response.text.lower()
        target = TARGET_PRODUCT.lower()

        if target in page_text:
            print(f"!!! FOUND IT: {TARGET_PRODUCT} !!!")
            
            msg = EmailMessage()
            msg.set_content(f"CLOUD ALERT: {TARGET_PRODUCT} is on the menu!\n\nCheck here: {URL}")
            msg['Subject'] = f'BEER ALERT: {TARGET_PRODUCT} Found!'
            msg['From'] = EMAIL_ADDRESS
            msg['To'] = NOTIFY_EMAIL

            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                smtp.send_message(msg)
            print("Alert email sent.")
        else:
            print(f"No match for '{TARGET_PRODUCT}' at this time.")

    except Exception as e:
        print(f"Error during cloud check: {e}")

if __name__ == "__main__":
    check_beer()
