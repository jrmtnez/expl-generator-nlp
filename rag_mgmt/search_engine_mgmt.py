import re
from urllib.parse import urlparse
from ddgs import DDGS
from ddgs.exceptions import RatelimitException, TimeoutException


def search_text(query, backend="duckduckgo"):
    if backend is None:
        backend = "duckduckgo"
    results = DDGS().text(query, region="us-en", safesearch="off", timelimit="y", max_results=25, backend=backend)
    return results


def search_news(query):
    results = DDGS().news(query, region="wt-wt", safesearch="off", timelimit="y", max_results=25)
    return results


def get_base_url(full_url):

    url_appearances = re.findall(r"(http|https)://", full_url)
    if len(url_appearances) == 2:
        url_list = full_url.split(f"{url_appearances[1]}://")
        full_url = f"{url_appearances[1]}://" + url_list[-1]

    base_url = urlparse(full_url).netloc

    if base_url[:4] == "www.":
        base_url = base_url[4:]

    return base_url

def get_rate_limit_exception():
    return RatelimitException


def get_timeout_exception():
    return TimeoutException
