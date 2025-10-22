# src/main.py
import json
import os
from pathlib import Path

from proxy_manager import ProxyManager
from requester import Requester
from parser import parse_product_list
from captcha_solver import TwoCaptchaSolver
from utils import load_config

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

def main():
    cfg = load_config()
    proxies_file = BASE_DIR / "config" / "proxies.txt"
    proxies = []
    if proxies_file.exists():
        with proxies_file.open() as f:
            proxies = [l.strip() for l in f if l.strip() and not l.startswith("#")]

    pm = ProxyManager(proxies,
                      test_url=cfg.get("test_url"),
                      blacklist_threshold=cfg.get("blacklist_threshold", 3))
    # initial health checking (non-blocking in small runs)
    pm.refresh_health(sample_size=min(10, max(1, len(proxies))))

    solver = TwoCaptchaSolver(api_key=cfg.get("two_captcha_api_key"))
    requester = Requester(pm, captcha_solver=solver, timeout=cfg.get("request_timeout", 15),
                          max_retries=cfg.get("max_retries", 4), backoff_base=cfg.get("backoff_base", 1.5))

    # Example target: httpbin's HTML demonstration or any sample page
    target = "https://httpbin.org/html"

    try:
        status, html, meta = requester.fetch(target)
        print(f"HTTP status: {status}, meta: {meta}")
        data = parse_product_list(html)  # example parser; returns [] for non-matching pages
        out_path = OUTPUT_DIR / "scraped_data.json"
        with out_path.open("w", encoding="utf8") as f:
            json.dump({"url": target, "meta": meta, "data": data}, f, indent=2, ensure_ascii=False)
        print(f"Saved to {out_path}")
    except Exception as e:
        print("Error during scraping:", e)

if __name__ == "__main__":
    main()
