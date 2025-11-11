import requests
from bs4 import BeautifulSoup
from time import sleep
import csv

BASE_URL = "https://financien.belgium.be"
START_PAGE = 0
END_PAGE = 1

all_articles = []

for page in range(START_PAGE, END_PAGE + 1):
    print(f"Processing page {page}...")
    url = f"{BASE_URL}/nl/Actueel/overview?page={page}"
    resp = requests.get(url)
    if resp.status_code != 200:
        print(f"Failed to fetch page {page}")
        continue

    soup = BeautifulSoup(resp.text, "html.parser")
    
    article_links = [a["href"] for a in soup.select("h3.views-field-title a")]
    print(f"Found {len(article_links)} articles on page {page}")
    
    for href in article_links:
        full_url = href if href.startswith("http") else BASE_URL + href
        resp_article = requests.get(full_url)
        if resp_article.status_code != 200:
            print(f"Failed to fetch article {full_url}")
            continue
        
        soup_article = BeautifulSoup(resp_article.text, "html.parser")
        
        time_tag = soup_article.find("time")
        date = time_tag.get_text(strip=True) if time_tag else ""
        
        body_div = soup_article.find("div", class_="field-name-body")
        description = body_div.get_text(strip=True) if body_div else ""
         
        all_articles.append({
            "date": date,
            "full_url": full_url,
            "description": description
        })
        
        sleep(2)  
    
    sleep(2)  

with open("fof_articles.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["date", "full_url", "description"])
    writer.writeheader()
    writer.writerows(all_articles)

print(f"Total articles collected: {len(all_articles)}")
