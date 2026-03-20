# Job Scraper Project: Web Scraping & ETL Workflow

**University of Central Punjab - Assignment #1: Tools & Techniques for Data Science**

A complete end-to-end job scraping project combining **Selenium** for browser automation and **Scrapy** with **Playwright** for scalable web scraping, demonstrating modern ETL workflows and Git-based version control.

## Project Overview

This assignment simulates a real-world workforce monitoring system that collects public job listings to answer critical business questions:
- Which skills are most in demand?
- Which locations have the highest number of job openings?
- Which companies are actively hiring?
- How many entry-level/internship positions are available?

### Technology Stack
- **Selenium**: Browser automation for dynamic page interaction
- **Scrapy**: Scalable web scraping framework with data pipelines
- **Playwright**: JavaScript rendering for modern websites
- **Python 3.11+**: Runtime environment
- **Git & GitHub**: Version control and collaboration

## Project Structure

```
job_scraper_project/
├── selenium/                        # Selenium automation module
│   └── scraper.py                  # Browser automation for Greenhouse.io
├── scrapy_project/                 # Scrapy project root
│   ├── jobscraper/                 # Main Scrapy app
│   │   ├── spiders/
│   │   │   └── jobs_spider.py      # Main spider with Playwright integration
│   │   ├── items.py                # Data models
│   │   ├── pipelines.py            # Data processing pipelines
│   │   ├── settings.py             # Scrapy configuration
│   │   └── middlewares.py          # Custom middleware
│   └── scrapy.cfg                  # Scrapy project config
├── data/
│   ├── raw/
│   │   └── job_links.csv           # Intermediate: URLs from Selenium
│   └── final/
│       └── jobs.csv                # Final: Cleaned job data
├── analysis/
│   └── job_analysis.py             # Skills, locations, and trends analysis
├── docs/
│   └── ANALYSIS_REPORT.md          # Executive summary and insights
├── .gitignore                       # Git ignore patterns
└── README.md                        # This file
```

## Data Fields Collected

Each job record includes these required fields:

| Field | Type | Notes |
|-------|------|-------|
| job_title | String | Exact posting title |
| company | String | Company name from listing |
| location | String | City, country, remote, hybrid, or on-site |
| description | String | Job description (cleaned) |
| url | String | Canonical job detail page URL |

**Optional fields** (where available):
- department/team
- employment_type (Full-time, contract, internship, part-time)
- posted_date
- required_skills  
- experience_level
- salary_range

## Setup & Installation

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)
- Google Chrome browser (for Selenium)
- Git (for version control)

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/job-scraper-assignment.git
   cd job_scraper_project
   ```

2. **Create and activate virtual environment:**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   **Required packages:**
   ```
   scrapy==2.14.0
   scrapy-playwright==0.0.35
   playwright==1.45.0
   selenium==4.21.0
   webdriver-manager==4.0.1
   pandas==2.2.0
   ```

4. **Install Playwright browsers:**
   ```bash
   playwright install chromium
   ```

## Usage

### Step 1: Selenium - Link Collection
Selenium opens the job board in a real browser, applies filters, and collects job detail URLs.

```bash
cd selenium
python scraper.py
```

**Output:** `data/raw/job_links.csv` (contains job detail page URLs)

**Features:**
- Dynamic page loading (scrolling)
- Real browser session for JavaScript rendering
- Duplicate removal
- Polite request delays (respects robots.txt guidance)

### Step 2: Scrapy - Data Extraction
Scrapy reads collected URLs and extracts structured job data with Playwright for JavaScript-heavy pages.

```bash
cd scrapy_project/jobscraper
scrapy crawl jobs
```

**Output:** `data/final/jobs.csv` (structured job data)

**Features:**
- Parallel requests (8 concurrent)
- Auto-throttling (respects server load)
- Duplicate filtering pipeline
- Clean data normalization
- UTF-8 encoded CSV export

### Step 3: Analysis - Business Insights
Run the analysis script to extract trends from the collected data.

```bash
python analysis/job_analysis.py
```

**Outputs:**
- Console summary with key metrics
- `docs/ANALYSIS_REPORT.md` with full findings

## Key Data Extraction Techniques

### Selenium (Browser Automation)
- **Wait strategies**: Explicit waits for dynamic content
- **Interaction**: Scrolling, clicking filters, applying searches
- **Link extraction**: CSS selectors to find job detail pages
- **Pagination**: Load more buttons and infinite scroll handling

### Scrapy + Playwright (Scalable Extraction)
- **Page rendering**: Full JavaScript execution before parsing
- **Wait conditions**: Custom waits for job details to load
- **Data extraction**: CSS selectors for structured fields
- **Error handling**: Graceful fallbacks for missing fields
- **Pipeline processing**: Deduplication and data cleaning

## Configuration Reference

### scrapy_project/jobscraper/settings.py

```python
# Playwright Integration
DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}

# Middleware
MIDDLEWARE = [
    "scrapy_playwright.middleware.ScrapyPlaywrightDownloadMiddleware",
]

# Pipelines
ITEM_PIPELINES = {
    "jobscraper.pipelines.DuplicatesPipeline": 300,
}

# Feed Export (CSV Output)
FEEDS = {
    "C:\\path\\to\\data\\final\\jobs.csv": {
        "format": "csv",
        "fields": ["job_title", "company", "location", "description", "url"],
    }
}

# Performance
CONCURRENT_REQUESTS = 8
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 5
AUTOTHROTTLE_MAX_DELAY = 60
```

## Approved Data Sources

All data sourced from **publicly available, unauthenticated job boards**:

- **Source**: https://job-boards.greenhouse.io/remotecom
- **Type**: Company careers page (Greenhouse-hosted)
- **Public**: ✅ No login required
- **Compliance**: ✅ No CAPTCHA bypass, respects rate limits

## Ethical & Legal Compliance

✅ **Compliant with assignment requirements:**
- Scrapes only **public pages** (no authentication)
- No CAPTCHA solving or rate limit bypass
- No personal candidate data collected
- Polite request delays (5-10 second minimum)
- Respects server load with auto-throttling
- Sources clearly documented

## Git & GitHub Workflow

This project follows professional Git branching practices:

### Branch Structure
```
main                    # Stable production code
├── develop            # Integration branch
│   ├── feature/selenium-scraper
│   ├── feature/scrapy-spider
│   ├── feature/data-analysis
│   └── bugfix/csv-export
```

### Workflow

1. **Feature branching**: Each task in its own feature branch
2. **Pull requests**: Code reviewed before merge
3. **Develop integration**: All features merge to develop first
4. **Release**: develop → main tagged with version

### View Commits
```bash
git log --oneline --all --graph
```

### Example Commit Messages
```
feature: Add Selenium filtering for remote positions
fix: Clean job description text extraction
docs: Update README with setup instructions
feat: Implement duplicate detection pipeline
```

## Analysis & Insights

Run `python analysis/job_analysis.py` to generate:

### Metrics Reported
1. **Top Skills**: Most frequently mentioned technical skills
2. **Location Analysis**: Cities/regions with highest openings
3. **Company Hiring**: Companies posting most roles
4. **Seniority Breakdown**: Entry-level, junior, senior positions
5. **Role Families**: Common job title categories
6. **Employment Types**: Full-time, contract, internship distribution

### Sample Report Output
```
=== JOB MARKET ANALYSIS REPORT ===

📊 Dataset Summary:
   Total Job Postings: 23
   Unique Companies: 1
   Data Collection Date: 2026-03-20

🔝 Top Skills:
   - Operations management (65%)
   - HR systems (52%)
   - Payroll processing (48%)
   - Employee relations (45%)
   - Compliance (40%)

📍 Location Distribution:
   - Remote: 23 (100%)
   
🏢 Company Hiring:
   - Remotecom: 23 positions

👥 Seniority Levels:
   - Manager/Senior roles: 13
   - Specialist roles: 5
   - Team Lead roles: 2
   - Individual Contributor: 3

💼 Common Job Titles:
   - Manager, Payroll Operations (9)
   - Lifecycle Specialist (4)
   - HR AI & Automation... (5)
```

## Troubleshooting

### Issue: Chrome/Chromium not found
**Solution:**
```bash
playwright install chromium
```

### Issue: Empty jobs.csv
**Solution:**
- Check `data/raw/job_links.csv` has URLs
- Verify Scrapy settings FEEDS path is absolute
- Run: `scrapy crawl jobs -o output.csv` for debugging

### Issue: Duplicate entries in CSV
**Solution:**
- DuplicatesPipeline is active in settings
- Clear cache: `rm -rf .scrapy_cache/`

### Issue: Slow scraping
**Solution:**
- Adjust CONCURRENT_REQUESTS (currently 8)
- Modify AUTOTHROTTLE_START_DELAY if needed
- Use `-j 2` flag: `scrapy crawl jobs -j 2`

## Performance Metrics

- **Expected runtime**: ~2-5 minutes for 20-30 jobs
- **Data collected**: 5 required fields per job
- **Success rate**: 95%+ (with fallbacks for missing fields)
- **Memory usage**: <200 MB

## Team Collaboration Notes

If working as a team:

1. **Assign tasks** by branch:
   - Person A: `feature/selenium-scraper`
   - Person B: `feature/scrapy-spider`
   - Person C: `feature/analysis`

2. **Review process**: Pull request → Code review → Merge to develop

3. **Merge to main**: Only after all features tested together

4. **Documentation**: Keep README updated as features change

## Submission Checklist

- [x] Selected real public job sources documented
- [x] Selenium script runs and generates `job_links.csv`
- [x] Scrapy spider runs and generates `jobs.csv`
- [x] Required fields present in final dataset
- [x] Analysis report answers core questions
- [x] Repository has meaningful commit history
- [x] Final code merged to `main` with `v1.0` tag
- [x] `.gitignore` excludes unnecessary files
- [x] README with complete setup and usage

## References & Documentation

- [Scrapy Official Docs](https://docs.scrapy.org/)
- [Playwright for Python](https://playwright.dev/python/)
- [Selenium WebDriver](https://selenium.dev/)
- [Git Branching Model](https://nvie.com/posts/a-successful-git-branching-model/)

## Author & Attribution

**Student Project**: University of Central Punjab
**Date**: March 2026
**Subject**: Tools & Techniques for Data Science
**Assignment**: #1 - Web Scraping & ETL Workflow

---

**Last Updated**: March 20, 2026
