Softnexis Internship Task 03- A Web Scraper with Proxy Rotation<br>

Overview<br>
This project is a robust Python-based web scraper designed to bypass geo-restrictions and anti-bot mechanisms by intelligently rotating proxies, randomizing headers and handling CAPTCHAs. It can automatically fallback to direct requests if all proxies fail, ensuring high reliability for scraping static and optionally dynamic content.<br>

Features:<br>
1. Proxy Management<br>
  i. Supports HTTP/HTTPS proxies<br>
  ii. Rotates proxies automatically on failures (403, 429, 503)<br>
  iii. Blacklists dead or blocked proxies<br>
    
2. Request Handling<br>
   i. Randomized User-Agent and headers to mimic real browsers.<br>
  ii. Handles cookies and sessions.<br>
  iii. Exponential backoff and retry logic<br>

3. CAPTCHA Integration<br>
  i. Detects CAPTCHAs in HTML responses<br>
  ii. Optional integration with 2Captcha/Anti-Captcha services<br>

4. Data Extraction<br>
  * Parses HTML content using BeautifulSoup<br>
  * Outputs structured data to JSON<br>

5. Resilience<br>
  i. Automatic proxy failover<br>
  ii. Optional fallback to direct connection if all proxies fail<br>
  iii. Human-like pauses between requests to avoid detection<br>

Folder Structure:<br>

web_scrapper/<br>
│<br>
├─ src/<br>
│  ├─ main.py         # Main entry point<br>
│  ├─ requester.py      # HTTP request handler with proxy rotation<br>
│  ├─ proxy_manager.py  # Proxy management system<br>
│  ├─ utils.py          # Utility functions (headers, backoff, delays, CAPTCHA detection)<br>
│<br>
├─ config/<br>
│  ├─ config.json       # Configuration file (proxy list, captcha API key, settings)<br>
│  └─ proxies.txt       # List of HTTP/HTTPS proxies<br>
│<br>
├─ output/<br>
│  └─ scraped_data.json    # Scraped output<br>
│<br>
└─ README.md            # Project documentation<br>
<br>
Installation:<br>

1. Clone the repository<br>

git clone https://github.com/laikacuriosity/web_scrapper.git<br>
cd web_scrapper<br>

2. Install dependencies<br>

pip install -r requirements.txt<br>

3. Add proxies<br>
  Populate `config/proxies.txt` with working HTTP/HTTPS proxies (one per line).<br>
  Example:<br>
  http://123.45.67.89:8080<br>
  https://98.76.54.32:3128<br>

4. Optional: Add CAPTCHA API key:<br>
   Update `config/config.json`:<br>

json<br>
{<br>
  "captcha_api_key": "YOUR_2CAPTCHA_KEY",<br>
  "use_playwright": false<br>
}<br>
<br>

Usage:<br>

Run the scraper:<br>
python src/main.py<br>

Expected output:<br>

HTTP status: 200, meta: {'proxy': None, 'headers': {...}, 'attempt': 1}<br>
Saved to output/scraped_data.json<br>


1. `proxy` : Shows which proxy (or `None` if direct fallback) was used.<br>
2. `attempt` : Number of retry attempts.<br>
3. Scraped data is saved in `output/scraped_data.json`.<br>

Configuration:<br>
1. `max_retries` : Number of retry attempts per request<br>
2. `timeout` : Request timeout in seconds<br>
3. `use_playwright` : Enable JS rendering for dynamic pages<br>
4. `captcha_solver` : Optional CAPTCHA solving service integration<br>



Notes:<br>
while there are many free proxies but they may be unreliable; a small paid proxy pool is recommended for production.<br>
For dynamic sites (JavaScript-heavy),the developer can enable Playwright for proper rendering.<br>

