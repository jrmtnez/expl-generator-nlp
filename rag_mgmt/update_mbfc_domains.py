import requests
import time
import re
import sys
import json
from bs4 import BeautifulSoup
from random_header import get_random_header
from os.path import join, exists
sys.path.append('.')
from pipeline.config import CREDIBILITY_DATA_PATH, CRED_SCORE_MBFC_SITES_DATA_FILE_NAME

URLS = [
        {"url": "https://mediabiasfactcheck.com/center/", "credibility": 1},
        {"url": "https://mediabiasfactcheck.com/pro-science/", "credibility": 1},
        {"url": "https://mediabiasfactcheck.com/right-center/", "credibility": 0.5},
        {"url": "https://mediabiasfactcheck.com/leftcenter/", "credibility": 0.5},
        {"url": "https://mediabiasfactcheck.com/right/", "credibility": -0.5},
        {"url": "https://mediabiasfactcheck.com/left/", "credibility": -0.5},
        {"url": "https://mediabiasfactcheck.com/conspiracy/", "credibility": -1},
        {"url": "https://mediabiasfactcheck.com/fake-news/", "credibility": -1},
        {"url": "https://mediabiasfactcheck.com/satire/", "credibility": -1}
        ]

def process_hreftext(href_text):
    result = re.search(r"\((.*?)\)", href_text)
    if result:
        target_url = result.group(1)
    else:
        target_url = href.text            

    target_url = target_url.lower()

    url_pattern = re.compile(r"^(?:www\.)?[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/[^\s]*)?$")
    if not url_pattern.match(target_url):                
        target_url = target_url.split(" – ")
        if len(target_url) == 2:
            target_url = target_url[1].strip()                                            
            if not url_pattern.match(target_url):
                target_url = None
        else:
            target_url = None
    return target_url


if __name__ == '__main__':

    sites_dict = {}

    for url in URLS:        
        print(url["url"])        
        header = get_random_header()
        req = requests.get(url["url"], headers=header)
        html_source = req.text
        soup = BeautifulSoup(html_source, "lxml")

        target_url = None

        if url["url"] != "https://mediabiasfactcheck.com/satire/":
        
            mbfc_table = soup.find("table", {"id": "mbfc-table"})
            rows = mbfc_table.find_all("tr")
            for row in rows:
                href = row.find("a")                
                target_url = process_hreftext(href.text)
                if target_url is not None:
                    sites_dict[target_url] = url["credibility"]
        else:
            body = soup.find("article")
            rows = body.find_all("p")
            for row in rows:
                href = row.find("a")                
                if href is not None:
                    target_url = process_hreftext(href.text)
                    if target_url is not None:
                        sites_dict[target_url] = url["credibility"]

        time.sleep(5)

    with open(join(CREDIBILITY_DATA_PATH, CRED_SCORE_MBFC_SITES_DATA_FILE_NAME), "w", encoding="utf-8") as write_file:
        json.dump(sites_dict, write_file, indent=4, separators=(",", ": "))



