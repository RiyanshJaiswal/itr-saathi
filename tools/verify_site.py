#!/usr/bin/env python3
from urllib.request import Request, urlopen
from urllib.error import URLError
import time
base = "https://riyanshjaiswal.github.io/itr-saathi/"
checks = {
    "": ["ITR Saathi", "Apna tax, apne haath", "Riyansh Jaiswal"],
    "support.html": ["Support", "simran.shivhare16@gmail.com"],
    "privacy.html": ["Privacy Policy", "12 months", "Riyansh Jaiswal"],
    "terms.html": ["Terms of Service", "completely free", "Riyansh Jaiswal"],
    "assets/site.css": ["@media(max-width:700px)", ".grid"],
}
for path, phrases in checks.items():
    url = base + path
    for attempt in range(8):
        try:
            with urlopen(Request(url, headers={"User-Agent":"ITR-Saathi-public-check/1.0"}), timeout=15) as response:
                status = response.status
                body = response.read().decode("utf-8")
                final = response.url
            assert status == 200 and final.startswith(base), (status, final)
            assert all(phrase in body for phrase in phrases), [p for p in phrases if p not in body]
            print(f"PASS {url} HTTP {status}, content and redirect checked")
            break
        except (URLError, AssertionError) as exc:
            if attempt == 7:
                raise
            print(f"Waiting for {url}: {exc}")
            time.sleep(10)
