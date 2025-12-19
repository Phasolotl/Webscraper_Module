import sys
import asyncio
from crawl import crawl_site_async


async def main():
    command_line = sys.argv
    if len(command_line) < 4:
        print("""
    !! Incorrect arguments !!
    >> uv run main.py [url] [max_concurrency] [max_page]
    For example:
    >> uv run main.py "https://crawler-test.com/" 3 25
    """)
        sys.exit(1)
    elif len(command_line) > 4:
        print("too many arguments provided")
        sys.exit(1)
    else:
        BASE_URL = command_line[1]
        max_concurrent = int(command_line[2])
        max_page = int(command_line[3])
        print(f"starting crawl of: {BASE_URL}")
        data = await crawl_site_async(BASE_URL, max_concurrent, max_page)

        for page in data.values():
            print(f"Found {len(page['outgoing_links'])} outgoing links on {page['url']}")

        sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())
