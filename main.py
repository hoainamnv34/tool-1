#!/usr/bin/env python3
"""
1688.com Crawler
Main script to crawl data from 1688.com using Selenium with custom Chrome profile
"""

import logging
import argparse
from browser import Browser
from crawler import Crawler1688
import config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('crawler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='1688.com Product Crawler')
    parser.add_argument('-k', '--keyword', type=str, required=True, help='Search keyword')
    parser.add_argument('-p', '--pages', type=int, default=1, help='Number of pages to scrape')
    parser.add_argument('-f', '--format', type=str, default='csv', choices=['csv', 'excel', 'json'], 
                        help='Output format')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--profile', type=str, help='Chrome profile path')
    
    args = parser.parse_args()
    
    logger.info("=" * 50)
    logger.info("Starting 1688 Crawler")
    logger.info(f"Keyword: {args.keyword}")
    logger.info(f"Pages: {args.pages}")
    logger.info(f"Output format: {args.format}")
    logger.info("=" * 50)
    
    try:
        # Create browser instance
        browser = Browser(
            profile_path=args.profile,
            headless=args.headless
        )
        
        # Create crawler instance
        crawler = Crawler1688(browser)
        
        # Start crawling
        with crawler:
            # Search products
            products = crawler.search_products(
                keyword=args.keyword,
                max_pages=args.pages
            )
            
            # Log results
            logger.info(f"\nTotal products found: {len(products)}")
            
            # Export data
            if products:
                output_file = crawler.export_data(
                    format_type=args.format,
                    filename_prefix=f'1688_{args.keyword}'
                )
                
                if output_file:
                    logger.info(f"Data exported successfully to: {output_file}")
                    
                    # Print sample data
                    logger.info("\nSample products (first 5):")
                    for i, product in enumerate(products[:5], 1):
                        logger.info(f"\n{i}. {product.get('title', 'N/A')}")
                        logger.info(f"   Price: {product.get('price', 'N/A')}")
                        logger.info(f"   Seller: {product.get('seller', 'N/A')}")
                        logger.info(f"   URL: {product.get('url', 'N/A')}")
                else:
                    logger.error("Failed to export data")
            else:
                logger.warning("No products found")
        
        logger.info("\n" + "=" * 50)
        logger.info("Crawler finished successfully")
        logger.info("=" * 50)
        
    except KeyboardInterrupt:
        logger.info("\nCrawler interrupted by user")
    except Exception as e:
        logger.error(f"Crawler failed with error: {e}", exc_info=True)
        raise


if __name__ == '__main__':
    main()
