# Adidas Women's Footwear Scraper

## Project Overview
This project is a robust web scraping solution designed to extract structured product data (Name, Brand, Price, MRP, URL) from the Adidas India Women's Outlet section.

The solution was engineered to overcome significant technical challenges, including Client-Side Rendering (CSR) and enterprise-grade Anti-Bot Protection (Akamai), ensuring a clean and complete dataset.

## Technologies Used
* Python 3.10+
* undetected-chromedriver: To bypass Akamai security and render JavaScript-heavy content.
* BeautifulSoup4: For parsing the HTML DOM and extracting specific data points.
* Pandas: For structuring the data and exporting to CSV.
* Regex (re): For advanced data cleaning (removing discount percentages from price strings).

## The Approach & Strategy

### Phase 1: Initial Investigation (The Failure)
I initially attempted to scrape the site using lightweight tools like requests and curl_cffi.
* Result: The server returned an empty HTML skeleton (Status 200), but no product data was present.
* Diagnosis: Adidas uses Client-Side Rendering (CSR). The product data is not in the initial HTML; it is fetched and rendered via JavaScript after the page loads. Standard HTTP libraries cannot execute this JavaScript.

### Phase 2: Browser Automation (The Block)
I switched to standard browser automation tools (Selenium/Playwright) to handle the JavaScript.
* Result: Immediate Access Denied errors and Reference Errors.
* Diagnosis: The site uses Akamai Bot Protection, which detects the "automation flags" (like navigator.webdriver = true) present in standard Selenium/Playwright drivers.

### Phase 3: The Solution (Undetected Chrome)
I implemented undetected-chromedriver, a specialized library that patches the browser's internal variables to mimic a legitimate human user.
* Outcome: This successfully bypassed the Akamai firewall and allowed the JavaScript to render the products.
* Pagination Logic: Instead of relying on fragile UI interactions (clicking "Next"), I reverse-engineered the URL pattern to mathematically navigate through pages.

## Challenges & Solutions

### Challenge 1: Dynamic Content (CSR)
* Problem: Requests returned empty pages.
* Solution: Used a full browser instance to execute JavaScript and hydrate the DOM.

### Challenge 2: Bot Detection
* Problem: Standard Selenium was blocked (Access Denied).
* Solution: Implemented undetected-chromedriver to mask automation signals and used random sleep intervals to mimic human behavior.

### Challenge 3: Dirty Data
* Problem: MRPs contained text like "5 999.00 -40%" or "30%Discount".
* Solution: Implemented a Regex cleaning function to strictly remove any trailing percentages or discount labels, keeping only the raw price.

### Challenge 4: Duplicate Products
* Problem: The site lists different colorways as separate items.
* Solution: Deduplicated the final dataset based on Product URL rather than Name to ensure all unique variations were captured.

## Project Structure
* scraper_uc.py: The main Python script (V4.0 with Regex)
* adidas_women_shoes_final.csv: The output dataset (Cleaned)
* README.md: Project documentation

## How to Run

1. Install Dependencies:
   pip install undetected-chromedriver pandas beautifulsoup4

2. Run the Script:
   python scraper_uc.py

3. Output:
   The script will launch a Chrome window (do not close it), scrape the defined number of pages, and save the clean data to adidas_women_shoes_final.csv.

