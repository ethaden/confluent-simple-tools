import asyncio
import requests 
from bs4 import BeautifulSoup
import sys
import argparse
import re
from requests_html import AsyncHTMLSession
from urllib.parse import urlparse, urlunparse

html_extensions = ['.html', '.htm', '.php', '.asp', '.aspx']
class ListWebpages:

    def __init__(self):
        self._session = AsyncHTMLSession(loop=asyncio.get_event_loop(), workers=10)
        self._urls_all = set()

    def has_html_extension(self, url):
        for ext in html_extensions:
            if url.endswith(ext):
                return True
        return False

    async def get_all_urls(self, url, base_url_regex, filter_regex):
        urls = []
        response = await self._session.get(url)
        soup = BeautifulSoup(response.content, 'html.parser') 
        
        result=soup.find("meta",attrs={"http-equiv":"refresh"})
        if result:
            wait,text=result["content"].split(";")
            if text.strip().lower().startswith("url="):
                refresh_url=text.strip()[4:]
                suburls_list = await self.get_all_urls(refresh_url, base_url_regex, filter_regex)
                urls.extend(suburls_list)
        job_list = []
        for link in response.html.absolute_links:
            if '#' in link:
                link = link.split('#')[0]
            if base_url_regex.match(link) and filter_regex.match(link) and link not in self._urls_all:
                print (link)
                self._urls_all.add(link)
                urls.append(link)
                job_list.append(self.get_all_urls(link, base_url_regex, filter_regex))
        result = await asyncio.gather(*job_list)
        for suburls_list in result:
            urls.extend(suburls_list)
        return urls
    
async def main():
    parser = argparse.ArgumentParser(prog='list-webpages',
        exit_on_error=False) # type: ignore  # pragma: no cover
    parser.add_argument('--filter', '-f', required=False, default='.*\\.html')
    parser.add_argument('--base-url', '-u', required=False)
    parser.add_argument('start_url')
    parsed_args = parser.parse_args()
    start_url = parsed_args.start_url
    base_url = parsed_args.base_url
    if base_url is None:
        parsed_url = urlparse(start_url)
        base_url = urlunparse([parsed_url.scheme, parsed_url.netloc, '', '', '', ''])
        base_url_regex = re.compile(base_url+'/.*')
    else:
        base_url_regex = re.compile(base_url.strip('/') + '/.*')
    filter = parsed_args.filter
    filter_regex = re.compile(filter)

    #all_urls = get_all_urls(base_url, base_url_regex, filter_regex)
    list_web_pages = ListWebpages()
    all_urls = await list_web_pages.get_all_urls(start_url, base_url_regex, filter_regex)
    for url in all_urls:
        print(url)

if __name__=='__main__':
    asyncio.run(main())
