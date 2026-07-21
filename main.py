from bs4 import BeautifulSoup
import cloudscraper
import requests
import json
import os
from sys import exit
from dotenv import load_dotenv

# 1. Get the exact folder path where main.py is currently sitting
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 2. Build the absolute path to your local hidden .env file
ENV_PATH = os.path.join(BASE_DIR, ".env")

# 3. Explicitly tell load_dotenv exactly where to look for your keys
load_dotenv(ENV_PATH)

DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

# SAFETY GUARD
if DISCORD_WEBHOOK_URL is None:
    print("⚠️ CRITICAL WARNING: DISCORD_WEBHOOK_URL is returning None!")
    print(f"Make sure your .env file exists inside: {BASE_DIR}")

def load_tracked_parts():
    # Check if the json file exists to prevent a crash if it gets deleted
    if not os.path.exists("parts.json"):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(base_dir, "parts.json")
        print("Error: 'parts.json' file not found! Creating an empty one.")
        with open("parts.json", "w") as f:
            json.dump({}, f)
        return {}

    # Open and safely read the external JSON data structure
    with open("parts.json", "r", encoding="utf-8") as f:
        return json.load(f)

def send_discord_alert(part_name, price, url):
    # Discord expects a specific payload format called a JSON dictionary
    payload = {
        "content": f"🚨 **PC PARTS ALERT!** 🚨\n**{part_name}** has dropped to **${price}**!\nBuy it here: {url}"
    }

    # Transmit to Discord server
    try:
        requests.post(DISCORD_WEBHOOK_URL, json=payload)

    except Exception as err:
        print(f"Failed to send Discord alert: {err}")

def fetch_price(url):
    # Scraper session that automatically bypasses Cloudflare/Akamai
    print("[1/4] Initializing cloudscraper session...")
    scraper = cloudscraper.create_scraper()
    try:
        print(f"[2/4] Sending web request to URL... (Timeout set to 15s)")
        response = scraper.get(url, timeout=15)
        # Check if the page successfully loaded (Status 200)
        print(f"[3/4] Response received! Status Code: {response.status_code}")
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')

            print("[4/4] Searching HTML for the price element...")
            #Changing the search parameters depending on the website
                # --- Canada Computers ---
            if "canadacomputers" in url.lower():
                price_element = soup.find("span", {"itemprop": "price"})
                if price_element:
                    price_text = price_element.text.strip()
                    clean_price = price_text.replace("$", "").replace(",", "").strip()
                    return float(clean_price)

                # --- Amazon ---
            elif "amazon" in url.lower():
                price_whole = soup.find("span", {"class": "a-price-whole"})
                # Note: Amazon separates fractional cents into 'a-price-fraction
                price_fraction = soup.find("span", {"class": "a-price-fraction"})
                if price_whole and price_fraction:
                    price_dollars = price_whole.text.replace(",", "").strip()
                    price_cents = price_fraction.text.strip()
                    return float(price_dollars) + (float(price_cents) / 100)

                # --- Newegg ---
            elif "newegg" in url.lower():
                # Check for either a div or li element containing the price
                price_header = soup.find("div", {"class": "price-current"}) or soup.find("li",{"class": "price-current"})
                if price_header:
                    strong_tag = price_header.find("strong")
                    sup_tag = price_header.find("sup")
                    if strong_tag and sup_tag:
                        price_dollars = strong_tag.text.replace(",", "").strip()
                        price_cents = sup_tag.text.strip()

                        if price_dollars:
                            return float(price_dollars) + (float(price_cents))
            else:
                print('Unsupported website type. Please use Canada Computers, Amazon or Newegg url\'s instead.')

            if price_element:
                price_text = price_element.text.strip()
                clean_price = price_text.replace("$", "").replace(",", "").strip()
                return float(clean_price)
        else:
            print(f"⚠️ Server returned status code: {response.status_code}")

    except Exception as e:
        print(f"Error reading page: {e}")

    # FALLBACK: If any of the steps above failed, explicitly return None
    return None

def monitor_prices():
    print("--- Starting PC Parts Price Check ---")

    price_tracker = load_tracked_parts()

    if not price_tracker:
        print("⚠️ No items found in parts.json to track.")
        return

    # Loop through each component in our tracker dictionary
    for part_name, details in price_tracker.items():

        if "url" not in details or "target_price" not in details:
            print(f"⚠️ Skipping '{part_name}': Missing 'url' or 'target_price' key in JSON configuration file!")
            continue  # Safely skip this item and move to the next one

        current = fetch_price(details["url"])
        target = details["target_price"]

        if current is None:
            print(f"⚠️ Warning: Could not retrieve a live price for {part_name}. Skipping math.\n")
            continue  # Safely jump to the next item in the dictionary

        print(f"Checking {part_name}... Current: ${current} | Target: ${target}")

        # The core alert logic
        if current <= target:
            print(f" ALERT! {part_name} is on sale for ${current}!")
            print(f"Buy it here: {details['url']}\n")
            send_discord_alert(part_name, current, details["url"])
        else:
            print("No discount yet.\n")

monitor_prices()
exit(0)