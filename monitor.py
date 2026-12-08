import os
import json
import requests
import smtplib
from email.message import EmailMessage
import datetime
from bs4 import BeautifulSoup

# --- CONFIGURATION ---
TARGET_PRODUCT = "Pliny the Younger"

# --- URL LISTS (Name + URL pairs for clean UI display) ---
STANDARD_SPOTS = [
    {"name": "Bottlecraft Long Beach", "url": "https://www.taphunter.com/location/bottlecraft-long-beach/6023723264114688"},
    {"name": "Haven Craft Kitchen & Bar", "url": "https://www.taphunter.com/location/haven-craft-kitchen-bar/11806904"},
    {"name": "Tustin Brewing Company", "url": "https://www.taphunter.com/location/tustin-brewing-company/49586801"},
    {"name": "Father's Office (Santa Monica)", "url": "https://fathersoffice.com/menus/santa-monica/"},
    {"name": "Verdugo Bar", "url": "http://www.verdugobar.com/"},
    {"name": "The Hermosillo", "url": "https://www.beermenus.com/places/10887-the-hermosillo"},
    {"name": "Tony's Darts Away", "url": "https://www.tonysda.com/beer"},
    {"name": "Surly Goat (WeHo)", "url": "https://www.surlygoat.com/west-hollywood.html"},
    {"name": "Surly Goat (Encino)", "url": "https://www.surlygoat.com/encino.html"},
    {"name": "Select Beer Store", "url": "http://www.selectbeerstore.com/drafts"},
    {"name": "Green Cheek (Costa Mesa Direct)", "url": "https://greencheekbeer.com/costa-mesa"}
]

UNTAPPD_SPOTS = [
    {"name": "Green Cheek (Orange)", "url": "https://untappd.com/v/green-cheek-beer-co-orange/6369852"},
    {"name": "Green Cheek (Costa Mesa)", "url": "https://untappd.com/v/green-cheek-beer-co-costa-mesa/9741719"},
    {"name": "Green Cheek (Sunset Beach)", "url": "https://untappd.com/v/green-cheek-beer-co-sunset-beach/11454613"},
    {"name": "Green Cheek (Oceanside)", "url": "https://untappd.com/v/green-cheek-beer-co-oceanside/12521050"},
    {"name": "Hollingshead's Delicatessen", "url": "https://untappd.com/v/hollingsheads-delicatessen/2091"},
    {"name": "O'Brien's Pub", "url": "https://untappd.com/v/obriens-pub/1352"},
    {"name": "The Cellar Bottle Shop", "url": "https://untappd.com/v/the-cellar-bottle-shop-and-tasting-room/2140961"},
    {"name": "Native Son (Santa Ana)", "url": "https://untappd.com/v/native-son-santa-ana/1884559"},
    {"name": "Beachwood Brewing", "url": "https://untappd.com/v/beachwood-brewing-and-distilling/4166665"},
    {"name": "Selma's Chicago Pizzeria", "url": "https://untappd.com/v/selmas-chicago-pizzeria-and-tap-room-rancho-santa-margarita/8788"}
]

ALL_SPOTS = STANDARD_SPOTS + UNTAPPD_SPOTS

# --- EMAIL & AUTHENTICATION (Pulled from GitHub Secrets) ---
EMAIL_ADDRESS = os.environ.get('EMAIL_USER')
EMAIL_PASSWORD = os.environ.get('EMAIL_PASS')
NOTIFY_EMAIL = os.environ.get('NOTIFY_EMAIL')

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def send_email_alert(url):
    if not all([EMAIL_ADDRESS, EMAIL_PASSWORD, NOTIFY_EMAIL]):
        print("-> Missing email secrets; skipping email alert.")
        return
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
    soup = BeautifulSoup(html_text, 'html.parser')
    for item in soup.find_all(class_="beer-details"):
        if TARGET_PRODUCT.lower() in item.get_text().lower():
            return True
    for checkin in soup.find_all(class_="checkin"):
        beer_name_div = checkin.find(class_="beer")
        if beer_name_div and TARGET_PRODUCT.lower() in beer_name_div.get_text().lower():
            return True
    return False

def check_standard_page(html_text):
    soup = BeautifulSoup(html_text, 'html.parser')
    for tag in soup(["script", "style"]):
        tag.decompose()
    return TARGET_PRODUCT.lower() in soup.get_text(" ", strip=True).lower()

def check_beer():
    now_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    print(f"[{now_utc}] Starting multi-site check across {len(ALL_SPOTS)} locations...")
    
    results = []
    found_any = False
    
    for spot in ALL_SPOTS:
        name = spot["name"]
        url = spot["url"]
        is_present = False
        status = "clear"
        
        try:
            print(f"Checking: {name}...")
            response = requests.get(url, headers=headers, timeout=10)
            if "untappd.com" in url:
                is_present = check_untappd(url, response.text)
            else:
                is_present = check_standard_page(response.text)

            if is_present:
                print(f"!!! FOUND IT AT: {name} ({url}) !!!")
                send_email_alert(url)
                found_any = True
                status = "found"
        except Exception as e:
            print(f"Error checking {name}: {e}")
            status = "error"
            
        results.append({
            "name": name,
            "url": url,
            "found": is_present,
            "status": status
        })

    payload = {
        "target": TARGET_PRODUCT,
        "last_checked_utc": now_utc,
        "found_count": sum(1 for r in results if r["found"]),
        "locations": results
    }
    with open("status.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if not found_any:
        print("Scanned all sites. No matches found.")

if __name__ == "__main__":
    check_beer()
