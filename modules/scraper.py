import requests
from bs4 import BeautifulSoup
from modules.logger_config import setup_logger

logger = setup_logger('scraper', 'scraping.log')

def scrape_job_description(url):
    """Scrape job description from a URL using BeautifulSoup"""
    logger.info(f"Attempting to scrape {url}")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        logger.info(f"HTTP Status: {response.status_code}")
        
        if response.status_code != 200:
            logger.warning(f"Failed to fetch {url} with status {response.status_code}")
            return ""
            
        soup = BeautifulSoup(response.content, 'lxml')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
            
        text = soup.get_text(separator=' ', strip=True)
        
        # Basic cleanup
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        logger.info(f"Successfully scraped {len(text)} characters from {url}")
        return text
        
    except requests.exceptions.Timeout:
        logger.error(f"Timeout scraping {url}")
        return ""
    except Exception as e:
        logger.error(f"Error scraping {url}: {str(e)}", exc_info=True)
        return ""
