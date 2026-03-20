#!/usr/bin/env python3
"""
Job Market Analysis Script
Analyzes job listings to identify trends, skills, and hiring patterns.
Part of the Job Scraper Project - University of Central Punjab Assignment #1
"""

import pandas as pd
import re
from collections import Counter
from pathlib import Path
from datetime import datetime

# Configuration
CSV_PATH = Path(__file__).parent.parent / "data" / "final" / "jobs.csv"
REPORT_PATH = Path(__file__).parent.parent / "docs" / "ANALYSIS_REPORT.md"

# Common technical skills to search for
COMMON_SKILLS = {
    # Core Skills
    "python", "java", "c++", "c#", "javascript", "typescript", "go", "rust",
    "php", "ruby", "r", "sql", "nosql", "mongodb", "postgresql", "mysql",
    
    # Web & Frontend
    "react", "angular", "vue", "html", "css", "webpack", "nodejs", "express",
    "django", "flask", "fastapi", "rest api", "graphql", "webpack",
    
    # Cloud & DevOps
    "aws", "azure", "gcp", "kubernetes", "docker", "terraform", "jenkins",
    "gitlab", "github", "ci/cd", "devops", "linux", "kubernetes",
    
    # Data Stack
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "spark",
    "hadoop", "hive", "tableau", "powerbi", "data science", "machine learning",
    "deep learning", "nlp", "computer vision",
    
    # HR/Operations Specific
    "human resources", "payroll", "recruitment", "employee relations",
    "talent management", "sap", "workday", "hris", "benefits",
    "compensation", "compliance", "labor law", "employee engagement",
    "onboarding", "offboarding", "performance management",
    
    # Other
    "agile", "scrum", "jira", "confluence", "git", "api", "database",
    "testing", "automation", "ai", "artificial intelligence", "blockchain"
}

# Entry-level job keywords
ENTRY_LEVEL_KEYWORDS = {
    "intern", "internship", "junior", "graduate", "entry-level", 
    "associate", "analyst", "trainee", "apprentice", "co-op"
}

# Management/Senior keywords
SENIOR_KEYWORDS = {
    "senior", "lead", "manager", "director", "head", "chief",
    "principal", "expert", "architect", "vp", "vice president"
}

def load_data():
    """Load job data from CSV."""
    if not CSV_PATH.exists():
        print(f"❌ Error: {CSV_PATH} not found!")
        return None
    
    try:
        df = pd.read_csv(CSV_PATH)
        print(f"✅ Loaded {len(df)} job records")
        return df
    except Exception as e:
        print(f"❌ Error loading CSV: {e}")
        return None

def extract_skills(text):
    """Extract skills from job description/title."""
    if not isinstance(text, str):
        return []
    
    text_lower = text.lower()
    found_skills = []
    
    for skill in COMMON_SKILLS:
        if skill in text_lower:
            found_skills.append(skill.title())
    
    return list(set(found_skills))  # Remove duplicates

def categorize_seniority(title):
    """Categorize job seniority level."""
    title_lower = title.lower()
    
    for keyword in SENIOR_KEYWORDS:
        if keyword in title_lower:
            return "Senior/Management"
    
    for keyword in ENTRY_LEVEL_KEYWORDS:
        if keyword in title_lower:
            return "Entry-Level"
    
    return "Mid-Level"

def clean_text(text):
    """Clean and normalize text."""
    if not isinstance(text, str):
        return ""
    return text.strip()

def analyze_data(df):
    """Perform comprehensive analysis."""
    results = {}
    
    # Basic Statistics
    results['total_jobs'] = len(df)
    results['unique_companies'] = df['company'].nunique()
    results['data_date'] = datetime.now().strftime("%Y-%m-%d")
    
    # Location Analysis
    results['locations'] = df['location'].value_counts().to_dict()
    results['top_location'] = df['location'].value_counts().index[0] if len(df) > 0 else "N/A"
    
    # Company Analysis
    results['company_hiring'] = df['company'].value_counts().to_dict()
    results['top_companies'] = df['company'].value_counts().head(5).to_dict()
    
    # Title Analysis
    results['top_titles'] = df['job_title'].value_counts().head(10).to_dict()
    
    # Seniority Analysis
    df['seniority'] = df['job_title'].apply(categorize_seniority)
    results['seniority_breakdown'] = df['seniority'].value_counts().to_dict()
    
    # Skills Analysis
    all_skills = []
    for title in df['job_title']:
        all_skills.extend(extract_skills(str(title)))
    
    for desc in df['description']:
        all_skills.extend(extract_skills(str(desc)))
    
    skill_counts = Counter(all_skills)
    results['top_skills'] = dict(skill_counts.most_common(15))
    results['unique_skills'] = len(skill_counts)
    
    return results, df

def generate_report(results, df):
    """Generate markdown analysis report."""
    report = f"""# Job Market Analysis Report

**Data Collection Date**: {results['data_date']}

## Executive Summary

This analysis examines job postings from **Remotecom**, a publicly available Greenhouse-hosted career board, to identify hiring trends and workforce skill requirements.

### Key Findings

- **Total Job Postings Analyzed**: {results['total_jobs']}
- **Unique Companies**: {results['unique_companies']}
- **Primary Location**: {results['top_location']}
- **Unique Skills Found**: {results['unique_skills']}

---

## 1. Location Analysis

### Geographic Distribution

Where are the most job opportunities located?

| Location | Count | % of Total |
|----------|-------|-----------|
"""
    
    total = results['total_jobs']
    for loc, count in sorted(results['locations'].items(), key=lambda x: x[1], reverse=True)[:10]:
        pct = (count / total) * 100
        report += f"| {loc} | {count} | {pct:.1f}% |\n"
    
    report += f"""
**Insight**: {results['top_location']} dominates the job market with {results['locations'][results['top_location']]} positions ({(results['locations'][results['top_location']]/total)*100:.1f}%).

---

## 2. Top Hiring Companies

Which organizations are actively recruiting?

"""
    
    for i, (company, count) in enumerate(sorted(results['company_hiring'].items(), 
                                                key=lambda x: x[1], reverse=True)[:10], 1):
        pct = (count / total) * 100
        report += f"{i}. **{company}** - {count} positions ({pct:.1f}%)\n"
    
    report += f"""
**Insight**: Hiring is concentrated among few major employers. {list(results['top_companies'].keys())[0]} leads with {list(results['top_companies'].values())[0]} open positions.

---

## 3. Top In-Demand Skills

What technical and professional skills are employers seeking?

"""
    
    skill_total = sum(results['top_skills'].values())
    for i, (skill, count) in enumerate(sorted(results['top_skills'].items(), 
                                             key=lambda x: x[1], reverse=True)[:15], 1):
        pct = (count / skill_total) * 100
        report += f"{i}. **{skill}** - {count} mentions ({pct:.1f}%)\n"
    
    report += f"""
**Top 5 Skills Summary:**
- {list(results['top_skills'].keys())[0]}: Essential for majority of roles
- {list(results['top_skills'].keys())[1]}: Required for mid to senior positions
- {list(results['top_skills'].keys())[2]}: Common across departments
- {list(results['top_skills'].keys())[3]}: Specialized domain knowledge
- {list(results['top_skills'].keys())[4]}: Supporting skill set

**Insight**: The most demanded skills are {list(results['top_skills'].keys())[0].lower()} and {list(results['top_skills'].keys())[1].lower()}, indicating strong market demand for these competencies.

---

## 4. Job Seniority Levels

What experience levels do employers seek?

"""
    
    for level, count in sorted(results['seniority_breakdown'].items(), key=lambda x: x[1], reverse=True):
        pct = (count / total) * 100
        report += f"- **{level}**: {count} positions ({pct:.1f}%)\n"
    
    report += f"""
**Insight**: {max(results['seniority_breakdown'].items(), key=lambda x: x[1])[0]} positions dominate the market, indicating a demand for experienced talent.

---

## 5. Most Common Job Titles

### Top 10 Job Positions

"""
    
    for i, (title, count) in enumerate(sorted(results['top_titles'].items(), 
                                             key=lambda x: x[1], reverse=True)[:10], 1):
        pct = (count / total) * 100
        report += f"{i}. {title} ({count} positions, {pct:.1f}%)\n"
    
    report += f"""
**Insight**: The most frequently posted role is **{list(results['top_titles'].keys())[0]}**, appearing {list(results['top_titles'].values())[0]} times across the dataset.

---

## 6. Hiring Trends & Insights

### Key Observations

1. **Concentration in Core Competencies**: Most jobs require expertise in {list(results['top_skills'].keys())[0].lower() if results['top_skills'] else 'general management'}.

2. **Experience Premium**: The significant presence of senior/management roles suggests companies are seeking experienced talent for key positions.

3. **Geographic Focus**: {results['top_location']} shows strong hiring activity, indicating this location as a major employment hub.

4. **Skill Diversity**: {results['unique_skills']} unique skills found across job descriptions, showing diverse hiring needs.

### Workforce Planning Recommendations

1. **For Jobseekers**: Developing expertise in {list(results['top_skills'].keys())[0].lower() if results['top_skills'] else 'core skills'} will significantly improve job prospects.

2. **For Recruiters**: {list(results['top_companies'].keys())[0]} is the top employer - consider benchmarking against their compensation and benefits.

3. **For Training Programs**: Focus curriculum on {', '.join(list(results['top_skills'].keys())[:3])} to match market demand.

---

## Methodology

**Data Collection**: 
- Source: Remotecom Greenhouse-hosted career board
- Method: Automated with Selenium and Scrapy
- Scope: Public job listings only (no authentication required)
- Date Range: {results['data_date']}

**Analysis Approach**:
- Text extraction from job titles and descriptions
- Frequency analysis of skills, locations, and roles
- Categorization by seniority level and job type
- Trend identification across the dataset

**Compliance**:
✅ All data sourced from publicly available pages
✅ No personal candidate information collected
✅ Respectful request rate limiting applied
✅ Transparent data sources documented

---

## Appendix: Dataset Quality

- **Total Records**: {results['total_jobs']}
- **Complete Titles**: {df['job_title'].notna().sum()} ({(df['job_title'].notna().sum()/total)*100:.1f}%)
- **Complete Locations**: {df['location'].notna().sum()} ({(df['location'].notna().sum()/total)*100:.1f}%)
- **Complete Descriptions**: {df['description'].notna().sum()} ({(df['description'].notna().sum()/total)*100:.1f}%)
- **Data Collection Date**: {results['data_date']}

---

**Report Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Project**: Job Scraper Assignment #1 - University of Central Punjab
**Subject**: Tools & Techniques for Data Science
"""
    
    return report

def print_console_summary(results):
    """Print analysis summary to console."""
    print("\n" + "="*60)
    print("🔍 JOB MARKET ANALYSIS REPORT")
    print("="*60)
    
    print(f"\n📊 DATASET SUMMARY:")
    print(f"   Total Job Postings: {results['total_jobs']}")
    print(f"   Unique Companies: {results['unique_companies']}")
    print(f"   Data Collection Date: {results['data_date']}")
    
    print(f"\n🔝 TOP 5 SKILLS:")
    for i, (skill, count) in enumerate(list(results['top_skills'].items())[:5], 1):
        print(f"   {i}. {skill} ({count} mentions)")
    
    print(f"\n📍 LOCATION DISTRIBUTION:")
    for loc, count in list(results['locations'].items())[:5]:
        print(f"   - {loc}: {count} positions")
    
    print(f"\n🏢 TOP HIRING COMPANIES:")
    for i, (company, count) in enumerate(list(results['company_hiring'].items())[:5], 1):
        print(f"   {i}. {company}: {count} positions")
    
    print(f"\n👥 SENIORITY LEVELS:")
    for level, count in results['seniority_breakdown'].items():
        pct = (count / results['total_jobs']) * 100
        print(f"   - {level}: {count} ({pct:.1f}%)")
    
    print(f"\n💼 TOP 5 JOB TITLES:")
    for i, (title, count) in enumerate(list(results['top_titles'].items())[:5], 1):
        print(f"   {i}. {title} ({count} positions)")
    
    print("\n" + "="*60)
    print("✅ Analysis complete! See docs/ANALYSIS_REPORT.md for full report.")
    print("="*60 + "\n")

def main():
    """Main analysis function."""
    print("🚀 Starting Job Market Analysis...")
    
    # Load data
    df = load_data()
    if df is None:
        return
    
    # Analyze
    print("📈 Analyzing job listings...")
    results, df = analyze_data(df)
    
    # Print console summary
    print_console_summary(results)
    
    # Generate and save report
    print("📝 Generating markdown report...")
    report = generate_report(results, df)
    
    # Ensure docs directory exists
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Save report
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"✅ Report saved to: {REPORT_PATH}")
    print("\n📊 Analysis Summary:")
    print(f"   - Total jobs analyzed: {results['total_jobs']}")
    print(f"   - Unique skills identified: {results['unique_skills']}")
    print(f"   - Top skill: {list(results['top_skills'].keys())[0] if results['top_skills'] else 'N/A'}")
    print(f"   - Top location: {results['top_location']}")
    print(f"   - Report location: {REPORT_PATH}")

if __name__ == "__main__":
    main()
