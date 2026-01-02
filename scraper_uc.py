"""
Adidas Women's Footwear Scraper
Author: Minaz Khan
Date: January 2026
Description: Scrapes product data from Adidas Outlet using undetected-chromedriver.
v4.0: Added Regex cleaning to strictly remove percentages (e.g. " 30%", "-40%") from prices.
"""

import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import re  # <--- CRITICAL IMPORT for the fix

# --- CONFIGURATION ---
BASE_URL = "https://www.adidas.co.in/women-shoes-outlet"
CSV_FILENAME = "adidas_women_shoes_final.csv"
PAGES_TO_SCRAPE = 7  # Scrapes approx 300+ shoes

def clean_price_text(price_text, label_to_remove):
    """
    Cleans price text using Regex to remove any trailing percentages.
    Input:  "₹5 599.00 30%"  -> Output: "₹5 599.00"
    Input:  "₹5 999.00 -50%" -> Output: "₹5 999.00"
    """
    if not price_text:
        return "N/A"
    
    # 1. Remove the label (e.g., "Sale price")
    clean = price_text.replace(label_to_remove, "").strip()
    
    # 2. Remove "Discount" word if it exists (e.g. "30% Discount")
    if "Discount" in clean:
        clean = clean.split("Discount")[0].strip()

    # 3. THE FIX: Use Regex to remove any number followed by % at the end
    # Pattern explanation:
    # [\s-]* -> Matches optional space or hyphen
    # \d+     -> Matches one or more numbers
    # %       -> Matches the percent symbol
    # $       -> Matches the end of the string
    clean = re.sub(r'[\s-]*\d+%$', '', clean)
        
    return clean.strip()

def main():
    print("Launching Undetected Chrome...")
    
    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    driver = uc.Chrome(options=options, use_subprocess=True)

    all_products = []

    try:
        print(f"Navigating to {BASE_URL}...")
        driver.get(BASE_URL)
        time.sleep(random.uniform(5, 8))

        for page_num in range(PAGES_TO_SCRAPE):
            print(f"--- Processing Page {page_num + 1} of {PAGES_TO_SCRAPE} ---")
            
            soup = BeautifulSoup(driver.page_source, "html.parser")
            price_containers = soup.find_all('div', {"data-testid": "price-component"})
            
            print(f"   > Found {len(price_containers)} products.")
            
            for price_box in price_containers:
                try:
                    card = price_box.parent.parent 
                    
                    # --- URL CLEANING ---
                    if card.name == 'a' and card.has_attr('href'):
                         raw_link = card['href']
                    else:
                         link_tag = card.find_parent('a')
                         raw_link = link_tag['href'] if link_tag else None

                    if raw_link:
                        if raw_link.startswith("http"):
                            product_url = raw_link
                        else:
                            product_url = "https://www.adidas.co.in" + raw_link
                    else:
                        product_url = "N/A"

                    # --- DATA EXTRACTION ---
                    name_tag = card.find(attrs={"data-testid": "product-card-title"})
                    name = name_tag.text.strip() if name_tag else "N/A"

                    brand_tag = card.find(attrs={"data-testid": "product-card-subtitle"})
                    brand = brand_tag.text.strip() if brand_tag else "Adidas"

                    # --- PRICE CLEANING (REGEX) ---
                    sale_price_tag = card.find(attrs={"data-testid": "main-price"})
                    mrp_tag = card.find(attrs={"data-testid": "original-price"})

                    sale_price = clean_price_text(sale_price_tag.text, "Sale price") if sale_price_tag else "N/A"
                    
                    if mrp_tag:
                        mrp = clean_price_text(mrp_tag.text, "Original price")
                    else:
                        mrp = sale_price 

                    all_products.append({
                        "Product Name": name,
                        "Brand": brand,
                        "Sale Price": sale_price,
                        "MRP": mrp,
                        "Product URL": product_url
                    })

                except Exception:
                    continue

            # Pagination
            next_start = (page_num + 1) * 48
            next_url = f"{BASE_URL}?start={next_start}"
            driver.get(next_url)
            time.sleep(random.uniform(4, 7))

    except Exception as e:
        print(f"Critical Error: {e}")

    finally:
        if all_products:
            df = pd.DataFrame(all_products)
            df.drop_duplicates(subset=['Product URL'], inplace=True)
            df = df[df['Product URL'] != "N/A"]
            
            df.to_csv(CSV_FILENAME, index=False)
            print(f"\nSUCCESS! Scrape complete.")
            print(f"Total Unique Products Saved: {len(df)}")
            print(f"File saved as: {CSV_FILENAME}")
        
        driver.quit()

if __name__ == "__main__":
    main()