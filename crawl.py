from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup


def normalize_url(url):
    parsed_url = urlparse(url)
    full_path = f"{parsed_url.netloc}{parsed_url.path}"
    full_path = full_path.rstrip("/")
    return full_path.lower()

def get_h1_from_html(html):
    soup = BeautifulSoup(html, 'html.parser')
    if not html:
        return ""
    if soup.find("h1"):
        return soup.h1.get_text()
    else:
        return ""

def get_first_paragraph_from_html(html):
    soup = BeautifulSoup(html, 'html.parser')
    main_tag = soup.find("main")
    if not html:
        return ""
    if main_tag is not None:
        first_p_in_main = main_tag.find("p")
        if first_p_in_main is not None:
            return first_p_in_main.get_text()

    if soup.find("p"):
        return soup.p.get_text()
    else:
        return ""

def get_urls_from_html(html, base_url):
    soup = BeautifulSoup(html, 'html.parser')
    a_tags = soup.find_all("a")
    link_lists = []
    for tag in a_tags:
        links = tag.get("href")
        if links is None:
            continue
        link_lists.append(urljoin(base_url, links))
    return link_lists


def get_images_from_html(html, base_url):
    soup = BeautifulSoup(html, 'html.parser')
    img_tag = soup.find_all("img")
    images = []
    for tag in img_tag:
        image = tag.get("src")
        if image is None:
            continue
        images.append(urljoin(base_url, image))
    return images

def extract_page_data(html, page_url):
    data = {"url": page_url, "h1": get_h1_from_html(html),
            "first_paragraph": get_first_paragraph_from_html(html),
            "outgoing_links": get_urls_from_html(html, page_url),
            "image_urls": get_images_from_html(html, page_url)}

    return data