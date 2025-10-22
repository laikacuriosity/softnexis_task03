Softnexis Internship Task 03- A Web Scraper with Proxy Rotation

Overview
This project is a robust Python-based web scraper designed to bypass geo-restrictions and anti-bot mechanisms by intelligently rotating proxies, randomizing headers and handling CAPTCHAs. It can automatically fallback to direct requests if all proxies fail, ensuring high reliability for scraping static and optionally dynamic content.

Features:
1. Proxy Management
  i. Supports HTTP/HTTPS proxies
  ii. Rotates proxies automatically on failures (403, 429, 503)
  iii. Blacklists dead or blocked proxies
    
2. Request Handling
   i. Randomized User-Agent and headers to mimic real browsers.
  ii. Handles cookies and sessions.
  iii. Exponential backoff and retry logic

3. CAPTCHA Integration
  i. Detects CAPTCHAs in HTML responses
  ii. Optional integration with 2Captcha/Anti-Captcha services

4. Data Extraction
  * Parses HTML content using BeautifulSoup
  * Outputs structured data to JSON

5. Resilience
  i. Automatic proxy failover
  ii. Optional fallback to direct connection if all proxies fail
  iii. Human-like pauses between requests to avoid detection

Folder Structure:

web_scrapper/
│
├─ src/
│  ├─ main.py           # Main entry point
│  ├─ requester.py      # HTTP request handler with proxy rotation
│  ├─ proxy_manager.py  # Proxy management system
│  ├─ utils.py          # Utility functions (headers, backoff, delays, CAPTCHA detection)
│
├─ config/
│  ├─ config.json       # Configuration file (proxy list, captcha API key, settings)
│  └─ proxies.txt       # List of HTTP/HTTPS proxies
│
├─ output/
│  └─ scraped_data.json    # Scraped output
│
└─ README.md            # Project documentation

Installation:

1. Clone the repository

git clone https://github.com/yourusername/web_scrapper.git
cd web_scrapper

2. Install dependencies

pip install -r requirements.txt

3. Add proxies
  Populate `config/proxies.txt` with working HTTP/HTTPS proxies (one per line).
  Example:
  http://123.45.67.89:8080
  https://98.76.54.32:3128

4. Optional: Add CAPTCHA API key:
   Update `config/config.json`:

json
{
  "captcha_api_key": "YOUR_2CAPTCHA_KEY",
  "use_playwright": false
}


Usage:

Run the scraper:
python src/main.py

Expected output:

HTTP status: 200, meta: {'proxy': None, 'headers': {...}, 'attempt': 1}
Saved to output/scraped_data.json


1. `proxy` : Shows which proxy (or `None` if direct fallback) was used.
2. `attempt` : Number of retry attempts.
3. Scraped data is saved in `output/scraped_data.json`.

Configuration:
1. `max_retries` : Number of retry attempts per request
2. `timeout` : Request timeout in seconds
3. `use_playwright` : Enable JS rendering for dynamic pages
4. `captcha_solver` : Optional CAPTCHA solving service integration



Notes:
while there are many free proxies but they may be unreliable; a small paid proxy pool is recommended for production.
For dynamic sites (JavaScript-heavy),the developer can enable Playwright for proper rendering.

