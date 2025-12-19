import asyncio
from urllib.parse import urlparse, urljoin
import aiohttp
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

class AsyncCrawler:
    def __init__(self, url, max_concurrencies, max_page):
        self.base_url = url
        self.base_domain = normalize_url(url)
        self.page_data = {}
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrencies
        self.semaphore = asyncio.Semaphore(self.max_concurrency)
        self.session = None
        self.max_pages = max_page
        self.should_stop = False
        self.all_task = set()

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url):
        async with self.lock:
            if self.should_stop:
                return False
            if normalized_url in self.page_data:
                return False
            if self.max_pages <= len(self.page_data):
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                for task in self.all_task:
                    if not task.done():
                        task.cancel()
                return False
            return True

    async def get_html(self, url):
        try:
            async with self.session.get(
                url,
                headers={"User-Agent": "BootCrawler/1.0"},
                timeout=10,
            ) as request_link:

                if request_link.status > 399:
                    print(f"Error: {request_link.status} for {url}")
                    return None

                content_type = request_link.headers.get("Content-Type", "")
                if "text/html" not in content_type:
                    print(f"Expected HTML, got {content_type} for {url}")
                    return None

                return await request_link.text()
        except Exception as e:
            print(f"Something terrible happened in {url}: {e}")
            return None

    async def crawl_page(self, current_url):
        if self.should_stop:
            return

        current_url_obj = urlparse(current_url)
        if current_url_obj.netloc != self.base_domain:
            return

        normalized_current = normalize_url(current_url)

        new_page = await self.add_page_visit(normalized_current)
        if not new_page:
            return

        async with self.semaphore:
            print(
                f"Crawling {current_url} (Active: {self.max_concurrency - self.semaphore._value})"
            )
            html = await self.get_html(current_url)
            if html is None:
                return

            page_info = extract_page_data(html, current_url)

            async with self.lock:
                self.page_data[normalized_current] = page_info

        if self.should_stop:
            return

        new_url = []
        for next_url in get_urls_from_html(html, self.base_url):
            task = asyncio.create_task(self.crawl_page(next_url))
            new_url.append(task)
            self.all_task.add(task)

        if new_url:
            try:
                await asyncio.gather(*new_url, return_exceptions=True)
            finally:
                for task in new_url:
                    self.all_task.discard(task)

    async def crawl(self):
        await self.crawl_page(self.base_url)
        return self.page_data

async def crawl_site_async(base_url, max_concurrencies, max_page):
    async with AsyncCrawler(base_url, max_concurrencies, max_page) as crawler:
        return await crawler.crawl()