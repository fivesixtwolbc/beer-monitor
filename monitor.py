import os
import requests
import smtplib
from email.message import EmailMessage
import datetime

# --- CONFIGURATION ---
# The List of URLs to check
URLS = [
    "https://www.taphunter.com/location/bottlecraft-long-beach/6023723264114688",
    "https://www.taphunter.com/location/bottlecraft-long-beach/6023723264114688", 
    "https://www.taphunter.com/location/haven-craft-kitchen-bar/11806904",
    "https://www.taphunter.com/location/tustin-brewing-company/49586801",
    "https://fathersoffice.com/menus/santa-monica/",
    "https://untappd.com/v/hollingsheads-delicatessen/2091",
    "http://www.verdugobar.com/",
    "https://greencheekbeer.com/costa-mesa",
    "https://www.taphunter.com/location/bottlecraft-long-beach/6023723264114688#tab_tap"
]

TARGET_PRODUCT = "Pliny the Younger"
# TARGET_PRODUCT = "Pliny" # Uncomment this to TEST if it finds 'Pliny the Elder'

EMAIL_ADDRESS = "gabrcruz90@gmail.com"
EMAIL_PASSWORD = os.environ.get('EMAIL_PASS')
NOTIFY_EMAIL = "gabrcruz90@gmail.com, abemo22@gmail.com, ben.a.loff@gmail.com, jamesv2613@yahoo.com, scb_design@hotmail.com, drewzapp@gmail.com"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def check_beer():
    print(f"[{datetime.datetime.now()}] Starting multi-site check...")
    
    found_any = False
    
    for url in URLS:
        try:
            print(f"Checking: {url}...")
            response = requests.get(url, headers=headers, timeout=10)
            page_text = response.text.lower()
            
            if TARGET_PRODUCT.lower() in page_text:
                print(f"!!! FOUND IT AT: {url} !!!")
                
                # --- THIS IS THE CUSTOM MESSAGE SECTION ---
                msg = EmailMessage()
                msg.set_content(f"Your friend Gabe thought you might like to know that {TARGET_PRODUCT} is now at:\n{url}\n\nGo get it before its gone.")
                msg['Subject'] = f'BEER FOUND: {TARGET_PRODUCT}!'
                msg['From'] = EMAIL_ADDRESS
                msg['To'] = NOTIFY_EMAIL

                with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                    smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                    smtp.send_message(msg)
                
                print(f"Email sent for {url}")
                found_any = True
        
        except Exception as e:
            print(f"Error checking {url}: {e}")

    if not found_any:
        print("Scanned all sites. No matches found.")

if __name__ == "__main__":
    check_beer()
