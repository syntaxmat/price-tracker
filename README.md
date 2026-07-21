# Multi-Site PC Hardware Price Tracker & Discord Bot

An automated Python tool that monitors computer component prices across multiple major retailers (Canada Computers, Amazon, Newegg) and features a fully interactive Discord Bot interface for real-time mobile management.

---

## Features

- **Multi-Site Scraping Engine:** Leverages `cloudscraper` and `BeautifulSoup4` to securely bypass advanced enterprise firewalls (like Cloudflare and Akamai) to retrieve accurate product pricing data.
- **Interactive Discord Bot:** Manage your tracking dashboard on the go from your phone using dedicated chat commands:
  - `!add "Item Name" [URL] [TargetPrice]` - Adds a new hardware component.
  - `!remove "Item Name"` - Safely deletes an item from your tracking scope.
  - `!list` - Displays a clean overview of your current hardware watchlist.
- **Dynamic Configuration Storage:** Separates data from code by processing configurations within an external `parts.json` structure, allowing immediate, runtime-safe modifications.
- **Crash-Proof Logic:** Built defensively with custom exception handling and pre-check lookups to insulate the background automation loop from unexpected network time-outs or malformed JSON payloads.
- **Background Automation:** Runs autonomously every day entirely behind the scenes via Windows Task Scheduler, sending styled alerts to a designated Discord webhook channel when a budget condition is satisfied.

---

## Built With

- **Python 3.14**
- **Cloudscraper** (Cloudflare Bypassing Library)
- **BeautifulSoup4** (HTML Parsing Engine)
- **Discord.py** (Discord Bot Gateway Architecture)
- **Python-Dotenv** (Environment Variable Security)

---

## Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com
cd pc-parts-price-tracker
```

### 2. Configure Environment Sandbox
Initialize a virtual environment and install all necessary dependencies:
```bash
python -m venv .venv
source .venv/Scripts/activate  # On Windows use: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Establish Private Credentials File
Create a `.env` file in the root directory of your project folder. **Never share this file online or upload it to Git.** Add your own webhook and bot token here:
```text
DISCORD_WEBHOOK_URL=https://discord.com
DISCORD_BOT_TOKEN=your_secret_application_bot_token
```

### 4. Create local database
Rename the template file `parts.example.json` to `parts.json`. The application will automatically read this file and populate it dynamically as you issue Discord commands.

---

## Running the Ecosystem

### For Live Bot Tracking Interactions:
To turn on your Discord bot listener, launch the controller file:
```bash
python bot.py
```

### For Background Task Scheduling (Windows):
1. Open **Windows Task Scheduler** and choose **Create Basic Task**.
2. Set the trigger to **Daily** 
3. Set the action to **Start a Program**.
4. Point the **Program/script** directory to your sandboxed launcher file: `...\pc-parts-price-tracker\.venv\Scripts\python.exe`
5. In the **Add arguments** box, type: `main.py`
6. Set the **Start in** configuration box directly to your root folder path.

The script will now wake up quietly every day, evaluate prices, issue alerts, and terminate automatically to maintain computer resource management.

---

## Security Practices

This repository utilizes a rigorous `.gitignore` structure. The private execution tokens inside `.env` and the massive sandboxed files within `.venv/` are systematically hidden from the staging index to maintain standard production-grade repository transparency.