import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import urllib3
import csv
import time

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://www.fsc.gov.tw/en/"

def scrape_fsc_articles(num_pages=5):
    results = []

    for page in range(1, num_pages + 1):
        print(f"Đang tải trang {page} ...")
        page_url = f"{BASE_URL}home.jsp?id=95&parentpath=0,2&page={page}"

        try:
            res = requests.get(page_url, verify=False, timeout=10)
            res.raise_for_status()
        except requests.RequestException as e:
            print(f"Lỗi tải trang {page}: {e}")
            continue

        soup = BeautifulSoup(res.text, "html.parser")
        items = soup.select("div.newslist li")

        if not items:
            print(f"Không có bài nào ở trang {page}, dừng lại.")
            break

        for item in items:
            date_tag = item.select_one("span.date")
            link_tag = item.select_one("a")

            if not link_tag:
                continue

            date = date_tag.text.strip() if date_tag else ""
            href = link_tag.get("href")
            full_url = urljoin(BASE_URL, href)

            try:
                art_res = requests.get(full_url, verify=False, timeout=10)
                art_res.raise_for_status()
                art_soup = BeautifulSoup(art_res.text, "html.parser")
                content_div = art_soup.find("div", class_="main-a_03")
                description = content_div.get_text(separator="\n", strip=True) if content_div else ""
            except Exception as e:
                print(f"Lỗi tải bài {full_url}: {e}")
                description = ""

            results.append([date, full_url, description])
            time.sleep(0.5)  

    return results


if __name__ == "__main__":
    articles = scrape_fsc_articles(num_pages=60)

    with open("fsc_articles.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "full_url", "description"])
        writer.writerows(articles)

    print(f"\nĐã lưu {len(articles)} bài viết vào fsc_articles.csv")
