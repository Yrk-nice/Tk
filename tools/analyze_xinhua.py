import requests
from bs4 import BeautifulSoup

url = "http://sc.news.cn/scyw.htm"
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

try:
    response = requests.get(url, headers=headers)
    response.encoding = 'utf-8' # Usually Xinhua is utf-8, but check if garbled
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Try to find news items. Usually lists are in ul/li or specific divs.
    # I'll print some common structures
    print("Title:", soup.title.string)
    
    # Find all links to see patterns
    links = soup.find_all('a')
    print(f"Found {len(links)} links")
    for i, link in enumerate(links[:20]):
        # Check if this link looks like a news item (has title)
        text = link.get_text(strip=True)
        if len(text) > 5:
            print(f"{i}: {text} - {link.get('href')}")
            print(f"   Parent: {link.parent.name} Class: {link.parent.get('class')}")
            print(f"   Grandparent: {link.parent.parent.name} Class: {link.parent.parent.get('class')}")

        
    # Look for main news container
    # Common classes: list, news, main
    
    # Print structure of first few news items
    # Assuming they are in li tags
    # Analyze the li tags again, deeper
    lis = soup.find_all('li')
    print(f"Found {len(lis)} li tags")
    if lis:
        li = lis[0]
        print("--- Full LI Item 0 ---")
        print(li.prettify())
        print("--- Parent of LI ---")
        print(li.parent.name, li.parent.get('class'))
        
    # Check if there are any links in this LI
    print("--- Links in LI 0 ---")
    print(li.find_all('a'))


except Exception as e:
    print(e)
