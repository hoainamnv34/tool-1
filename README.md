# 1688 Crawler - Web Scraping Tool

Công cụ crawl dữ liệu sản phẩm từ 1688.com sử dụng Selenium với Chrome profile riêng biệt.

## Tính năng

- ✅ Sử dụng Selenium để giả lập thao tác người dùng
- ✅ Chrome profile riêng để lưu cookie và session
- ✅ Tìm kiếm sản phẩm theo từ khóa
- ✅ Crawl nhiều trang kết quả
- ✅ Trích xuất thông tin chi tiết sản phẩm
- ✅ Xuất dữ liệu ra CSV, Excel, JSON
- ✅ Anti-detection: user agent ngẫu nhiên, delay giống người dùng
- ✅ Hỗ trợ chế độ headless
- ✅ Logging đầy đủ

## Cài đặt

### 1. Clone hoặc download project

```bash
cd /home/namvh/work/tool_1
```

### 2. Tạo môi trường ảo Python (khuyến nghị)

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# hoặc
venv\Scripts\activate  # Windows
```

### 3. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 4. Cấu hình

Tạo file `.env` từ template:

```bash
cp .env.example .env
```

Chỉnh sửa file `.env` theo nhu cầu:

```
CHROME_PROFILE_PATH=./chrome_profile
HEADLESS_MODE=False
WAIT_TIMEOUT=10
OUTPUT_DIR=./output
OUTPUT_FORMAT=csv
```

## Sử dụng

### Cách 1: Sử dụng command line

```bash
# Tìm kiếm cơ bản
python main.py -k "手机壳"

# Tìm kiếm nhiều trang
python main.py -k "耳机" -p 3

# Xuất ra Excel
python main.py -k "充电器" -f excel

# Chạy ở chế độ headless
python main.py -k "数据线" --headless

# Sử dụng Chrome profile tùy chỉnh
python main.py -k "背包" --profile ./my_profile

# Xem thêm options
python main.py --help
```

### Cách 2: Sử dụng trong Python code

```python
from browser import Browser
from crawler import Crawler1688

# Tạo browser với profile riêng
browser = Browser(
    profile_path='./chrome_profile',
    headless=False
)

# Tạo crawler
crawler = Crawler1688(browser)

# Sử dụng context manager
with crawler:
    # Tìm kiếm sản phẩm
    products = crawler.search_products(
        keyword='手机壳',
        max_pages=2
    )

    # Xuất dữ liệu
    crawler.export_data(format_type='csv')
```

### Cách 3: Xem các ví dụ

```bash
python examples.py
```

## Cấu trúc Project

```
tool_1/
├── main.py              # Script chính
├── browser.py           # Quản lý browser và Selenium
├── crawler.py           # Logic crawl dữ liệu
├── utils.py             # Utilities (export data)
├── config.py            # Cấu hình
├── examples.py          # Các ví dụ sử dụng
├── requirements.txt     # Python dependencies
├── .env.example         # Template cấu hình
├── .gitignore          # Git ignore
├── chrome_profile/      # Chrome profile (tự động tạo)
├── output/             # Thư mục output (tự động tạo)
└── README.md           # Tài liệu này
```

## Các tính năng chính

### 1. Browser Management (`browser.py`)

- **Browser class**: Quản lý Chrome browser với profile riêng
- **BaseCrawler class**: Class cơ sở cho crawler với các tính năng:
  - Chờ elements load
  - Scroll trang
  - Random delay (giống người dùng)
  - Chụp screenshot
  - Anti-detection

### 2. Crawler (`crawler.py`)

- **Crawler1688 class**: Crawler chuyên biệt cho 1688.com
  - Tìm kiếm sản phẩm
  - Crawl nhiều trang
  - Trích xuất thông tin: title, price, seller, MOQ, URL, image
  - Crawl trang chi tiết sản phẩm
  - Xuất dữ liệu

### 3. Data Export (`utils.py`)

- **DataExporter class**: Xuất dữ liệu ra nhiều format
  - CSV (với UTF-8 BOM)
  - Excel (.xlsx)
  - JSON
  - Tự động thêm timestamp vào filename

## Lưu ý quan trọng

### 1. Chrome Profile

Chrome profile được lưu tại `./chrome_profile/` và giúp:

- Lưu cookies và session
- Lưu lịch sử đăng nhập
- Tránh bị phát hiện là bot

### 2. Anti-Detection

Tool sử dụng các kỹ thuật anti-detection:

- User agent ngẫu nhiên
- Disable automation flags
- Random delays giữa các thao tác
- Scroll trang tự nhiên
- Override navigator.webdriver

### 3. Selectors

**Quan trọng**: CSS selectors trong code có thể cần cập nhật nếu 1688.com thay đổi cấu trúc HTML. Các selector cần kiểm tra:

- Search box: `input[type="text"]`
- Product cards: `.sa-offer-item, .offering-item, .sw-offer-item`
- Product title: `.title, .offer-title`
- Price: `.price, .offer-price`
- Seller: `.company-name, .shop-name`

### 4. Rate Limiting

Để tránh bị block:

- Sử dụng random delays
- Không crawl quá nhanh
- Sử dụng Chrome profile để maintain session
- Có thể cần đăng nhập thủ công lần đầu

## Troubleshooting

### Lỗi ChromeDriver

```bash
# Cài đặt lại webdriver-manager
pip install --upgrade webdriver-manager
```

### Không tìm thấy elements

- Kiểm tra và cập nhật CSS selectors
- Tăng WAIT_TIMEOUT trong .env
- Chạy ở chế độ không headless để debug

### Bị block bởi 1688

- Sử dụng Chrome profile và đăng nhập thủ công
- Giảm tốc độ crawl (tăng delays)
- Sử dụng proxy (cần tự implement)

## Development

### Thêm tính năng mới

1. Extend `BaseCrawler` hoặc `Crawler1688`
2. Thêm methods mới
3. Update examples.py

### Testing

```python
# Test browser setup
from browser import Browser
with Browser() as driver:
    driver.get('https://www.1688.com')
    print(driver.title)
```

## Legal Notice

⚠️ **Lưu ý pháp lý**:

- Tool này chỉ dành cho mục đích học tập và nghiên cứu
- Tuân thủ Terms of Service của 1688.com
- Không crawl quá nhiều dữ liệu
- Tôn trọng robots.txt
- Sử dụng có trách nhiệm

## License

MIT License

## Tác giả

Created for educational purposes.

## Support

Nếu gặp vấn đề:

1. Kiểm tra logs trong `crawler.log`
2. Chạy với mode không headless để debug
3. Cập nhật CSS selectors nếu cần
4. Kiểm tra kết nối internet và 1688.com

## Changelog

### v1.0.0 (2026-02-02)

- Initial release
- Basic crawling functionality
- Chrome profile support
- Multiple export formats
- Anti-detection features
