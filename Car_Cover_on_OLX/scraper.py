"""
OLX Car Cover Search Results Scraper (Selenium Version)
Extracts title, price, and location from OLX search results
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from tabulate import tabulate
import time

def setup_driver():
    """Setup Chrome driver with options"""
    chrome_options = Options()
    
    # Uncomment the next line to run headless (no browser window)
    # chrome_options.add_argument('--headless')
    
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    # Prevent detection as bot
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Remove webdriver property
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return driver
    except Exception as e:
        print(f"Error setting up Chrome driver: {e}")
        print("\nMake sure Chrome browser is installed on your system.")
        return None

def scrape_olx_search(url, max_results=50):
    """
    Scrape OLX search results
    
    Args:
        url: OLX search URL
        max_results: Maximum number of results to scrape
        
    Returns:
        DataFrame with search results
    """
    
    driver = setup_driver()
    if not driver:
        return pd.DataFrame()
    
    listings = []
    
    try:
        print("Loading OLX page...")
        driver.get(url)
        
        # Wait for page to load
        print("Waiting for content to load...")
        time.sleep(5)
        
        # Scroll to load more items
        print("Scrolling to load more items...")
        last_height = driver.execute_script("return document.body.scrollHeight")
        
        for scroll in range(3):  # Scroll 3 times
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
        
        print("Extracting listings...")
        
        # Find all listing elements - using multiple selectors
        selectors = [
            "li[data-aut-id='itemBox']",
            "li._1DNjI",
            "div._2EfH8",
            "li.EIR5N"
        ]
        
        items = []
        for selector in selectors:
            try:
                items = driver.find_elements(By.CSS_SELECTOR, selector)
                if items:
                    print(f"Found {len(items)} items using selector: {selector}")
                    break
            except:
                continue
        
        if not items:
            print("Trying alternative method...")
            # Try to find any list items with links
            items = driver.find_elements(By.TAG_NAME, "li")
            items = [item for item in items if item.find_elements(By.TAG_NAME, "a")]
            print(f"Found {len(items)} potential items")
        
        for idx, item in enumerate(items[:max_results], 1):
            try:
                # Extract title
                title = None
                try:
                    title_elem = item.find_element(By.CSS_SELECTOR, "span[data-aut-id='itemTitle']")
                    title = title_elem.text.strip()
                except:
                    try:
                        # Alternative: get link text
                        link = item.find_element(By.TAG_NAME, "a")
                        title = link.text.strip().split('\n')[0]
                    except:
                        pass
                
                if not title or len(title) < 3:
                    continue
                
                # Extract price
                price = 'N/A'
                try:
                    price_elem = item.find_element(By.CSS_SELECTOR, "span[data-aut-id='itemPrice']")
                    price = price_elem.text.strip()
                except:
                    pass
                
                # Extract location
                location = 'N/A'
                try:
                    location_elem = item.find_element(By.CSS_SELECTOR, "span[data-aut-id='item-location']")
                    location = location_elem.text.strip()
                except:
                    pass
                
                # Extract description
                description = 'N/A'
                try:
                    desc_elem = item.find_element(By.CSS_SELECTOR, "span[data-aut-id='itemDescription']")
                    description = desc_elem.text.strip()
                except:
                    pass
                
                # Get URL
                url_link = 'N/A'
                try:
                    link = item.find_element(By.TAG_NAME, "a")
                    url_link = link.get_attribute('href')
                except:
                    pass
                
                listings.append({
                    'Title': title,
                    'Price': price,
                    'Location': location,
                    'Description': description,
                    'URL': url_link
                })
                
                print(f"  [{idx}] {title[:60]}... | {price}")
                
            except Exception as e:
                continue
        
        # Save page source for debugging
        with open('olx_page_selenium.html', 'w', encoding='utf-8') as f:
            f.write(driver.page_source)
        print("\nSaved page source to 'olx_page_selenium.html'")
        
    except Exception as e:
        print(f"Error during scraping: {e}")
    
    finally:
        driver.quit()
    
    if listings:
        return pd.DataFrame(listings)
    else:
        return pd.DataFrame()

def main():
    """Main function to run the scraper"""
    
    url = "https://www.olx.in/items/q-car-cover?isSearchCall=true"
    
    print("=" * 70)
    print("OLX Car Cover Scraper (Selenium Version)")
    print("=" * 70)
    print(f"URL: {url}")
    print(f"This will open a Chrome browser window...\n")
    
    # Scrape the data
    df = scrape_olx_search(url, max_results=50)
    
    if not df.empty:
        print("\n" + "=" * 70)
        print(f"Successfully scraped {len(df)} listings!")
        print("=" * 70 + "\n")
        
        # Print in table format (without URL column for cleaner display)
        display_df = df[['Title', 'Price', 'Location', 'Description']].copy()
        print(tabulate(display_df, headers='keys', tablefmt='grid', showindex=True, maxcolwidths=[None, 50, 15, 25, 40]))
        
        # Save to CSV (with URL)
        df.to_csv('olx_car_cover_results.csv', index=False, encoding='utf-8-sig')
        
        print("\n" + "=" * 70)
        print("✓ Results saved to 'olx_car_cover_results.csv'")
        print("=" * 70)
        
        # Show summary
        print(f"\nSummary:")
        print(f"  Total listings: {len(df)}")
        print(f"  With price: {len(df[df['Price'] != 'N/A'])}")
        print(f"  With location: {len(df[df['Location'] != 'N/A'])}")
        
    else:
        print("\n" + "=" * 70)
        print("No results found.")
        print("=" * 70)
        print("\nPossible issues:")
        print("1. Page structure changed - check 'olx_page_selenium.html'")
        print("2. Site requires CAPTCHA")
        print("3. Network/firewall blocking")

if __name__ == "__main__":
    main()