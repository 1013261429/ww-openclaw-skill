#!/usr/bin/env python3
"""
Academic Literature Review - Interactive HTML Report Generator
Crossref API + ECharts + 5-min deep search + retry logic
"""
import requests
import json
import time
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime

# Configuration
JOURNAL_ISSN = "1366-5545"
START_DATE = "2020-01-01"
END_DATE = "2024-12-31"
ROWS_PER_PAGE = 50
MAX_RESULTS = 2000
OUTPUT_DIR = "/root/.openclaw/workspace/reports"
REQUEST_TIMEOUT = 60
MAX_RETRIES = 3
REQUEST_INTERVAL = 0.5

DOMAIN_KEYWORDS = {
    'maritime': ['maritime', 'ship', 'shipping', 'vessel', 'port', 'terminal', 'seaport', 'container', 'cargo', 'fleet'],
    'green_energy': ['green', 'sustainable', 'emission', 'carbon', 'decarbonization', 'fuel', 'refuel', 'energy', 'electric', 'EV', 'battery', 'renewable', 'environmental'],
    'autonomous': ['autonomous', 'automation', 'AGV', 'UAV', 'drone', 'self-driving', 'unmanned', 'robot', 'robotic'],
    'last_mile': ['last mile', 'last-mile', 'delivery', 'e-commerce', 'parcel', 'courier', 'urban delivery'],
    'VRP_routing': ['VRP', 'vehicle routing', 'route', 'routing', 'scheduling', 'dispatch'],
    'supply_chain': ['supply chain', 'supply-chain', 'procurement', 'inventory', 'warehouse', 'distribution', 'logistics'],
    'disruption': ['disruption', 'resilience', 'pandemic', 'covid', 'crisis', 'risk', 'uncertainty', 'recovery'],
    'data_ml': ['machine learning', 'deep learning', 'neural network', 'AI', 'artificial intelligence', 'data-driven', 'big data', 'prediction', 'forecast'],
    'sharing_mobility': ['sharing', 'shared', 'mobility', 'ride-hailing', 'ridesharing', 'carpool', 'MaaS'],
    'intermodal': ['intermodal', 'multimodal', 'transshipment', 'rail', 'highway', 'inland']
}

CATEGORY_NAMES = {
    'maritime': '海运与港口运营',
    'green_energy': '绿色能源与减排策略',
    'autonomous': '智能自动化与无人系统',
    'last_mile': '末端配送与城市物流',
    'VRP_routing': '路径优化与车辆调度',
    'supply_chain': '供应链与仓储管理',
    'disruption': '韧性物流与风险应对',
    'data_ml': '数据驱动与机器学习',
    'sharing_mobility': '共享出行与 mobility',
    'intermodal': '多式联运与网络优化',
    'other': '其他'
}

def fetch_with_retry(url, params, max_retries=MAX_RETRIES):
    for attempt in range(max_retries):
        try:
            response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 429:
                wait_time = 2 ** attempt + 1
                print(f"  Rate limited, waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                time.sleep(2 ** attempt)
        except requests.exceptions.Timeout:
            print(f"  Timeout (attempt {attempt+1}/{max_retries}), retrying...")
            time.sleep(2 ** attempt)
        except Exception as e:
            time.sleep(2 ** attempt)
    return None

def fetch_all_papers():
    all_papers = []
    offset = 0
    start_time = time.time()
    max_search_time = 300
    
    print(f"⏱️  开始深度检索 (目标: {MAX_RESULTS}篇, 时限: 5分钟)...")
    
    while offset < MAX_RESULTS and (time.time() - start_time) < max_search_time:
        url = f"https://api.crossref.org/journals/{JOURNAL_ISSN}/works"
        params = {
            'filter': f'from-pub-date:{START_DATE},until-pub-date:{END_DATE}',
            'rows': ROWS_PER_PAGE,
            'offset': offset,
            'sort': 'published',
            'order': 'desc'
        }
        
        data = fetch_with_retry(url, params)
        if data is None:
            break
        
        items = data['message']['items']
        if not items:
            break
        
        for item in items:
            paper = {
                'id': len(all_papers) + 1,
                'title': ' '.join(item.get('title', [])) if item.get('title') else '',
                'authors': [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in item.get('author', [])[:5]],
                'doi': item.get('DOI', ''),
                'year': item.get('published-print', {}).get('date-parts', [[None]])[0][0] if item.get('published-print') else None,
                'volume': item.get('volume', ''),
                'url': f"https://doi.org/{item.get('DOI', '')}" if item.get('DOI') else '',
                'citation_count': item.get('is-referenced-by-count', 0),
                'abstract': item.get('abstract', '')
            }
            all_papers.append(paper)
        
        elapsed = time.time() - start_time
        print(f"  Fetched {len(items)} papers (offset {offset}, total {len(all_papers)}, elapsed {elapsed:.1f}s)")
        
        if len(items) < ROWS_PER_PAGE:
            break
        
        offset += ROWS_PER_PAGE
        time.sleep(REQUEST_INTERVAL)
    
    total_time = time.time() - start_time
    print(f"✅ 检索完成: {len(all_papers)} 篇文献, 耗时 {total_time:.1f} 秒")
    return all_papers

def extract_keywords(title, abstract=''):
    text = (title + ' ' + abstract).lower()
    found_categories = []
    found_keywords = []
    
    for category, keywords in DOMAIN_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in text:
                found_categories.append(category)
                found_keywords.append(kw)
                break
    
    return found_categories, found_keywords

def categorize_papers(papers):
    categories = defaultdict(list)
    keyword_freq = Counter()
    keyword_year_counts = defaultdict(lambda: defaultdict(int))
    
    for paper in papers:
        title = paper['title']
        abstract = paper['abstract']
        year = paper['year'] or 2020
        
        cats, kws = extract_keywords(title, abstract)
        
        paper['categories'] = cats if cats else ['other']
        paper['keywords'] = kws if kws else []
        
        if not cats:
            categories['other'].append(paper)
        else:
            for cat in cats:
                categories[cat].append(paper)
        
        for kw in kws:
            keyword_freq[kw] += 1
            keyword_year_counts[kw][year] += 1
    
    return categories, keyword_freq, keyword_year_counts

def generate_html_report(papers, categories, keyword_freq, keyword_year_counts):
    print("\n📄 正在生成交互式HTML报告...")
    
    cat_counts = {cat: len(papers_list) for cat, papers_list in categories.items()}
    cat_counts = dict(sorted(cat_counts.items(), key=lambda x: x[1], reverse=True))
    
    cat_names = [CATEGORY_NAMES.get(k, k) for k in cat_counts.keys()]
    cat_values = list(cat_counts.values())
    cat_keys = list(cat_counts.keys())
    
    top_keywords = keyword_freq.most_common(30)
    years = sorted(set(y for kw_data in keyword_year_counts.values() for y in kw_data.keys()))
    
    papers_js = []
    for p in papers:
        papers_js.append({
            'id': p['id'],
            'title': p['title'],
            'authors': ', '.join(p['authors'][:3]) + (' et al.' if len(p['authors']) > 3 else ''),
            'year': str(p['year'] or '-'),
            'volume': p['volume'],
            'doi': p['doi'],
            'cites': p['citation_count'],
            'categories': p['categories'],
            'keywords': p['keywords']
        })
    
    colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe', '#43e97b', '#fa709a', '#fee140', '#30cfd0', '#ff6b6b', '#4ecdc4']
    
    bubble_data = []
    for i, (kw, count) in enumerate(top_keywords):
        bubble_data.append({'name': kw, 'value': count, 'itemStyle': {'color': colors[i % len(colors)]}})
    
    top_kws_for_trend = keyword_freq.most_common(10)
    line_series = []
    for i, (kw, _) in enumerate(top_kws_for_trend):
        data = [keyword_year_counts[kw].get(y, 0) for y in years]
        line_series.append({
            'name': kw, 'type': 'line', 'smooth': True,
            'data': data, 'symbol': 'circle', 'symbolSize': 8,
            'itemStyle': {'color': colors[i % len(colors)]}
        })
    
    total_cites = sum(p['citation_count'] for p in papers)
    
    # Build table rows
    table_rows = []
    for i, paper in enumerate(papers, 1):
        cat_labels = ''
        for j, cat in enumerate(paper['categories'][:2]):
            cat_name = CATEGORY_NAMES.get(cat, cat)
            cat_labels += f'<span class="tag" style="background: {colors[j % len(colors)]}; color: white;">{cat_name}</span>'
        
        table_rows.append(f'''<tr data-title="{paper['title'].lower()}" data-year="{paper['year'] or '-'}" data-cats="{' '.join(paper['categories'])}">
            <td>{i}</td>
            <td><a href="https://doi.org/{paper['doi']}" target="_blank">{paper['title']}</a></td>
            <td>{', '.join(paper['authors'][:2])}{' et al.' if len(paper['authors']) > 2 else ''}</td>
            <td>{paper['year'] or '-'}</td>
            <td>{paper['volume']}</td>
            <td>{cat_labels}</td>
            <td>{paper['citation_count']}</td>
            <td><a href="https://doi.org/{paper['doi']}" target="_blank">🔗 DOI</a></td>
        </tr>''')
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>学术文献综述分析报告 - Transportation Research Part E</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f7fa; color: #333; line-height: 1.6; }}
        .container {{ max-width: 1400px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; border-radius: 12px; margin-bottom: 30px; text-align: center; }}
        .header h1 {{ font-size: 2.2em; margin-bottom: 10px; }}
        .header p {{ font-size: 1.1em; opacity: 0.9; }}
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .stat-card {{ background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); text-align: center; cursor: pointer; transition: transform 0.2s; }}
        .stat-card:hover {{ transform: translateY(-5px); }}
        .stat-card .number {{ font-size: 2.5em; font-weight: bold; color: #667eea; }}
        .stat-card .label {{ color: #666; margin-top: 5px; }}
        .section {{ background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); margin-bottom: 30px; }}
        .section h2 {{ font-size: 1.5em; margin-bottom: 20px; color: #333; border-left: 4px solid #667eea; padding-left: 15px; }}
        .chart {{ width: 100%; height: 500px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #eee; }}
        th {{ background: #f8f9fa; font-weight: 600; color: #555; position: sticky; top: 0; }}
        tr:hover {{ background: #f8f9fa; }}
        a {{ color: #667eea; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        .tag {{ display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.85em; margin: 2px; cursor: pointer; transition: transform 0.2s; }}
        .tag:hover {{ transform: scale(1.05); }}
        .search-box {{ width: 100%; padding: 15px; font-size: 1em; border: 2px solid #e0e0e0; border-radius: 8px; margin-bottom: 10px; }}
        .search-box:focus {{ outline: none; border-color: #667eea; }}
        .search-row {{ display: flex; gap: 15px; margin-bottom: 15px; flex-wrap: wrap; }}
        .search-col {{ flex: 1; min-width: 200px; }}
        .search-label {{ font-weight: 600; color: #555; margin-bottom: 5px; display: block; }}
        .radio-group {{ display: flex; gap: 15px; align-items: center; }}
        .radio-group label {{ cursor: pointer; }}
        .keyword-badge {{ display: inline-block; padding: 6px 14px; border-radius: 20px; font-size: 0.9em; margin: 3px; cursor: pointer; transition: transform 0.2s; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }}
        .keyword-badge:hover {{ transform: scale(1.05); }}
        .modal-overlay {{ display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); z-index: 1000; justify-content: center; align-items: center; }}
        .modal {{ background: white; border-radius: 12px; width: 90%; max-width: 1000px; max-height: 85vh; overflow-y: auto; padding: 30px; position: relative; }}
        .modal-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; padding-bottom: 15px; border-bottom: 2px solid #eee; }}
        .modal-title {{ font-size: 1.4em; font-weight: bold; color: #333; }}
        .modal-close {{ font-size: 1.5em; cursor: pointer; color: #999; width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; border-radius: 50%; transition: all 0.2s; }}
        .modal-close:hover {{ background: #f0f0f0; color: #333; }}
        .modal-search {{ width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 6px; margin-bottom: 15px; }}
        .year-group {{ margin-bottom: 20px; }}
        .year-header {{ font-weight: bold; color: #667eea; font-size: 1.1em; margin-bottom: 10px; padding: 8px 12px; background: #f8f9fa; border-radius: 6px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 学术文献综述分析报告</h1>
            <p>Transportation Research Part E | {START_DATE} ~ {END_DATE}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card" onclick="showAllPapers()">
                <div class="number">{len(papers)}</div>
                <div class="label">总文章数</div>
            </div>
            <div class="stat-card" onclick="showCategories()">
                <div class="number">{len(categories)}</div>
                <div class="label">研究领域</div>
            </div>
            <div class="stat-card" onclick="showKeywords()">
                <div class="number">{len(keyword_freq)}</div>
                <div class="label">关键词数</div>
            </div>
            <div class="stat-card">
                <div class="number">{total_cites}</div>
                <div class="label">总被引次数</div>
            </div>
        </div>
        
        <div class="section">
            <h2>📋 第一部分：文献结构化解析表</h2>
            <p style="color: #666; margin-bottom: 15px;">点击文章标题可跳转至期刊页面。支持按标题、年份、类别搜索过滤。</p>
            <input type="text" id="tableFilter" class="search-box" placeholder="🔍 输入关键词过滤表格..." oninput="filterTable()">
            <div style="overflow-x: auto;">
                <table id="paperTable">
                    <thead>
                        <tr><th>#</th><th>文章标题</th><th>作者</th><th>年份</th><th>卷号</th><th>所属类别</th><th>被引</th><th>链接</th></tr>
                    </thead>
                    <tbody>
                        {''.join(table_rows)}
                    </tbody>
                </table>
            </div>
        </div>
        
        <div class="section">
            <h2>📊 第二部分：分析结果展示</h2>
        </div>
        
        <div class="section">
            <h2>📊 2.1 各领域文章数量分布</h2>
            <div id="barChart" class="chart"></div>
        </div>
        
        <div class="section">
            <h2>🔍 2.2 关键词频率分布</h2>
            <div id="bubbleChart" class="chart"></div>
        </div>
        
        <div class="section">
            <h2>📈 2.3 关键词年份趋势</h2>
            <div id="trendChart" class="chart"></div>
        </div>
        
        <div class="section">
            <h2>🔎 2.4 高级搜索</h2>
            <div class="search-row">
                <div class="search-col">
                    <label class="search-label">年份</label>
                    <input type="text" id="searchYear" class="search-box" placeholder="输入年份（如 2024）...">
                </div>
                <div class="search-col">
                    <label class="search-label">关键词（空格分隔）</label>
                    <input type="text" id="searchKeywords" class="search-box" placeholder="输入关键词...">
                </div>
                <div class="search-col">
                    <label class="search-label">逻辑关系</label>
                    <div class="radio-group">
                        <label><input type="radio" name="searchLogic" value="or" checked> OR（任一匹配）</label>
                        <label><input type="radio" name="searchLogic" value="and"> AND（全部匹配）</label>
                    </div>
                </div>
            </div>
            <button onclick="performSearch()" style="padding: 12px 30px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: none; border-radius: 8px; font-size: 1em; cursor: pointer;">🔍 搜索</button>
            <div id="searchResults" style="margin-top: 20px;"></div>
        </div>
        
        <div class="section">
            <h2>🏷️ 2.5 关键词列表</h2>
            <div style="display: flex; flex-wrap: wrap; gap: 10px;">
                {''.join([f'<span class="keyword-badge" onclick="showPapersByKeyword(\'{kw}\')">{kw} ({count})</span>' for kw, count in top_keywords])}
            </div>
        </div>
    </div>
    
    <div class="modal-overlay" id="modalOverlay" onclick="closeModal(event)">
        <div class="modal" onclick="event.stopPropagation()">
            <div class="modal-header">
                <div class="modal-title" id="modalTitle">文章列表</div>
                <div class="modal-close" onclick="closeModal()">&times;</div>
            </div>
            <input type="text" class="modal-search" id="modalSearch" placeholder="在结果中搜索..." oninput="filterModal()">
            <div id="modalContent"></div>
        </div>
    </div>
    
    <script>
        const PAPERS = {json.dumps(papers_js, ensure_ascii=False)};
        const CATEGORY_NAMES = {json.dumps(CATEGORY_NAMES, ensure_ascii=False)};
        
        function filterTable() {{
            const query = document.getElementById('tableFilter').value.toLowerCase().trim();
            document.querySelectorAll('#paperTable tbody tr').forEach(row => {{
                if (!query) {{ row.style.display = ''; }}
                else {{
                    const match = row.getAttribute('data-title').includes(query) 
                        || row.getAttribute('data-year').includes(query) 
                        || row.getAttribute('data-cats').includes(query);
                    row.style.display = match ? '' : 'none';
                }}
            }});
        }}
        
        const barChart = echarts.init(document.getElementById('barChart'));
        barChart.setOption({{
            tooltip: {{ trigger: 'axis', axisPointer: {{ type: 'shadow' }} }},
            grid: {{ left: '3%', right: '4%', bottom: '3%', containLabel: true }},
            xAxis: {{ type: 'category', data: {json.dumps(cat_names, ensure_ascii=False)}, axisLabel: {{ rotate: 30 }} }},
            yAxis: {{ type: 'value', name: '文章数量', minInterval: 1 }},
            series: [{{
                data: {cat_values},
                type: 'bar',
                itemStyle: {{ color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{{ offset: 0, color: '#667eea' }}, {{ offset: 1, color: '#764ba2' }}]) }},
                barWidth: '60%'
            }}]
        }});
        barChart.on('click', params => showPapersByCategory({json.dumps(cat_keys)}[params.dataIndex], {json.dumps(cat_names)}[params.dataIndex]));
        
        const bubbleChart = echarts.init(document.getElementById('bubbleChart'));
        bubbleChart.setOption({{
            tooltip: {{ formatter: function(params) {{ return params.name + ': ' + params.value + ' 次'; }} }},
            series: [{{
                type: 'graph', layout: 'force', animation: false, roam: true,
                label: {{ show: true, formatter: '{{b}}', fontSize: 12 }},
                draggable: true,
                data: {json.dumps(bubble_data, ensure_ascii=False)},
                force: {{ repulsion: 200, edgeLength: 5, gravity: 0.1 }},
                symbolSize: function(value) {{ return Math.max(30, value * 8); }}
            }}]
        }});
        bubbleChart.on('click', params => showPapersByKeyword(params.name));
        
        const trendChart = echarts.init(document.getElementById('trendChart'));
        trendChart.setOption({{
            title: {{ text: '高频关键词发表趋势', left: 'center' }},
            tooltip: {{ trigger: 'axis' }},
            legend: {{ data: {json.dumps([s['name'] for s in line_series], ensure_ascii=False)}, top: 30, type: 'scroll' }},
            grid: {{ left: '3%', right: '4%', bottom: '3%', top: '15%', containLabel: true }},
            xAxis: {{ type: 'category', boundaryGap: false, data: {json.dumps(years, ensure_ascii=False)}, name: '年份' }},
            yAxis: {{ type: 'value', name: '发表数量', minInterval: 1 }},
            series: {json.dumps(line_series, ensure_ascii=False)}
        }});
        trendChart.on('click', params => {{
            const kw = params.seriesName;
            const year = {json.dumps(years)}[params.dataIndex];
            const matched = PAPERS.filter(p => p.keywords.includes(kw) && p.year == year);
            showModal(`关键词 "${{kw}}" ${{year}}年 - ${{matched.length}}篇文章`, matched);
        }});
        
        function showModal(title, papers) {{
            document.getElementById('modalTitle').textContent = title;
            document.getElementById('modalSearch').value = '';
            renderModalContent(papers);
            document.getElementById('modalOverlay').style.display = 'flex';
            document.body.style.overflow = 'hidden';
        }}
        
        function renderModalContent(papers) {{
            if (papers.length === 0) {{
                document.getElementById('modalContent').innerHTML = '<p style="text-align: center; color: #999;">暂无匹配文章</p>';
                return;
            }}
            const byYear = {{}};
            papers.forEach(p => {{
                const y = p.year || 'Unknown';
                if (!byYear[y]) byYear[y] = [];
                byYear[y].push(p);
            }});
            let html = '';
            Object.keys(byYear).sort().reverse().forEach(year => {{
                html += `<div class="year-group"><div class="year-header">${{year}}年 (${{byYear[year].length}}篇)</div>`;
                byYear[year].forEach(p => {{
                    const cats = p.categories.map(c => CATEGORY_NAMES[c] || c).join(', ');
                    html += `<div style="padding: 10px; border-bottom: 1px solid #eee;">
                        <div style="font-weight: 600; margin-bottom: 5px;"><a href="https://doi.org/${{p.doi}}" target="_blank">${{p.title}}</a></div>
                        <div style="font-size: 0.9em; color: #666;">${{p.authors}} | 被引: ${{p.cites}} | 类别: ${{cats}}</div>
                    </div>`;
                }});
                html += '</div>';
            }});
            document.getElementById('modalContent').innerHTML = html;
            document.getElementById('modalContent').dataset.papers = JSON.stringify(papers);
        }}
        
        function filterModal() {{
            const query = document.getElementById('modalSearch').value.toLowerCase();
            const papers = JSON.parse(document.getElementById('modalContent').dataset.papers || '[]');
            const filtered = papers.filter(p => 
                p.title.toLowerCase().includes(query) || 
                p.authors.toLowerCase().includes(query) ||
                p.keywords.some(k => k.toLowerCase().includes(query))
            );
            renderModalContent(filtered);
        }}
        
        function closeModal(e) {{
            if (!e || e.target.id === 'modalOverlay') {{
                document.getElementById('modalOverlay').style.display = 'none';
                document.body.style.overflow = '';
            }}
        }}
        
        function showPapersByCategory(catKey, catName) {{
            const papers = PAPERS.filter(p => p.categories.includes(catKey));
            showModal(`${{catName}} - ${{papers.length}}篇文章`, papers);
        }}
        
        function showPapersByKeyword(kw) {{
            const papers = PAPERS.filter(p => p.keywords.includes(kw));
            showModal(`关键词 "${{kw}}" - ${{papers.length}}篇文章`, papers);
        }}
        
        function showAllPapers() {{ showModal(`全部文章 - ${{PAPERS.length}}篇`, PAPERS); }}
        
        function showCategories() {{
            const cats = {{}};
            PAPERS.forEach(p => p.categories.forEach(c => {{ const name = CATEGORY_NAMES[c] || c; cats[name] = (cats[name] || 0) + 1; }}));
            let html = '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px;">';
            Object.entries(cats).sort((a,b) => b[1]-a[1]).forEach(([name, count]) => {{
                html += `<div style="padding: 20px; background: #f8f9fa; border-radius: 8px; cursor: pointer;" onclick="showPapersByCategory(Object.keys(CATEGORY_NAMES).find(k=>CATEGORY_NAMES[k]=='${{name}}')||'other','${{name}}')">
                    <div style="font-size: 1.2em; font-weight: bold; color: #667eea;">${{name}}</div>
                    <div style="color: #666; margin-top: 5px;">${{count}} 篇文章</div>
                </div>`;
            }});
            html += '</div>';
            showModal('研究领域分布', []);
            document.getElementById('modalContent').innerHTML = html;
        }}
        
        function showKeywords() {{
            const kwCounts = {{}};
            PAPERS.forEach(p => p.keywords.forEach(kw => kwCounts[kw] = (kwCounts[kw] || 0) + 1));
            let html = '<div style="display: flex; flex-wrap: wrap; gap: 10px;">';
            Object.entries(kwCounts).sort((a,b) => b[1]-a[1]).forEach(([kw, count]) => {{
                html += `<span class="keyword-badge" onclick="showPapersByKeyword('${{kw}}')">${{kw}} (${{count}})</span>`;
            }});
            html += '</div>';
            showModal('关键词列表', []);
            document.getElementById('modalContent').innerHTML = html;
        }}
        
        function performSearch() {{
            const yearInput = document.getElementById('searchYear').value.trim();
            const keywordsInput = document.getElementById('searchKeywords').value.trim().toLowerCase();
            const logic = document.querySelector('input[name="searchLogic"]:checked').value;
            let results = [...PAPERS];
            if (yearInput) results = results.filter(p => p.year == yearInput);
            if (keywordsInput) {{
                const keywords = keywordsInput.split(/\s+/).filter(k => k);
                results = results.filter(p => {{
                    const text = (p.title + ' ' + p.keywords.join(' ')).toLowerCase();
                    if (logic === 'and') return keywords.every(kw => text.includes(kw));
                    else return keywords.some(kw => text.includes(kw));
                }});
            }}
            const resultsDiv = document.getElementById('searchResults');
            if (results.length === 0) resultsDiv.innerHTML = '<p style="color: #999;">❌ 未找到匹配文章</p>';
            else resultsDiv.innerHTML = `<p style="color: #667eea; font-weight: bold;">✅ 找到 ${{results.length}} 篇匹配文章 <button onclick="showModal('搜索结果', ${{JSON.stringify(results)}})" style="margin-left: 10px; padding: 5px 15px; background: #667eea; color: white; border: none; border-radius: 4px; cursor: pointer;">查看列表</button></p>`;
        }}
        
        window.addEventListener('resize', () => {{ barChart.resize(); bubbleChart.resize(); trendChart.resize(); }});
    </script>
</body>
</html>'''
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    report_path = f"{OUTPUT_DIR}/TRE_{START_DATE[:4]}_{END_DATE[:4]}_review.html"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"  ✓ HTML报告已保存: {report_path}")
    print(f"  📊 文件大小: {len(html)} 字符")
    return report_path

def main():
    print("="*70)
    print("学术文献综述分析 - 交互式HTML报告生成器")
    print(f"期刊: Transportation Research Part E | 时间: {START_DATE} ~ {END_DATE}")
    print("="*70)
    
    print("\n📚 步骤1: 深度检索文献 (5分钟时限)...")
    papers = fetch_all_papers()
    if not papers:
        print("❌ 未获取到任何文献，请检查网络或ISSN设置")
        sys.exit(1)
    
    print("\n🔬 步骤2: 关键词抽取与聚类...")
    categories, keyword_freq, keyword_year_counts = categorize_papers(papers)
    print(f"  ✓ 识别出 {len(categories)} 个研究领域")
    print(f"  ✓ 提取出 {len(keyword_freq)} 个关键词")
    
    print("\n  领域分布:")
    for cat, cat_papers in sorted(categories.items(), key=lambda x: len(x[1]), reverse=True):
        cat_name = CATEGORY_NAMES.get(cat, cat)
        print(f"    - {cat_name}: {len(cat_papers)} 篇")
    
    print("\n📄 步骤3-4: 生成交互式HTML报告...")
    report_path = generate_html_report(papers, categories, keyword_freq, keyword_year_counts)
    
    years = sorted(set(y for kw_data in keyword_year_counts.values() for y in kw_data.keys()))
    total_cites = sum(p['citation_count'] for p in papers)
    
    print("\n" + "="*70)
    print("✅ 分析完成!")
    print("="*70)
    print(f"📄 HTML报告: {report_path}")
    print(f"📚 文献数量: {len(papers)} 篇")
    print(f"🔍 研究领域: {len(categories)} 个")
    print(f"🏷️  关键词: {len(keyword_freq)} 个")
    print(f"📈 时间跨度: {min(years) if years else '-'} ~ {max(years) if years else '-'}")
    print(f"📊 总被引次数: {total_cites}")
    print("\n🎉 报告包含:")
    print("   - 文献结构化解析表（可搜索过滤）")
    print("   - 柱状图（点击筛选领域文章）")
    print("   - 气泡图（点击筛选关键词文章）")
    print("   - 折线图（点击节点查看年份文章）")
    print("   - 高级搜索（年份+关键词 AND/OR）")
    print("   - 统一弹窗组件")
    print("="*70)

if __name__ == '__main__':
    main()
