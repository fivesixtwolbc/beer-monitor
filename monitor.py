import os
import requests
import smtplib
from email.message import EmailMessage
import datetime
from bs4 import BeautifulSoup

# --- CONFIGURATION ---

TARGET_PRODUCT = "Pliny the Younger"

# --- URL LISTS ---

# GROUP 1: Standard Websites (TapHunter, Restaurant Sites, etc.)
# The bot will just search these pages for the text "Pliny the Younger"
STANDARD_URLS = [
    "https://www.taphunter.com/location/bottlecraft-long-beach/6023723264114688",
    "https://www.taphunter.com/location/haven-craft-kitchen-bar/11806904",
    "https://www.taphunter.com/location/tustin-brewing-company/49586801",
    "https://fathersoffice.com/menus/santa-monica/",
    "http://www.verdugobar.com/"
]

# GROUP 2: Untappd Pages (Smart Scraper)
# The bot will look specifically in the "Beer Menu" and "Recent Activity" sections
UNTAPPD_URLS = [
    # --- GREEN CHEEK LOCATIONS (Complete List) ---
    "https://untappd.com/v/green-cheek-beer-co-orange/6369852",
    "https://untappd.com/v/green-cheek-beer-co-costa-mesa/9741719",
    "https://untappd.com/v/green-cheek-beer-co-sunset-beach/11454613",
    "https://untappd.com/v/green-cheek-beer-co-oceanside/12521050",

    # --- OTHER HIGH PROBABILITY SPOTS ---
    "https://untappd.com/v/hollingsheads-delicatessen/2091",
    "https://untappd.com/v/obriens-pub/1352", 
    "https://untappd.com/v/the-cellar-bottle-shop-and-tasting-room/2140961",
    "https://untappd.com/v/native-son-santa-ana/1884559",
    "https://untappd.com/v/beachwood-brewing-and-distilling/4166665",
    "https://untappd.com/v/selmas-chicago-pizzeria-and-tap-room-rancho-santa-margarita/8788"
]

# Combine them for the loop
ALL_URLS = STANDARD_URLS + UNTAPPD_URLS

EMAIL_ADDRESS = "gabrcruz90@gmail.com"
EMAIL_PASSWORD = os.environ.get('EMAIL_PASS')
NOTIFY_EMAIL = "gabrcruz90@gmail.com, abemo22@gmail.com, ben.a.loff@gmail.com, jamesv2613@yahoo.com, scb_design@hotmail.com, drewzapp@gmail.com"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# --- FUNCTIONS ---

def send_email_alert(url):
    """Sends the email alert to the group"""
    try:
        msg = EmailMessage()
        msg.set_content(f"Your friend Gabe thought you might like to know that {TARGET_PRODUCT} is now at:\n{url}\n\nGo get it before its gone.")
        msg['Subject'] = f'BEER FOUND: {TARGET_PRODUCT}!'
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = NOTIFY_EMAIL

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)
        print(f"-> Email sent for {url}")
    except Exception as e:
        print(f"-> Failed to send email: {e}")

def check_untappd(url, html_text):
    """
    Smart scraping for Untappd. 
    It looks specifically inside the 'Beer List' and 'Recent Activity' sections 
    to avoid false positives (like 'Suggested Beers').
    """
    soup = BeautifulSoup(html_text, 'html.parser')
    
    # 1. Check the official Menu/Beer List
    # Untappd classes change, but 'beer-details' is common for menus
    menu_items = soup.find_all(class_="beer-details")
    for item in menu_items:
        if TARGET_PRODUCT.lower() in item.get_text().lower():
            print(f"   (Found in Menu at {url})")
            return True

    # 2. Check Recent Check-ins (The "Live Feed")
    # This detects if someone JUST drank it there, even if the menu isn't updated
    checkins = soup.find_all(class_="checkin")
    for checkin in checkins:
        # Look for the beer name inside the checkin
        beer_name_div = checkin.find(class_="beer")
        if beer_name_div and TARGET_PRODUCT.lower() in beer_name_div.get_text().lower():
            print(f"   (Found in Recent Activity at {url})")
            return True
                
    return False

def check_beer():
    print(f"[{datetime.datetime.now()}] Starting multi-site check...")
    
    found_any = False
    
    for url in ALL_URLS:
        try:
            print(f"Checking: {url}...")
            response = requests.get(url, headers=headers, timeout=10)
            
            is_present = False
            
            # ROUTER: Use smart scraper for Untappd, simple search for others
            if "untappd.com" in url:
                if check_untappd(url, response.text):
                    is_present = True
            else:
                # Fallback for standard websites (Father's Office, TapHunter)
                if TARGET_PRODUCT.lower() in response.text.lower():
                    is_present = True

            if is_present:
                print(f"!!! FOUND IT AT: {url} !!!")
                send_email_alert(url)
                found_any = True
                
        except Exception as e:
            print(f"Error checking {url}: {e}")

    if not found_any:
        print("Scanned all sites. No matches found.")

if __name__ == "__main__":
    check_beer()
