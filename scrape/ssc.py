import requests
from bs4 import BeautifulSoup
import csv
from urllib.parse import urljoin

BASE_URL = "https://ssc.gov.vn"
HEADERS = {"User-Agent": "Mozilla/5.0"}

results = []

for page in range(1, 130):
    print(f"Đang tải trang {page} ...")
    url = f"{BASE_URL}/webcenter/portal/ubck/pages_r/m/tintc-skin/thanhtra-gimst?selectedPage={page}&docType=TinBai&mucHienThi=104"
    try:
        res = requests.get(url)
        res.raise_for_status()
    except Exception as e:
        print(f"Lỗi tải trang {page}: {e}")
        continue

    soup = BeautifulSoup(res.text, "html.parser")

    items = soup.find_all("div", class_="ct-content-item")
    if not items:
        print(f"Không có bài nào trong trang {page}")
        break

    for item in items:
        a_tag = item.find("a", class_="two-line")
        if not a_tag:
            continue
        href = a_tag.get("href")
        full_url = urljoin(BASE_URL, href)

        date_tag = item.find("span", class_="time")
        date = date_tag.get_text(strip=True) if date_tag else ""

        try:
            art = requests.get(full_url)
            art.raise_for_status()
            art_soup = BeautifulSoup(art.text, "html.parser")
            content_div = art_soup.find("div", id="new-content")
            description = content_div.get_text(separator="\n", strip=True) if content_div else ""
        except Exception as e:
            print(f"Lỗi tải bài {full_url}: {e}")
            description = ""

        results.append([date, full_url, description])

with open("ssc_thanhtra.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["date", "url", "description"])
    writer.writerows(results)

print(f"Đã lưu {len(results)} bài viết vào ssc_thanhtra_2.csv")
