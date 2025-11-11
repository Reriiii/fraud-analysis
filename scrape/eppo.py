import requests
from bs4 import BeautifulSoup
import time

BASE_URL = "https://www.eppo.europa.eu"
LIST_URL = BASE_URL + "/en/media/news?page={}"
RESULTS = []
PAGES = 76

for page in range(1, PAGES + 1):
    print(f"Đang xử lý trang {page}...")
    resp = requests.get(LIST_URL.format(page), headers={'User-Agent': 'Mozilla/5.0'})
    if resp.status_code != 200:
        print(f"Lỗi tải trang {page}: {resp.status_code}")
        continue

    soup = BeautifulSoup(resp.text, "html.parser")

    articles = soup.find_all("article", class_="ecl-content-item")

    links = []
    for article in articles:
        a = article.find("a", href=True)
        if a:
            full_url = BASE_URL + a["href"]
            links.append(full_url)

    for url in links:
        try:
            r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
            if r.status_code != 200:
                print(f"Lỗi tải {url}")
                continue

            s = BeautifulSoup(r.text, "html.parser")

            date_tag = s.find("time")
            date = date_tag.get_text(strip=True) if date_tag else None

            content_div = s.find("div", class_="ecl ecl-u-mt-m ecl-u-mb-m")
            description = content_div.get_text(separator=" ", strip=True) if content_div else None

            RESULTS.append({
                "date": date,
                "full_url": url,
                "description": description
            })

            print(f"{date}: {url}")
            time.sleep(2) 

        except Exception as e:
            print(f"Lỗi xử lý {url}: {e}")

    time.sleep(2)  

import csv
with open("eppo_news.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["date", "full_url", "description"])
    writer.writeheader()
    writer.writerows(RESULTS)

print(f"Tổng số bài viết: {len(RESULTS)}")
