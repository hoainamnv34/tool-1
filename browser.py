import time
import logging
from utils import Utils
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import random
from config import config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Browser:
    """Class to manage Chrome browser with custom profile"""
    
    def __init__(self, profile_path=None, headless=False):
        """
        Initialize browser with custom profile
        
        Args:
            profile_path (str): Path to Chrome profile directory
            headless (bool): Run browser in headless mode
        """
        self.profile_path = profile_path or config.CHROME_PROFILE_PATH
        self.headless = headless or config.HEADLESS_MODE
        self.driver = None
        
    def setup_driver(self):
        """Setup Chrome driver with custom options"""
        chrome_options = Options()
        
        # Use custom profile
        chrome_options.add_argument(f'--user-data-dir={self.profile_path}')
        chrome_options.add_argument('--profile-directory=Default')
        
        # Additional options for better performance and stealth
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Random user agent
        user_agent = random.choice(config.USER_AGENTS)
        chrome_options.add_argument(f'user-agent={user_agent}')
        
        # Window size
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--start-maximized')
        
        # Disable notifications
        chrome_options.add_argument('--disable-notifications')
        
        # Language VN
        chrome_options.add_argument('--lang=vi-VN')
        # chrome_options.add_argument('--lang=zh-CN')
        
        if self.headless:
            chrome_options.add_argument('--headless=new')
            chrome_options.add_argument('--disable-gpu')
        
        # Additional performance options
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        try:
            # Get chromedriver path and verify
            chromedriver_path = ChromeDriverManager().install()
            
            # Make sure it's executable
            import os
            import stat
            os.chmod(chromedriver_path, os.stat(chromedriver_path).st_mode | stat.S_IEXEC)
            
            service = Service(chromedriver_path)
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Set timeouts
            self.driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
            self.driver.implicitly_wait(config.WAIT_TIMEOUT)
            
            # Execute CDP commands to prevent detection
            self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {
                "userAgent": user_agent
            })
            self.driver.execute_script(
                "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
            )
            
            logger.info(f"Browser initialized successfully with profile: {self.profile_path}")
            return self.driver
            
        except Exception as e:
            logger.error(f"Failed to initialize browser: {e}")
            raise
    
    def get_driver(self):
        """Get or create driver instance"""
        if self.driver is None:
            self.setup_driver()
        return self.driver
    
    def quit(self):
        """Close browser"""
        if self.driver:
            self.driver.quit()
            logger.info("Browser closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self.setup_driver()
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.quit()


class BaseCrawler:
    """Base class for crawling"""
    
    def __init__(self, browser: Browser = None, urls : list[str] = None):
        """
        Initialize crawler
        
        Args:
            browser (Browser): Browser instance
            urls (list): List of URLs product to crawl
        """
        self.browser = browser or Browser()
        self.driver = None
        self.urls = urls or []
        
    def start(self):
        """Start the browser"""
        self.driver = self.browser.get_driver()
        return self
    
    def stop(self):
        """Stop the browser"""
        self.browser.quit()
    
    def set_urls(self, filepath, column_name='宝贝链接'):
        """
        Set URLs from file
        
        Args:
            filepath (str): Path to excel file
        """
        
        self.urls = Utils.get_data_in_excel_column(filepath, column_name)
    
    def get_urls(self):
        """
        Get list of URLs
        
        Returns:
            list: List of URLs
        """
        return self.urls

    def navigate_to(self, url):
        """
        Navigate to URL
        
        Args:
            url (str): URL to navigate to
        """
        try:
            logger.info(f"Navigating to: {url}")
            self.driver.get(url)
            # self.random_delay(2, 4)
        except Exception as e:
            logger.error(f"Failed to navigate to {url}: {e}")
            raise
    
    def wait_for_element(self, by, value, timeout=None) -> WebDriverWait:
        """
        Wait for element to be present
        
        Args:
            by: Selenium By locator
            value: Locator value
            timeout: Wait timeout in seconds
            
        Returns:
            WebElement or None
        """
        timeout = timeout or config.WAIT_TIMEOUT
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except TimeoutException:
            logger.warning(f"Element not found: {by}={value}")
            return None
    
    def wait_for_elements(self, by, value, timeout=None) -> list[WebDriverWait]:
        """
        Wait for elements to be present
        
        Args:
            by: Selenium By locator
            value: Locator value
            timeout: Wait timeout in seconds
            
        Returns:
            List of WebElements
        """
        timeout = timeout or config.WAIT_TIMEOUT
        try:
            elements = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_all_elements_located((by, value))
            )
            return elements
        except TimeoutException:
            logger.warning(f"Elements not found: {by}={value}")
            return []
    
    def random_delay(self, min_seconds=1, max_seconds=3):
        """
        Random delay to simulate human behavior
        
        Args:
            min_seconds (float): Minimum delay
            max_seconds (float): Maximum delay
        """
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def scroll_page(self, scroll_pause_time=2):
        """
        Scroll page to load dynamic content
        
        Args:
            scroll_pause_time (float): Pause time between scrolls
        """
        # Get scroll height
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        
        while True:
            # Scroll down to bottom
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            
            # Wait to load page
            time.sleep(scroll_pause_time)
            
            # Calculate new scroll height and compare with last scroll height
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
    
    def take_screenshot(self, filename):
        """
        Take screenshot
        
        Args:
            filename (str): Screenshot filename
        """
        try:
            filepath = config.OUTPUT_DIR / filename
            self.driver.save_screenshot(str(filepath))
            logger.info(f"Screenshot saved: {filepath}")
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
    
    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()
