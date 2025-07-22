import requests 
from bs4 import BeautifulSoup
import sys
import argparse
import re
from datetime import datetime
from requests_html import HTMLSession

html_extensions = ['.html', '.htm', '.php', '.asp', '.aspx']

urls_all = set()
session = HTMLSession()

def has_html_extension(url):
    for ext in html_extensions:
        if url.endswith(ext):
            return True

def get_index_file(url):
    if has_html_extension(url):
        response = requests.get(url)
        return response
    if url.endswith('/'):
        stripped_url = url.rstrip('/')
    else:
        stripped_url = url

    for ext in html_extensions:
        index_file = stripped_url + '/' + 'index' + ext
        response = requests.get(index_file)
        if response.status_code == 200:
            return response
    raise Exception(f"Index file not found at {url} or its variants.")


def get_all_urls_requests(url, base_url_regex, filter_regex): 
    response = get_index_file(url)
    soup = BeautifulSoup(response.content, 'html.parser') 
     
    urls = []
    result=soup.find("meta",attrs={"http-equiv":"refresh"})
    if result:
        wait,text=result["content"].split(";")
        if text.strip().lower().startswith("url="):
            refresh_url=text.strip()[4:]
            urls.extend(get_all_urls_requests(refresh_url, base_url_regex, filter_regex))
    else:
        for link in soup.find_all('a', href=True): 
            sub_url = link['href']
            if base_url_regex.match(sub_url) and filter_regex.match(sub_url) and sub_url not in urls_all:
                urls_all.add(sub_url)
                urls.append(sub_url)
                urls.extend(get_all_urls_requests(sub_url, base_url_regex, filter_regex))
    return urls 

def get_all_urls(url, base_url_regex, filter_regex):
    urls = []
    response = session.get(url)
    soup = BeautifulSoup(response.content, 'html.parser') 
     
    result=soup.find("meta",attrs={"http-equiv":"refresh"})
    if result:
        wait,text=result["content"].split(";")
        if text.strip().lower().startswith("url="):
            refresh_url=text.strip()[4:]
            urls.extend(get_all_urls(refresh_url, base_url_regex, filter_regex))
    for link in response.html.absolute_links:
        if '#' in link:
            link = link.split('#')[0]
        if base_url_regex.match(link) and filter_regex.match(link) and link not in urls_all:
            print (link)
            urls_all.add(link)
            urls.append(link)
            try:
                urls.extend(get_all_urls(link, base_url_regex, filter_regex))
            except Exception as e:
                print(f"Error processing {link}: {e}", file=sys.stderr)
    return urls
 
if __name__=='__main__':
    if sys.version_info >= (3, 9):
        parser = argparse.ArgumentParser(prog='list-webpages',
            exit_on_error=False) # type: ignore  # pragma: no cover
    else:
        parser = argparse.ArgumentParser(prog='decode_jwt') # type: ignore  # pragma: no cover
    parser.add_argument('--filter', '-f', required=False, default='.*\\.html')
    parser.add_argument('--base-url', '-u', required=True)
    parsed_args = parser.parse_args()
    base_url = parsed_args.base_url
    base_url_regex = re.compile(base_url.strip('/') + '/.*')
    filter = parsed_args.filter
    filter_regex = re.compile(filter)

    all_urls = get_all_urls(base_url, base_url_regex, filter_regex)
    #for url in all_urls:
    #    print(url)
