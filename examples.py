"""
Example usage of 1688 Crawler
"""

import time
from browser import Browser
from crawler import Crawler1688
from utils import Utils


def example_1_basic_search():
    """Example 1: Basic product search"""
    print("\n=== Example 1: Basic Product Search ===\n")
    
    # Create browser with custom profile
    browser = Browser(
        profile_path='./chrome_profile',
        headless=False  # Set to True for headless mode
    )
    
    # Create crawler
    crawler = Crawler1688(browser)
    
    # Use context manager for automatic cleanup
    with crawler:
        # Search for products
        products = crawler.search_products(
            keyword='手机壳',  # Phone cases
            max_pages=2
        )
        
        print(f"Found {len(products)} products")
        
        # Export to CSV
        crawler.export_data(format_type='csv', filename_prefix='phone_cases')


def example_2_multiple_searches():
    """Example 2: Multiple searches"""
    print("\n=== Example 2: Multiple Searches ===\n")
    
    keywords = ['耳机', '充电器', '数据线']  # Headphones, Chargers, Data cables
    
    with Crawler1688() as crawler:
        for keyword in keywords:
            print(f"\nSearching for: {keyword}")
            
            products = crawler.search_products(keyword=keyword, max_pages=1)
            
            if products:
                crawler.export_data(
                    format_type='excel',
                    filename_prefix=f'1688_{keyword}'
                )
            
            # Clear data for next search
            crawler.clear_data()


def example_3_product_detail():
    """Example 3: Scrape product detail page"""
    print("\n=== Example 3: Product Detail ===\n")
    
    product_url = 'https://detail.1688.com/offer/123456789.html'  # Replace with actual URL
    
    with Crawler1688() as crawler:
        # Scrape product detail
        detail = crawler.scrape_product_detail(product_url)
        
        if detail:
            print(f"Product: {detail.get('title')}")
            print(f"Price: {detail.get('price_range')}")
            print(f"Description: {detail.get('description', 'N/A')[:100]}...")


def example_4_custom_browser_settings():
    """Example 4: Custom browser settings"""
    print("\n=== Example 4: Custom Browser Settings ===\n")
    
    # Create browser with custom settings
    browser = Browser(
        profile_path='./my_custom_profile',
        headless=True  # Run in headless mode
    )
    
    # Create crawler
    crawler = Crawler1688(browser)
    
    with crawler:
        # Take screenshot of homepage
        crawler.navigate_to('https://www.1688.com')
        crawler.take_screenshot('1688_homepage.png')
        
        # Search products
        products = crawler.search_products('电脑包', max_pages=1)
        
        # Export to JSON
        crawler.export_data(format_type='json')


def example_5_advanced_usage():
    """Example 5: Advanced usage with error handling"""
    print("\n=== Example 5: Advanced Usage ===\n")
    
    try:
        browser = Browser()
        crawler = Crawler1688(browser)
        
        with crawler:
            # Search products
            products = crawler.search_products(
                keyword='背包',  # Backpacks
                max_pages=3
            )
            
            if not products:
                print("No products found!")
                return
            
            print(f"\nTotal products: {len(products)}")
            
            # Export to multiple formats
            crawler.export_data(format_type='csv', filename_prefix='backpacks')
            crawler.export_data(format_type='excel', filename_prefix='backpacks')
            crawler.export_data(format_type='json', filename_prefix='backpacks')
            
            # Print statistics
            print("\n=== Statistics ===")
            print(f"Products with price: {sum(1 for p in products if p.get('price') != 'N/A')}")
            print(f"Products with seller: {sum(1 for p in products if p.get('seller') != 'N/A')}")
            
    except Exception as e:
        print(f"Error occurred: {e}")


def example_6_simple_test():
    """Example 6: Simple browser test"""
    print("\n=== Example 6: Simple Browser Test ===\n")
    
    print("Initializing browser... (tải ChromeDriver)")
    with Browser(headless=False) as driver:
        print("✓ Browser initialized successfully")
        driver.get('https://www.example.com')
        print(f"✓ Page title: {driver.title}")
        # 
        input("Press Enter to close the browser...")


def example_7_open_product_page():
    """Example 7: Open product page from URL list"""
    print("\n=== Example 7: Open Product Pages from URL List ===\n")
    
    # Create browser
    browser = Browser(
        profile_path='./chrome-profile',
        headless=False
    )
    
    # Set URLs from Excel file
    url_file = '/home/namvh/work/tool_1/data/input/input2.xlsx'  # Replace with actual file path
    
    
    
    
    with Crawler1688(browser) as crawler:
        crawler.set_urls(url_file)

        urls = crawler.get_urls()

        print(f"Loaded {len(urls)} URLs from file.")

        print(urls[0])
        crawler.navigate_to(urls[0])  # Just open the first URL for demonstration

        crawler.click_download_image_button()


        input("Press Enter to close the browser...")
        # for url in urls:
        #     print(f"\nOpening product page: {url}")
        #     crawler.navigate_to(url)
        #     time.sleep(2)  # Wait for page to load
        #     print(f"✓ Page title: {crawler.driver.title}")


if __name__ == '__main__':
    # Run examples
    print("1688 Crawler Examples")
    print("=" * 50)
    
    # Uncomment the example you want to run
    
    # example_1_basic_search()
    # example_2_multiple_searches()
    # example_3_product_detail()
    # example_4_custom_browser_settings()
    # example_5_advanced_usage()
    # example_6_simple_test()  # Start with simple test
    # data = Utils.get_data_in_excel_column('/home/namvh/work/tool_1/data/input/input2.xlsx', '宝贝链接')  # Example utility function usage
    # print(data)  # Print first row of data
    example_7_open_product_page()