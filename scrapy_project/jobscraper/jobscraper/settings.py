# Scrapy settings for jobscraper project
#
# This project uses Scrapy with Playwright for scraping dynamic JavaScript content from Greenhouse.io
#
# To run the spider:
# 1. Install dependencies: pip install scrapy scrapy-playwright playwright
# 2. Install Playwright browsers: playwright install
# 3. Run: scrapy crawl jobs -o data/final/jobs.csv
#
# For simplicity, this file contains only settings considered important or
# commonly used. You can find more settings consulting the documentation:
#
#     https://docs.scrapy.org/en/latest/topics/settings.html
#     https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
#     https://docs.scrapy.org/en/latest/topics/spider-middleware.html

import os

BOT_NAME = "jobscraper"

SPIDER_MODULES = ["jobscraper.spiders"]
NEWSPIDER_MODULE = "jobscraper.spiders"

ADDONS = {}

# Root directory of project (job_scraper_project)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
DATA_FINAL_PATH = os.path.join(PROJECT_ROOT, 'data', 'final')

# Ensure output directory exists
os.makedirs(DATA_FINAL_PATH, exist_ok=True)

# Crawl responsibly by identifying yourself (and your website) on the user-agent
USER_AGENT = "jobscraper (+http://www.yourdomain.com)"

# Obey robots.txt rules - set to True to respect website policies
ROBOTSTXT_OBEY = True

# Concurrency and throttling settings - keep low to avoid being blocked
CONCURRENT_REQUESTS = 1  # Limit concurrent requests
CONCURRENT_REQUESTS_PER_DOMAIN = 1  # One request per domain at a time
DOWNLOAD_DELAY = 1  # 1 second delay between requests

# Disable cookies (enabled by default) - enable for session management
COOKIES_ENABLED = True

# Disable Telnet Console (enabled by default)
#TELNETCONSOLE_ENABLED = False

# Override the default request headers:
DEFAULT_REQUEST_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "DNT": "1",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

# Enable or disable spider middlewares
# See https://docs.scrapy.org/en/latest/topics/spider-middleware.html
#SPIDER_MIDDLEWARES = {
#    "jobscraper.middlewares.JobscraperSpiderMiddleware": 543,
#}

# In this version of scrapy-playwright, middleware module is not used.
# Only configure download handlers for Playwright.
DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}

# Playwright settings for JavaScript rendering
PLAYWRIGHT_BROWSER_TYPE = "chromium"  # Use Chromium browser
PLAYWRIGHT_LAUNCH_OPTIONS = {
    "headless": True,  # Run in headless mode
    "args": [
        "--no-sandbox",
        "--disable-setuid-sandbox",
        "--disable-dev-shm-usage",
        "--disable-accelerated-2d-canvas",
        "--no-first-run",
        "--no-zygote",
        "--disable-gpu"
    ]
}
PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT = 30000  # 30 seconds timeout
PLAYWRIGHT_ABORT_REQUEST = lambda req: req.resource_type in ["image", "stylesheet", "font"]  # Block unnecessary resources

# Twisted reactor for async operations
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"

# Enable or disable extensions
# See https://docs.scrapy.org/en/latest/topics/extensions.html
#EXTENSIONS = {
#    "scrapy.extensions.telnet.TelnetConsole": None,
#}

# Configure item pipelines
# See https://docs.scrapy.org/en/latest/topics/item-pipeline.html
ITEM_PIPELINES = {
    "jobscraper.pipelines.DuplicatesPipeline": 300,  # Remove duplicate jobs
}

# Enable and configure the AutoThrottle extension (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/autothrottle.html
AUTOTHROTTLE_ENABLED = True
# The initial download delay
AUTOTHROTTLE_START_DELAY = 1
# The maximum download delay to be set in case of high latencies
AUTOTHROTTLE_MAX_DELAY = 10
# The average number of requests Scrapy should be sending in parallel to
# each remote server
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
# Enable showing throttling stats for every response received:
AUTOTHROTTLE_DEBUG = False

# Enable and configure HTTP caching (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html#httpcache-middleware-settings
#HTTPCACHE_ENABLED = True
#HTTPCACHE_EXPIRATION_SECS = 0
#HTTPCACHE_DIR = "httpcache"
#HTTPCACHE_IGNORE_HTTP_CODES = []
#HTTPCACHE_STORAGE = "scrapy.extensions.httpcache.FilesystemCacheStorage"

# Set settings whose default value is deprecated to a future-proof value
FEED_EXPORT_ENCODING = "utf-8"  # Ensure UTF-8 encoding for exports

# Feed exports - automatically export to CSV (absolute path to avoid ambiguity)
FEEDS = {
    os.path.join(DATA_FINAL_PATH, "jobs.csv"): {
        "format": "csv",
        "fields": ["job_title", "company", "location", "description", "url"],
        "overwrite": True,
    }
}
