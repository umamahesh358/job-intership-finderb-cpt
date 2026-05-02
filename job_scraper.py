import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

def scrape_jobs_selenium(url: str, keyword: str = "") -> list[dict]:
    """
    Demonstration of using Selenium to attempt to scrape a dynamic job board (like LinkedIn or Naukri).

    WARNING: Major platforms heavily restrict automated scraping and may block the browser
    or require solving a CAPTCHA.

    Args:
        url: The URL to scrape.
        keyword: Optional search keyword to append to the query if applicable.

    Returns:
        A list of dictionaries representing jobs, formatted for the CareerPilot AI backend.
    """

    # Configure Selenium to use headless Chrome
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run in background
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # Add a user agent to seem slightly less like a bot
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")

    print(f"Starting Selenium Chrome Driver to navigate to {url}...")

    # In a real environment, you'd handle driver installation (e.g., webdriver-manager)
    # This assumes ChromeDriver is installed in the environment path or uses Selenium's built-in manager.
    try:
        driver = webdriver.Chrome(options=chrome_options)
    except Exception as e:
        print(f"Failed to start Chrome Driver: {e}")
        return []

    jobs_list = []

    try:
        driver.get(url)

        # We'll try to wait for a common generic element that might indicate job cards loaded.
        # This is where site-specific logic must be implemented.
        # For demonstration, we'll try to find any 'li' elements inside an element containing 'job' in its class/id

        print("Waiting for page to load...")
        time.sleep(5) # Let dynamic JS execute

        # Example: Try to find elements that look like job cards (highly generic)
        # For LinkedIn public jobs it might be 'base-card' or 'job-search-card'
        # For Naukri it might be 'srp-jobtuple-wrapper' or 'jobTuple'

        # We will do a very naive search for demonstration purposes
        job_cards = driver.find_elements(By.CSS_SELECTOR, "li, article, div.job-card")

        print(f"Found {len(job_cards)} potential elements. Attempting extraction...")

        count = 0
        for card in job_cards:
            if count >= 10: # Limit for demo
                break

            # Attempt to extract text. This is extremely fragile and depends on the exact site structure.
            try:
                # Try finding headers for titles
                title_elem = card.find_element(By.CSS_SELECTOR, "h2, h3")
                title = title_elem.text.strip()

                # Try finding paragraphs for descriptions or company names
                p_elems = card.find_elements(By.CSS_SELECTOR, "p, h4")
                company = "Unknown"
                desc = ""
                if len(p_elems) > 0:
                    company = p_elems[0].text.strip()
                if len(p_elems) > 1:
                    desc = p_elems[1].text.strip()

                if title:
                    jobs_list.append({
                        "title": title,
                        "company": company,
                        "source": url,
                        "location": "Unknown",
                        "apply_link": url,
                        "description": desc
                    })
                    count += 1
            except NoSuchElementException:
                # This element wasn't a job card
                continue

    except Exception as e:
        print(f"An error occurred during scraping: {e}")
    finally:
        print("Closing browser...")
        driver.quit()

    return jobs_list

if __name__ == "__main__":
    # Example usage for a generic public URL
    # Remember: Scraping LinkedIn directly like this will likely fail due to CAPTCHA/Auth walls.

    # We will use a dummy URL for the demonstration so it doesn't immediately block.
    # Replace with 'https://www.linkedin.com/jobs/search?keywords=Software%20Engineer' to test real behavior.
    demo_url = "https://example.com"

    scraped_jobs = scrape_jobs_selenium(url=demo_url)

    print("\nScraped Jobs Output (Ready to send to FastAPI):")
    print(json.dumps(scraped_jobs, indent=2))
