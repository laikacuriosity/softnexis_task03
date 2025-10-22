# src/utils.py
import json
import random
import time
from fake_useragent import UserAgent
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ua = UserAgent()

def load_config():
    cfg_path = BASE_DIR / "config" / "config.json"
    if cfg_path.exists():
        return json.loads(cfg_path.read_text(encoding="utf8"))
    return {}

def random_user_agent():
    try:
        return ua.random
    except Exception:
        fallback = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/117.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Safari/605.1.15"
        ]
        return random.choice(fallback)

def make_headers():
    return {
        "User-Agent": random_user_agent(),
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Referer": "https://google.com",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1"
    }

def human_pause(min_s=2.0, max_s=5.0):
    time.sleep(random.uniform(min_s, max_s))

def backoff_decorator(max_attempts=4, wait_multiplier=1.5):
    return retry(
        reraise=True,
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=wait_multiplier, max=60),
        retry=retry_if_exception_type(Exception)
    )

def contains_captcha(html: str) -> bool:
    if not html:
        return False
    text = html.lower()
    if "g-recaptcha" in text or "recaptcha" in text or "hcaptcha" in text:
        return True
    if "are you a human" in text or "please verify" in text or "please complete the security check" in text:
        return True
    return False
