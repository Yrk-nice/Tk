import requests
from lxml import etree
import json

def fetch_by_rule(url, rule):
    """
    Fetch content based on a specific rule.
    
    Args:
        url (str): The URL to scrape.
        rule (ScrapingRule): The rule object containing xpath and headers.
        
    Returns:
        dict: A dictionary containing 'title' and 'content', or None if failed.
    """
    try:
        headers = {}
        if rule.headers:
            try:
                headers = json.loads(rule.headers)
            except:
                pass
        
        # Ensure User-Agent if not present
        if 'User-Agent' not in headers:
            headers['User-Agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36'

        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        # Handle encoding
        response.encoding = response.apparent_encoding
        
        html = etree.HTML(response.text)
        
        result = {}
        
        # Extract Title
        if rule.title_xpath:
            titles = html.xpath(rule.title_xpath)
            if titles:
                # Usually xpath returns a list of elements or strings
                if isinstance(titles[0], str): # lxml _ElementUnicodeResult
                     result['title'] = titles[0].strip()
                elif hasattr(titles[0], 'text'):
                     result['title'] = titles[0].text.strip() if titles[0].text else ""
        
        # Extract Content
        if rule.content_xpath:
            contents = html.xpath(rule.content_xpath)
            if contents:
                # Content might be multiple paragraphs or a single div
                # If it's a list of strings (e.g. //p/text())
                if isinstance(contents[0], str):
                     result['content'] = '\n'.join([c.strip() for c in contents if c.strip()])
                # If it's elements (e.g. //div[@class='content'])
                elif hasattr(contents[0], 'itertext'):
                     # Join text from all matched elements
                     full_text = []
                     for elem in contents:
                         full_text.append(''.join(elem.itertext()))
                     result['content'] = '\n'.join([t.strip() for t in full_text if t.strip()])
        
        return result

    except Exception as e:
        print(f"Error in fetch_by_rule for {url}: {e}")
        return {'error': str(e)}
