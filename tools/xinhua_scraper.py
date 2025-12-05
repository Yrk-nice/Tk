import requests
from bs4 import BeautifulSoup
import urllib.parse
import time
import random

def fetch_xinhua_news(max_pages=1):
    """
    Scrape news from Xinhua Sichuan (http://sc.news.cn/scyw.htm).
    
    Args:
        max_pages (int): Currently only supports 1 page as the base URL is a static list.
        
    Returns:
        list: A list of dictionaries with news details.
    """
    base_url = "http://sc.news.cn/scyw.htm"
    root_url = "http://sc.news.cn/"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36'
    }
    
    all_results = []
    
    try:
        response = requests.get(base_url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Based on analysis, the structure is:
        # div.scpd_page_box > a > li
        # So we iterate over li tags and check their parent for the link.
        
        items = soup.find_all('li')
        
        for item in items:
            news_data = {}
            
            # 1. URL
            # The li is wrapped in an a tag
            parent = item.parent
            if parent and parent.name == 'a':
                href = parent.get('href')
                if href:
                    if href.startswith('http'):
                        news_data['original_url'] = href
                    else:
                        # Handle relative URLs
                        news_data['original_url'] = urllib.parse.urljoin(root_url, href)
            else:
                # If li is not wrapped in a, try finding a inside (fallback)
                link_tag = item.find('a')
                if link_tag and link_tag.get('href'):
                     href = link_tag.get('href')
                     if href.startswith('http'):
                        news_data['original_url'] = href
                     else:
                        news_data['original_url'] = urllib.parse.urljoin(root_url, href)
                else:
                    continue

            if 'original_url' not in news_data:
                continue

            # 2. Title
            title_tag = item.find('dt')
            if title_tag:
                news_data['title'] = title_tag.get_text(strip=True)
            else:
                # Fallback
                continue
                
            # 3. Source / Date
            # Date is in a span inside .wztt
            # Note: There might be an empty span in .xbd before .wztt
            wztt_div = item.find('div', class_='wztt')
            if wztt_div:
                date_tag = wztt_div.find('span')
                if date_tag:
                    date_str = date_tag.get_text(strip=True)
                    news_data['source'] = f"新华网四川 {date_str}"
                else:
                    news_data['source'] = "新华网四川"
            else:
                # Fallback if structure is different
                spans = item.find_all('span')
                found_date = False
                for sp in spans:
                    txt = sp.get_text(strip=True)
                    if txt and ('20' in txt or '-' in txt): # Simple date check
                         news_data['source'] = f"新华网四川 {txt}"
                         found_date = True
                         break
                if not found_date:
                    news_data['source'] = "新华网四川"
                
            # 4. Summary (Empty)
            news_data['summary'] = ""
            
            # 5. Cover Image
            img_tag = item.find('img')
            if img_tag and img_tag.get('src'):
                src = img_tag.get('src')
                if src.startswith('http'):
                    news_data['cover'] = src
                else:
                    news_data['cover'] = urllib.parse.urljoin(root_url, src)
            else:
                news_data['cover'] = ""
                
            all_results.append(news_data)
            
    except Exception as e:
        print(f"Error fetching Xinhua news: {e}")
        
    return all_results

if __name__ == "__main__":
    results = fetch_xinhua_news()
    print(f"Collected {len(results)} items")
    for item in results[:3]:
        print(item)
