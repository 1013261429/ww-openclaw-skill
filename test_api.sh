#/bin/bash
# Test if Crossref API is accessible and get first batch of papers
python3 -c "
import urllib.request
import urllib.parse
import json

url = 'https://api.crossref.org/journals/1366-5545/works?filter=from-pub-date:2025-01-01,until-pub-date:2026-01-01&rows=10&sort=published&order=desc'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=30) as response:
    data = json.loads(response.read().decode('utf-8'))
    items = data['message']['items']
    print(f'Total results: {data[\"message\"][\"total-results\"]}')
    print(f'Retrieved: {len(items)} papers')
    for i, item in enumerate(items[:5], 1):
        title = ' '.join(item.get('title', []))
        print(f'{i}. {title}')
"
