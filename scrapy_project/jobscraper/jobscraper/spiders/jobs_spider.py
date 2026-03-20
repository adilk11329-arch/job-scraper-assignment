import scrapy
from scrapy_playwright.page import PageMethod


class JobsSpider(scrapy.Spider):
    """
    Spider for scraping job listings from Greenhouse.io powered job boards.
    Uses Playwright for JavaScript rendering to handle dynamic content.
    """

    name = "jobs"  # Spider name for running: scrapy crawl jobs
    allowed_domains = ["job-boards.greenhouse.io"]  # Restrict to Greenhouse domains

    # Start URLs - Greenhouse job board pages
    start_urls = [
        "https://job-boards.greenhouse.io/remotecom",  # Example: Remote.com jobs
        # Add more Greenhouse job boards here as needed
        # "https://job-boards.greenhouse.io/companyname",
    ]

    def start_requests(self):
        """
        Override start_requests to use Playwright for initial page loads.
        This ensures JavaScript content is rendered before scraping.
        """
        for url in self.start_urls:
            self.logger.info(f"Starting Playwright request for: {url}")
            yield scrapy.Request(
                url,
                callback=self.parse,
                meta={
                    "playwright": True,  # Enable Playwright for this request
                    "playwright_page_methods": [
                        # Wait for job listings to load (adjust selector if needed)
                        PageMethod("wait_for_selector", "a[href*='/jobs/']", timeout=10000),
                        # Optional: Scroll to load more jobs if needed
                        # PageMethod("evaluate", "window.scrollTo(0, document.body.scrollHeight)"),
                        # PageMethod("wait_for_timeout", 2000),  # Wait for dynamic content
                    ],
                },
            )

    def parse(self, response):
        """
        Parse the main job listings page to extract individual job URLs.
        Handles pagination and dynamic loading.
        """
        # Extract all job detail page links
        job_links = response.css('a[href*="/jobs/"]::attr(href)').getall()
        self.logger.info(f"Found {len(job_links)} job links on {response.url}")

        # Follow each job link with Playwright to render the detail page
        for link in job_links:
            # Make link absolute if it's relative
            absolute_link = response.urljoin(link)
            self.logger.debug(f"Following job link: {absolute_link}")

            yield response.follow(
                absolute_link,
                callback=self.parse_job,
                meta={
                    "playwright": True,  # Enable Playwright for job detail pages
                    "playwright_page_methods": [
                        # Wait for job content to load
                        PageMethod("wait_for_selector", "h1, .job-title, [class*='opening']", timeout=10000),
                        # Optional: Wait a bit more for dynamic content
                        PageMethod("wait_for_timeout", 1000),
                    ],
                },
            )

        # Handle pagination - look for "Load More" button or next page link
        # Greenhouse often uses "Load More" buttons that load more jobs via JS
        load_more_selectors = [
            'a[href*="load_more"]',
            'button[class*="load-more"]',
            '[data-testid*="load-more"]',
            'a.next::attr(href)',
            'a[href*="page"]'
        ]

        for selector in load_more_selectors:
            next_page = response.css(selector).get()
            if next_page:
                self.logger.info(f"Found pagination: {next_page}")
                yield response.follow(
                    next_page,
                    callback=self.parse,
                    meta={
                        "playwright": True,
                        "playwright_page_methods": [
                            PageMethod("wait_for_selector", "a[href*='/jobs/']", timeout=10000),
                        ],
                    },
                )
                break  # Only follow one pagination link per page

    def parse_job(self, response):
        """
        Parse individual job detail pages to extract structured job data.
        """
        def clean_text(text):
            """
            Clean text by removing extra whitespace and unwanted placeholders.
            """
            if text:
                # Remove extra whitespace and normalize
                cleaned = ' '.join(text.split())
                # Remove common placeholders like "Select..." or empty strings
                if cleaned.lower().startswith('select') or len(cleaned.strip()) < 10:
                    return None
                return cleaned
            return None

        # Extract job title - try multiple selectors for Greenhouse pages
        job_title_selectors = [
            'h1[class*="opening-title"]::text',
            'h1.job-title::text',
            'h1::text',
            '.opening-title::text'
        ]

        job_title = None
        for selector in job_title_selectors:
            job_title = response.css(selector).get()
            if job_title:
                job_title = clean_text(job_title)
                break

        # Extract company name
        company_selectors = [
            'div[class*="company"]::text',
            'span.company::text',
            '.company-name::text',
            '[class*="company"]::text'
        ]

        company = None
        for selector in company_selectors:
            company = response.css(selector).get()
            if company:
                company = clean_text(company)
                break

        # If company not found, try to extract from URL or page title
        if not company:
            # Extract from URL path (e.g., remotecom from greenhouse.io/remotecom)
            url_parts = response.url.split('/')
            if len(url_parts) > 3:
                company = url_parts[3].replace('-', ' ').title()
            else:
                company = "Unknown Company"

        # Extract location
        location_selectors = [
            'div[class*="location"]::text',
            'span.location::text',
            '.job-location::text',
            '[class*="location"]::text'
        ]

        location = None
        for selector in location_selectors:
            location = response.css(selector).get()
            if location:
                location = clean_text(location)
                break

        # Default to "Remote" if no location found (common for remote jobs)
        if not location:
            location = "Remote"

        # Extract job description - try multiple selectors
        description_selectors = [
            'div[class*="content"]',
            '.job-description',
            '[class*="description"]',
            'main',
            '.main-content'
        ]

        description = None
        for selector in description_selectors:
            description_parts = response.css(f'{selector} *::text').getall()
            if description_parts:
                description = ' '.join(description_parts).strip()
                description = clean_text(description)
                if description and len(description) > 50:  # Ensure meaningful content
                    break

        # Get the job URL
        url = response.url

        # Validate that we have minimum required data
        if job_title and description:
            self.logger.info(f"Successfully scraped job: {job_title}")
            yield {
                'job_title': job_title,
                'company': company,
                'location': location,
                'description': description,
                'url': url
            }
        else:
            self.logger.warning(f"Skipping incomplete job at {url} - missing title or description")
            self.logger.debug(f"Title: {job_title}, Description length: {len(description or '')}")