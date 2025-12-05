import requests
from bs4 import BeautifulSoup
import urllib.parse
import brotli
import time
import random

HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Cookie": "BIDUPSID=D48AC21A701043225723F7B0416A45A5; PSTM=1749868400; BD_UPN=1a314753; BAIDUID=D48AC21A70104322974B66FAE2F73383:SL=0:NR=10:FG=1; MAWEBCUID=web_YJdcNWbgVAvBDdOlAjnOFGURksbLStlKretXHCZPDmkKBoCWao; MCITY=-75%3A; newlogin=1; BDUSS=Bsb0RmVWp3c0NmMHNwOVpnVTZpSUU1Rn5IU1c1S29EVVJQYVI0ZWFnWEhDazVwSVFBQUFBJCQAAAAAAAAAAAEAAACr7QECeWFuZ2FodWkAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMd9JmnHfSZpNX; BDUSS_BFESS=Bsb0RmVWp3c0NmMHNwOVpnVTZpSUU1Rn5IU1c1S29EVVJQYVI0ZWFnWEhDazVwSVFBQUFBJCQAAAAAAAAAAAEAAACr7QECeWFuZ2FodWkAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMd9JmnHfSZpNX; BAIDUID_BFESS=D48AC21A70104322974B66FAE2F73383:SL=0:NR=10:FG=1; H_WISE_SIDS_BFESS=60272_63144_66104_66109_66213_66232_66288_66271_66393_66510_66516_66529_66552_66589_66591_66601_66606_66652_66671_66669_66694_66685_66599_66720_66744_66623; __bid_n=19ad5be04673728d3e48c8; PAD_BROWSER=1; ZFY=:BbjM:A1IBjzvZvV4stKekEFIixozKxmgJlX2ZrIwt9J0:C; Hm_lvt_aec699bb6442ba076c8981c6dc490771=1764321838,1764467635,1764522517,1764723037; COOKIE_SESSION=61096_0_9_9_12_35_1_3_9_8_0_1_61094_0_4_0_1764723038_0_1764723034%7C9%2325100_26_1764063190%7C9; sug=3; sugstore=0; ORIGIN=0; bdime=0; pcMainBoxRec=1; BA_HECTOR=2085a1248g0l2h2g2h8g0024ah8g231kivn4c24; H_WISE_SIDS=60272_63144_66104_66109_66213_66232_66288_66271_66393_66510_66516_66529_66552_66589_66591_66601_66606_66652_66671_66669_66694_66685_66720_66744_66623_66772_66787_66792_66747; BDRCVFR[feWj1Vr5u3D]=I67x6TjHwwYf0; BD_CK_SAM=1; PSINO=6; delPer=0; BDORZ=B490B5EBF6F3CD402E515D22BCDA1598; baikeVisitId=bfa83e0b-e066-4f40-86a1-bcc26822fba9; SMARTINPUT=1; arialoadData=false; BDRCVFR[C0p6oIjvx-c]=mk3SLVN4HKm; H_PS_PSSID=60272_63144_66104_66109_66213_66232_66288_66271_66393_66510_66516_66529_66552_66589_66591_66601_66606_66652_66671_66669_66694_66685_66720_66744_66623_66772_66787_66792_66747_66806_66799_66599; BDSVRTM=518",
    "Host": "www.baidu.com",
    "Pragma": "no-cache",
    "Sec-Ch-Ua": '"Not)A;Brand";v="24", "Chromium";v="116"',
    "Sec-Ch-Ua-Mobile": "?0",
    "Sec-Ch-Ua-Platform": '"Windows"',
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.5845.97 Safari/537.36 Core/1.116.586.400 QQBrowser/19.8.6883.400"
}

def fetch_baidu_news(keyword, max_pages=1):
    """
    Fetch news from Baidu News search based on a keyword with pagination support.
    
    Args:
        keyword (str): The keyword to search for.
        max_pages (int): Maximum number of pages to scrape (default 1).
        
    Returns:
        list: A list of dictionaries, where each dictionary contains news details.
    """
    encoded_keyword = urllib.parse.quote(keyword)
    all_results = []
    
    for page in range(max_pages):
        pn = page * 10
        url = f"https://www.baidu.com/s?rtt=1&bsst=1&cl=2&tn=news&rsv_dl=ns_pc&word={encoded_keyword}&pn={pn}"
        
        try:
            # Add random delay to avoid being blocked
            if page > 0:
                time.sleep(random.uniform(1, 3))
                
            response = requests.get(url, headers=HEADERS, timeout=10)
            response.raise_for_status()
            
            content = response.content
            if response.headers.get('Content-Encoding') == 'br':
                try:
                    content = brotli.decompress(content)
                    text = content.decode('utf-8')
                except Exception as e:
                    print(f"Brotli decompression failed: {e}")
                    text = response.text
            else:
                response.encoding = 'utf-8'
                text = response.text
            
            soup = BeautifulSoup(text, 'html.parser')
            page_results = []
            
            news_items = soup.select('div[class*="result"]')
            
            valid_items = []
            for item in news_items:
                 h3 = item.find('h3')
                 if h3 and h3.find('a'):
                      valid_items.append(item)
            
            if not valid_items:
                 h3_tags = soup.find_all('h3')
                 for h3 in h3_tags:
                     if h3.find('a'):
                         parent = h3.find_parent('div')
                         if parent and parent not in valid_items:
                             valid_items.append(parent)

            news_items = valid_items

            for item in news_items:
                news_data = {}
                
                title_tag = item.find('h3')
                if not title_tag: continue
                
                link_tag = title_tag.find('a')
                if not link_tag: continue
                
                news_data['title'] = link_tag.get_text(strip=True)
                news_data['original_url'] = link_tag.get('href')
                
                # Summary extraction removed for performance optimization
                news_data['summary'] = ""

                # Improved source extraction
                source_tag = item.find('span', class_='c-color-gray')
                if not source_tag:
                    source_tag = item.find('span', class_='c-source')
                if not source_tag:
                    # Try finding a div with class source
                    source_tag = item.find('div', class_='news-source')
                
                if source_tag:
                    news_data['source'] = source_tag.get_text(strip=True)
                else:
                    # Fallback: look for date-like strings or short strings at the bottom
                    news_data['source'] = "未知来源"

                # Improved image extraction
                img_tag = item.find('img')
                # Check if it's a valid image (sometimes there are tiny icons)
                if img_tag and img_tag.get('src') and not img_tag.get('src').endswith('.gif'):
                    news_data['cover'] = img_tag.get('src')
                else:
                    # Look for image in a container class
                    img_container = item.find('div', class_='c-img')
                    if img_container and img_container.find('img'):
                        news_data['cover'] = img_container.find('img').get('src')
                    else:
                        news_data['cover'] = "" 

                # Check for duplicates in both current page results and all collected results
                is_duplicate = any(d['original_url'] == news_data['original_url'] for d in all_results) or \
                               any(d['original_url'] == news_data['original_url'] for d in page_results)
                               
                if not is_duplicate:
                    page_results.append(news_data)
            
            if not page_results:
                print(f"No results found on page {page + 1}, stopping.")
                break
                
            all_results.extend(page_results)
            print(f"Page {page + 1} scraped, found {len(page_results)} items.")
            
        except requests.RequestException as e:
            print(f"Error fetching page {page + 1}: {e}")
            break
            
    return all_results

def fetch_news_detail(url):
    """
    Deep collect content from the news URL.
    This is a best-effort approach using generic extraction.
    """
    try:
        # Use a generic user agent for details
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        # Try to detect encoding
        if response.encoding == 'ISO-8859-1':
            response.encoding = response.apparent_encoding
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Strategy 1: Look for article tag
        article = soup.find('article')
        if article:
            return article.get_text(separator='\n', strip=True)

        # Strategy 2: Look for common content classes
        content_div = soup.find('div', class_=lambda x: x and any(c in x.lower() for c in ['content', 'article', 'body', 'text', 'main']))
        if content_div:
             return content_div.get_text(separator='\n', strip=True)

        # Strategy 3: Get all paragraphs
        paragraphs = soup.find_all('p')
        text = [p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 20] # Filter short texts
        return '\n'.join(text)

    except Exception as e:
        print(f"Error fetching details from {url}: {e}")
        return f"Error fetching content: {str(e)}"

if __name__ == "__main__":
    # Test
    keyword = "西昌"
    results = fetch_baidu_news(keyword, max_pages=2)
    print(f"Total collected: {len(results)}")
