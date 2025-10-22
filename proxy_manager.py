# src/proxy_manager.py
import time
import random
import threading
from collections import defaultdict
import requests


class ProxyInfo:
    def __init__(self, proxy_url):
        self.proxy = proxy_url
        self.last_checked = None
        self.successes = 0
        self.failures = 0
        self.latency = None

    @property
    def score(self):
        # lower is better
        return (self.failures + 1) - (self.successes * 0.5) + (self.latency or 0)


class ProxyManager:
    def __init__(self, proxies, test_url="https://httpbin.org/ip", timeout=8, blacklist_threshold=3):
        self.lock = threading.Lock()
        self.proxies = {p: ProxyInfo(p) for p in proxies if p}
        self.test_url = test_url
        self.timeout = timeout
        self.blacklist_threshold = blacklist_threshold
        self.blacklisted = set()

    def validate_proxy(self, proxy):
        proxies = {"http": proxy, "https": proxy}
        t0 = time.time()
        try:
            r = requests.get(self.test_url, proxies=proxies, timeout=self.timeout)
            latency = time.time() - t0
            if r.ok:
                return True, latency
        except Exception:
            return False, None
        return False, None

    def refresh_health(self, sample_size=5):
        #Sample-check some proxies
        items = list(self.proxies.items())
        random.shuffle(items)
        for proxy, info in items[:sample_size]:
            ok, latency = self.validate_proxy(proxy)
            info.last_checked = time.time()
            info.latency = latency if latency else info.latency
            if ok:
                info.successes += 1
                if proxy in self.blacklisted:
                    self.blacklisted.discard(proxy)
            else:
                info.failures += 1
                if info.failures >= self.blacklist_threshold:
                    self.blacklisted.add(proxy)

    def get_proxy(self):
        with self.lock:
            candidates = [p for p in self.proxies.keys() if p not in self.blacklisted]
            if not candidates:
                # no proxies available: return None to signal direct connection
                return None
            scored = sorted(candidates, key=lambda p: self.proxies[p].score)
            top_n = max(1, min(10, len(scored)))
            choice = random.choice(scored[:top_n])
            return choice

    def mark_success(self, proxy, latency=None):
        if not proxy:
            return
        info = self.proxies.get(proxy)
        if not info:
            return
        info.successes += 1
        if latency:
            info.latency = latency
        if proxy in self.blacklisted and info.failures < self.blacklist_threshold:
            self.blacklisted.discard(proxy)

    def mark_failure(self, proxy):
        if not proxy:
            return
        info = self.proxies.get(proxy)
        if not info:
            return
        info.failures += 1
        if info.failures >= self.blacklist_threshold:
            self.blacklisted.add(proxy)
