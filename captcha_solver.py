# src/captcha_solver.py
import base64
import time
import requests
from bs4 import BeautifulSoup

class TwoCaptchaSolver:
    """
    Minimal 2Captcha integration for common workflows. In this, we can:
      - submit image from HTML if a <img id="captcha"> exists
      - submit recaptcha by extracting data-sitekey (site dependent)
    """

    IN_URL = "http://2captcha.com/in.php"
    RES_URL = "http://2captcha.com/res.php"

    def __init__(self, api_key: str):
        self.key = api_key or ""
        self.session = requests.Session()

    def _post_in(self, data, files=None):
        data.update({"key": self.key, "json": 1})
        r = self.session.post(self.IN_URL, data=data, files=files, timeout=30).json()
        if r.get("status") == 1:
            return r["request"]
        raise RuntimeError(f"2Captcha in.php error: {r}")

    def _get_result(self, captcha_id, retries=20, wait=5):
        params = {"key": self.key, "action": "get", "id": captcha_id, "json": 1}
        for _ in range(retries):
            r = self.session.get(self.RES_URL, params=params, timeout=30).json()
            if r.get("status") == 1:
                return r["request"]
            if r.get("request") == "CAPCHA_NOT_READY":
                time.sleep(wait)
                continue
            raise RuntimeError(f"2Captcha res.php error: {r}")
        raise TimeoutError("Captcha solution timed out")

    def submit_image(self, b64_image: str):
        data = {"method": "base64"}
        files = {"body": b64_image}
        return self._post_in(data, files=None)  # some flows prefer files; simplified here

    def submit_recaptcha(self, sitekey: str, pageurl: str):
        data = {"method": "userrecaptcha", "googlekey": sitekey, "pageurl": pageurl}
        return self._post_in(data)

    def retrieve(self, captcha_id):
        return self._get_result(captcha_id)

    def attempt_solve_from_html(self, html: str, page_url: str):
        """
        Trying to find a simple image captcha or recaptcha sitekey and request solver.
        Returns the solution string or None.
        to be noted: this is a helper i.e integrating token back into site requires site-specific code.
        """
        if not self.key:
            raise RuntimeError("No 2Captcha API key configured")

        soup = BeautifulSoup(html, "lxml")

        # 1) Find recaptcha sitekey
        g = soup.find(attrs={"data-sitekey": True})
        if g:
            sitekey = g["data-sitekey"]
            cid = self.submit_recaptcha(sitekey, page_url)
            return self.retrieve(cid)

        # 2) Find image-based captcha (example: <img id="captcha-img" src="...">)
        img = soup.find("img", id="captcha-img")
        if img and img.get("src"):
            src = img["src"]
            # if src is data:image/... base64, extract and send
            if src.startswith("data:image"):
                b64 = src.split(",", 1)[1]
                cid = self.submit_image(b64)
                return self.retrieve(cid)
            else:
                # remote image: download and base64 encode
                r = requests.get(src, timeout=15)
                b64 = base64.b64encode(r.content).decode("utf8")
                cid = self.submit_image(b64)
                return self.retrieve(cid)

        # nothing found
        return None
