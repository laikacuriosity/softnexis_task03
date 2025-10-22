import time
import requests
import random
from utils import make_headers, human_pause, backoff_decorator, contains_captcha


class Requester:
    def __init__(self, proxy_manager, captcha_solver=None, timeout=15, max_retries=4, backoff_base=1.5):
        self.pm = proxy_manager
        self.solver = captcha_solver
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_base = backoff_base
        self.session = requests.Session()

    @backoff_decorator(max_attempts=4, wait_multiplier=1.5)
    def fetch(self, url, params=None, require_js=False):
        """
        Returns: (status_code, html_text, meta)
        meta data contains information like used_proxy, headers, error messages
        """
        last_error = None

        for attempt in range(self.max_retries):
            proxy = self.pm.get_proxy()
            proxies = {"http": proxy, "https": proxy} if proxy else None
            headers = make_headers()
            meta = {"proxy": proxy, "headers": headers, "attempt": attempt + 1}

            try:
                t0 = time.time()
                resp = self.session.get(url, params=params, headers=headers, proxies=proxies, timeout=self.timeout)
                latency = time.time() - t0

                #  Success case
                if resp.status_code == 200:
                    self.pm.mark_success(proxy, latency=latency)
                    html = resp.text

                    # CAPTCHA detection
                    if contains_captcha(html) and self.solver:
                        try:
                            solved = self.solver.attempt_solve_from_html(html, url)
                            meta["captcha_solved"] = bool(solved)
                        except Exception as e:
                            meta["captcha_error"] = str(e)

                    human_pause(0.5, 1.5)
                    return resp.status_code, html, meta

                # Handling common blocking errors
                elif resp.status_code in [403, 429, 503]:
                    self.pm.mark_failure(proxy)
                    meta["error"] = f"Blocked or unavailable (HTTP {resp.status_code})"
                    print(f"⚠️ Proxy {proxy} failed with HTTP {resp.status_code}. Rotating...")
                    # rotate to a new proxy immediately
                    self.pm.remove_proxy(proxy)
                    last_error = RuntimeError(f"HTTP {resp.status_code}")
                    time.sleep(random.uniform(1, 3))
                    continue

                else:
                    # Other non-200 responses
                    self.pm.mark_failure(proxy)
                    meta["error"] = f"Unexpected HTTP {resp.status_code}"
                    raise RuntimeError(f"HTTP {resp.status_code}")

            except requests.exceptions.RequestException as e:
                # Network or proxy failure
                self.pm.mark_failure(proxy)
                meta["error"] = f"Request failed: {str(e)}"
                print(f"⚠️ Proxy {proxy} failed ({e}). Trying next proxy...")
                last_error = e
                self.pm.remove_proxy(proxy)
                time.sleep(random.uniform(1, 2))
                continue

            except Exception as e:
                # Catch-all for unexpected errors
                self.pm.mark_failure(proxy)
                meta["error"] = f"Unexpected error: {str(e)}"
                print(f"Unexpected error with proxy {proxy}: {e}")
                last_error = e
                self.pm.remove_proxy(proxy)
                continue

        # Optional: Fallback to direct connection (no proxy)
        print("All proxies failed. Trying direct connection...")
        try:
            resp = self.session.get(url, params=params, headers=make_headers(), timeout=self.timeout)
            if resp.status_code == 200:
                return resp.status_code, resp.text, {"proxy": None, "headers": make_headers(), "fallback": True}
            else:
                raise RuntimeError(f"HTTP {resp.status_code} from direct connection")
        except Exception as e:
            raise RuntimeError(f"All retries and proxies failed for {url}: {last_error or e}")
