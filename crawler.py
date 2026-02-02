import logging
from pathlib import Path
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from browser import BaseCrawler
from utils import DataExporter
import config

logger = logging.getLogger(__name__)


class Crawler1688(BaseCrawler):
    """Crawler specifically for 1688.com"""
    
    def __init__(self, browser=None, urls=None):
        """Initialize 1688 crawler"""
        super().__init__(browser, urls)
        self.exporter = DataExporter()
        self.data = []
    
    


    
    def search_products(self, keyword, max_pages=1):
        """
        Search for products on 1688
        
        Args:
            keyword (str): Search keyword
            max_pages (int): Maximum number of pages to scrape
            
        Returns:
            list: List of product data
        """
        logger.info(f"Searching for: {keyword}")
        
        # Navigate to 1688 homepage
        self.navigate_to(config.BASE_URL)
        self.random_delay(2, 4)
        
        # Find search box and enter keyword
        try:
            search_box = self.wait_for_element(By.CSS_SELECTOR, 'input[type="text"]')
            if search_box:
                search_box.clear()
                search_box.send_keys(keyword)
                self.random_delay(1, 2)
                search_box.send_keys(Keys.RETURN)
                self.random_delay(3, 5)
                
                # Scrape multiple pages
                for page in range(1, max_pages + 1):
                    logger.info(f"Scraping page {page}/{max_pages}")
                    self.scrape_search_results()
                    
                    if page < max_pages:
                        if not self.go_to_next_page():
                            break
                        
        except Exception as e:
            logger.error(f"Failed to search products: {e}")
        
        return self.data
    
    def scrape_search_results(self):
        """Scrape product information from search results"""
        try:
            # Wait for product cards to load
            self.random_delay(2, 3)
            
            # Scroll to load more products
            self.scroll_page(scroll_pause_time=2)
            
            # Find product cards - adjust selectors based on actual 1688 structure
            products = self.driver.find_elements(By.CSS_SELECTOR, '.sa-offer-item, .offering-item, .sw-offer-item')
            
            logger.info(f"Found {len(products)} products on page")
            
            for idx, product in enumerate(products):
                try:
                    product_data = self.extract_product_info(product)
                    if product_data:
                        self.data.append(product_data)
                        logger.debug(f"Extracted product {idx + 1}: {product_data.get('title', 'N/A')}")
                except Exception as e:
                    logger.warning(f"Failed to extract product {idx + 1}: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"Failed to scrape search results: {e}")
    
    def extract_product_info(self, element):
        """
        Extract product information from element
        
        Args:
            element: Selenium WebElement
            
        Returns:
            dict: Product data
        """
        product_data = {}
        
        try:
            # Title - adjust selectors based on actual page structure
            try:
                title = element.find_element(By.CSS_SELECTOR, '.title, .offer-title, a[title]').text
                product_data['title'] = title.strip()
            except:
                product_data['title'] = 'N/A'
            
            # Price
            try:
                price = element.find_element(By.CSS_SELECTOR, '.price, .offer-price, .sale-price').text
                product_data['price'] = price.strip()
            except:
                product_data['price'] = 'N/A'
            
            # Seller/Company
            try:
                seller = element.find_element(By.CSS_SELECTOR, '.company-name, .shop-name, .seller-name').text
                product_data['seller'] = seller.strip()
            except:
                product_data['seller'] = 'N/A'
            
            # Sales/MOQ
            try:
                moq = element.find_element(By.CSS_SELECTOR, '.moq, .start-quantity').text
                product_data['moq'] = moq.strip()
            except:
                product_data['moq'] = 'N/A'
            
            # Product URL
            try:
                url = element.find_element(By.CSS_SELECTOR, 'a').get_attribute('href')
                product_data['url'] = url
            except:
                product_data['url'] = 'N/A'
            
            # Image URL
            try:
                img = element.find_element(By.CSS_SELECTOR, 'img')
                img_url = img.get_attribute('src') or img.get_attribute('data-src')
                product_data['image_url'] = img_url
            except:
                product_data['image_url'] = 'N/A'
            
            return product_data
            
        except Exception as e:
            logger.warning(f"Failed to extract complete product info: {e}")
            return None
    
    def go_to_next_page(self):
        """
        Navigate to next page
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Find next page button - adjust selector based on actual page structure
            next_button = self.driver.find_elements(By.CSS_SELECTOR, '.next, .fui-paging-next, a[aria-label="Next"]')
            
            if next_button and next_button[0].is_enabled():
                next_button[0].click()
                self.random_delay(3, 5)
                return True
            else:
                logger.info("No more pages available")
                return False
                
        except Exception as e:
            logger.error(f"Failed to go to next page: {e}")
            return False
    
    def scrape_product_detail(self, product_url):
        """
        Scrape detailed product information
        
        Args:
            product_url (str): Product detail page URL
            
        Returns:
            dict: Detailed product data
        """
        logger.info(f"Scraping product detail: {product_url}")
        
        try:
            self.navigate_to(product_url)
            self.random_delay(3, 5)
            
            # Wait for product detail to load
            self.wait_for_element(By.CSS_SELECTOR, '.detail-info, .product-info')
            
            product_detail = {}
            
            # Extract detailed information - adjust selectors
            try:
                title = self.driver.find_element(By.CSS_SELECTOR, '.product-title, h1').text
                product_detail['title'] = title.strip()
            except:
                product_detail['title'] = 'N/A'
            
            try:
                price_range = self.driver.find_element(By.CSS_SELECTOR, '.price-range, .price-list').text
                product_detail['price_range'] = price_range.strip()
            except:
                product_detail['price_range'] = 'N/A'
            
            try:
                description = self.driver.find_element(By.CSS_SELECTOR, '.description, .detail-desc').text
                product_detail['description'] = description.strip()
            except:
                product_detail['description'] = 'N/A'
            
            # Get all images
            try:
                images = self.driver.find_elements(By.CSS_SELECTOR, '.product-image img, .gallery-img')
                image_urls = [img.get_attribute('src') or img.get_attribute('data-src') for img in images]
                product_detail['images'] = image_urls
            except:
                product_detail['images'] = []
            
            product_detail['url'] = product_url
            
            return product_detail
            
        except Exception as e:
            logger.error(f"Failed to scrape product detail: {e}")
            return None
    
    def export_data(self, format_type=None, filename_prefix='1688_products'):
        """
        Export scraped data
        
        Args:
            format_type (str): Export format (csv, excel, json)
            filename_prefix (str): Filename prefix
            
        Returns:
            str: File path
        """
        if not self.data:
            logger.warning("No data to export")
            return None
        
        logger.info(f"Exporting {len(self.data)} products")
        return self.exporter.export(self.data, format_type, filename_prefix)
    
    def clear_data(self):
        """Clear collected data"""
        self.data = []
        logger.info("Data cleared")
    

    def click_download_image_button(self):
        """
        Find and click the download product image button
        Button HTML: <div class="download-btn">...</div>
        
        Returns:
            bool: True if button was clicked, False otherwise
        """
        try:
            # Try different selectors for download button
            selectors = [
                '.download-btn',  # 
                'div.download-btn',  # Div with download-Class selectorbtn class
                "//div[@class='download-btn']",  # XPath
                "//span[contains(text(), 'Tải xuống hình ảnh')]",  # XPath text search
            ]
            
            download_btn = None
            
            for selector in selectors:
                try:
                    if selector.startswith('//'):
                        # XPath selector
                        download_btn = self.driver.find_element(By.XPATH, selector)
                    else:
                        # CSS selector
                        download_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                    
                    if download_btn:
                        logger.info(f"Found download button using selector: {selector}")
                        break
                except:
                    continue
            
            if not download_btn:
                logger.warning("Download image button not found")
                return False
            
            # Scroll to button if needed
            self.driver.execute_script("arguments[0].scrollIntoView(true);", download_btn)
            self.random_delay(1, 2)
            
            # Try to click
            try:
                download_btn.click()
                logger.info("Successfully clicked download image button")
                self.random_delay(2, 3)
                return True
            except:
                # Try JavaScript click as fallback
                self.driver.execute_script("arguments[0].click();", download_btn)
                logger.info("Clicked download button using JavaScript")
                self.random_delay(2, 3)
                return True
                
        except Exception as e:
            logger.error(f"Failed to click download image button: {e}")
            return False
    
    def download_product_images(self, product_url, save_dir=None):
        """
        Navigate to product and download images
        
        Args:
            product_url (str): Product detail page URL
            save_dir (str): Directory to save images
            
        Returns:
            bool: True if successful
        """
        try:
            if save_dir is None:
                save_dir = config.OUTPUT_DIR / "images"
            else:
                save_dir = Path(save_dir)
            
            save_dir.mkdir(exist_ok=True)
            
            logger.info(f"Downloading images from: {product_url}")
            self.navigate_to(product_url)
            self.random_delay(3, 5)
            
            # Click download button
            if self.click_download_image_button():
                logger.info(f"Images download initiated, saving to: {save_dir}")
                return True
            else:
                logger.warning("Failed to click download button")
                return False
                
        except Exception as e:
            logger.error(f"Failed to download product images: {e}")
            return False
