import scrapy

class JobSpider(scrapy.Spider):
    # Keep the old stand-by spider class as non-default to avoid conflicts.
    name = "jobs_old"
    allowed_domains = ["job-boards.greenhouse.io"]
    start_urls = [
        "https://job-boards.greenhouse.io/remotecom"  # Change to the company/job board main page
    ]

    def parse(self, response):
        # Extract all job links on the page
        job_links = response.css('a[href*="/jobs/"]::attr(href)').getall()
        for link in job_links:
            yield response.follow(link, callback=self.parse_job)

        # Pagination (if exists)
        next_page = response.css('a.next::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_job(self, response):
        def clean_text(text):
            if text:
                return ' '.join(text.split())
            return None

        # Job Title
        job_title = response.css('h1[class*="opening-title"]::text').get()
        if not job_title:  # fallback
            job_title = response.css('h1::text').get()

        # Company
        company = response.css('div[class*="company"]::text').get()
        if not company:
            company = "Remote"  # fallback

        # Location
        location = response.css('div[class*="location"]::text').get()
        if not location:
            location = response.css('span.location::text').get()

        # Description (cleaned)
        description_list = response.css('div[class*="content"] *::text').getall()
        description = ' '.join(description_list).strip()
        description = clean_text(description)

        # URL
        url = response.url

        yield {
            'job_title': clean_text(job_title),
            'company': clean_text(company),
            'location': clean_text(location),
            'description': description,
            'url': url
        }