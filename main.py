import sys, requests
from crawl import normalize_url, extract_page_data, get_urls_from_html
from urllib.parse import urlparse

def get_html(url):
    try:
        request_link = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})

        if request_link.status_code > 400:
            return f"Error: {request_link.raise_for_status()}"
        content_type = request_link.headers.get("Content-Type", "")
        if "text/html" not in content_type:
            return f"Expected HTML, got {content_type}"

        return request_link.text
    except Exception as e:
        return f"Something terrible happened: {e}"

def crawl_page(base_url, current_url=None, page_data=None):
    print(f"Crawling: {current_url}")
    if page_data is None:
        page_data = {}
    if current_url is None:
        current_url = base_url

    base_url_obj = urlparse(base_url)
    current_url_obj = urlparse(current_url)
    if current_url_obj.netloc != base_url_obj.netloc:
        return page_data

    if normalize_url(current_url) in page_data:
        return page_data

    html = get_html(current_url)
    if html is None:
        return page_data

    print(html)
    page_data[normalize_url(current_url)] = extract_page_data(html, current_url)

    for url in get_urls_from_html(html, current_url):
        crawl_page(base_url, url, page_data)

    return page_data

def main():
    command_line = sys.argv
    if len(command_line) < 2:
        print("no website provided")
        sys.exit(1)
    elif len(command_line) > 2:
        print("too many arguments provided")
        sys.exit(1)
    else:
        BASE_URL = command_line[1]
        print(f"starting crawl of: {BASE_URL}")
        print(crawl_page(BASE_URL))

if __name__ == "__main__":
    main()
