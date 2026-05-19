Academic Literature Review & Trend Analysis Skill
==================================================

Goal: Systematically collect, parse, classify, and analyze research trends
from academic journals/conferences within a specified timeframe.

Scope:
  - Single journal deep-dive
  - Multi-journal comparison
  - Specific time window tracking

Core Process (4 Steps):
  Step 1: Literature acquisition & structured parsing (5-min deep search with retry)
  Step 2: Classification & clustering by theme/method/theory
  Step 3: Structured Literature Table (Part 1 of Report)
  Step 4: Interactive HTML Visualization Report (Part 2 of Report)

Key Databases for Foreign Journals:
  - Web of Science (WoS/SCI/SSCI)
  - Scopus
  - Google Scholar
  - PubMed, IEEE Xplore, ACM, JSTOR
  - Crossref API, OpenAlex API, Semantic Scholar API

Search Strategy (5-Minute Deep Search):
  - Max results: 2000 papers (batched, 50 per request)
  - Request timeout: 60s
  - Retry: 3 attempts with exponential backoff (1s, 2s, 4s)
  - Total budget: 5 minutes
  - Rate limit compliance: 0.5s interval between requests

Report Components (Step 3 + Step 4):
  Part 1: Structured Literature Table (HTML table)
    - Columns: #, Title, Authors, Year, Volume, Category, Citations, DOI
    - DOI hyperlinks to journal pages
    - Real-time search/filter by title, year, category
  
  Part 2: Interactive Analysis Results (HTML with ECharts)
    - 2.1 Bar Chart: Article count per category (click to filter)
    - 2.2 Bubble Chart: Keyword frequency (click to filter)
    - 2.3 Line Chart: Keyword trend by year (click nodes to filter)
    - 2.4 Advanced Search: Year + Keywords with AND/OR logic
    - 2.5 Keyword Tag List (click to filter)
    - 2.6 Unified Modal: All interactions use the same popup component

Interactive Components:
  - Unified Modal Popup: Title + internal search + year-grouped paper list
  - Table Real-time Filter: Input triggers instant filtering
  - Advanced Search: Combine year + keywords with AND/OR radio buttons
  - Chart Click Events: Bar/bubble/line click → modal with filtered papers
  - Stat Cards: Click to view all papers/categories/keywords

Output Format:
  Single HTML file with embedded JavaScript
  External dependency: ECharts CDN (https://cdn.jsdelivr.net/npm/echarts@5.4.3)
  Style: Modern gradient theme, responsive layout
  Save path: {workspace}/reports/{journal}_{period}_review.html

Dependencies:
  requests (for API calls)

*Installed: 2026-05-15*
*Updated: 2026-05-16 - Restored to interactive HTML format with ECharts*
*Source: User-provided DOCX skill document*