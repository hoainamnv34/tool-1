"""
Cấu hình toàn project
"""

import os
import sys

class Config:
    """
    Lớp cấu hình toàn cục cho project
    """
    def __init__(self):
        # Determine base directory
        # When frozen (built as exe), use the directory where the exe is located
        # When running as script, use the script's directory
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            base_dir = os.path.dirname(sys.executable)
        else:
            # Running as script
            base_dir = os.path.dirname(os.path.abspath(__file__))

        # Load environment variables từ env.txt file
        env_file_path = os.path.join(base_dir, "env.txt")
        environ={}
        if os.path.exists(env_file_path):
            with open(env_file_path, "r") as env_file:
                for line in env_file:
                    key, _, value = line.strip().partition("=")
                    if key and value:
                        environ[key] = value
    
    
        # Chrome settings
        self.CHROME_PROFILE_PATH =os.path.join(base_dir, "chrome-profile")
        self.HEADLESS_MODE = environ.get('HEADLESS_MODE', 'False').lower() == 'true'

        # 1688 settings
        self.BASE_URL = environ.get('BASE_URL', 'https://www.1688.com')
        
        # Timeout settings (increased for heavy pages)
        self.PAGE_LOAD_TIMEOUT = int(os.getenv('PAGE_LOAD_TIMEOUT', '120'))  # 2 minutes
        self.WAIT_TIMEOUT = int(os.getenv('WAIT_TIMEOUT', '30'))
        self.SCRIPT_TIMEOUT = int(os.getenv('SCRIPT_TIMEOUT', '60'))  # 1 minute

        # Input settings
        self.INPUT_DIR = os.path.join(base_dir, "data", "input")

        # Output settings
        self.OUTPUT_DIR = os.path.join(base_dir, "data", "output")
        self.OUTPUT_FORMAT = environ.get('OUTPUT_FORMAT', 'csv')


        # User agents
        self.USER_AGENTS = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]

        # Tạo thư mục nếu chưa có
        os.makedirs(self.INPUT_DIR, exist_ok=True)
        os.makedirs(self.OUTPUT_DIR, exist_ok=True)

config=Config()