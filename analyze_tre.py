import urllib.request
import urllib.parse
import json
import time
from collections import Counter, defaultdict
import os

# Configuration
JOURNAL_ISSN = "1366-5545"
START_DATE = "2025-01-01"
END_DATE = "2026-01-01"
ROWS_PER_PAGE = 25
MAX_PAPERS = 200
OUTPUT_DIR = "/root/.openclaw/workspace/reports"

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
    'intermodal': '多式联运与网络优化'
}

def fetch_papers():
    all_papers = []
    offset = 0
    
    while len(all_papers) < MAX_PAPERS:
        base_url = f"https://api.crossref.org/journals/{JOURNAL_ISSN}/works"
        params = {
            'filter': f'from-pub-date:{START_DATE},until-pub-date:{END_DATE}',
            'rows': str(ROWS_PER_PAGE),
            'offset': str(offset),
            'sort': 'published',
            'order': 'desc'
        }
        query = urllib.parse.urlencode(params)
        full_url = f"{base_url}?{query}"
        
        try:
            req = urllib.request.Request(full_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=15) as response:
                data = json.loads(response.read().decode('utf-8'))
            
            items = data['message']['items']
            if not items:
                break
            
            for item in items:
                paper = {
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
                if len(all_papers) >= MAX_PAPERS:
                    break
            
            print(f"Batch: +{len(items)} papers (total: {len(all_papers)})")
            
            if len(items) < ROWS_PER_PAGE:
                break
            
            offset += ROWS_PER_PAGE
            time.sleep(0.2)
            
        except Exception as e:
            print(f"Error: {e}")
            break
    
    return all_papers

def extract_keywords(title, abstract=''):
    text = (title + ' ' + abstract).lower()
    found = []
    for category, keywords in DOMAIN_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in text:
                found.append((category, kw))
                break
    return found

def categorize(papers):
    categories = defaultdict(list)
    keyword_freq = Counter()
    year_counts = defaultdict(lambda: defaultdict(int))
    
    for paper in papers:
        year = paper['year'] or 2025
        keywords_found = extract_keywords(paper['title'], paper['abstract'])
        
        if not keywords_found:
            categories['other'].append(paper)
        else:
            for cat, kw in keywords_found:
                categories[cat].append(paper)
                keyword_freq[kw] += 1
                year_counts[cat][year] += 1
    
    return categories, keyword_freq, year_counts

def generate_report(papers, categories, keyword_freq, year_counts):
    cat_counts = {cat: len(pl) for cat, pl in categories.items()}
    cat_counts = dict(sorted(cat_counts.items(), key=lambda x: x[1], reverse=True))
    top_keywords = keyword_freq.most_common(30)
    years = sorted(set(y for cd in year_counts.values() for y in cd.keys()))
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TRE 文献综述 (2025)</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f7fa; color: #333; line-height: 1.6; }}
        .container {{ max-width: 1400px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; border-radius: 12px; margin-bottom: 30px; text-align: center; }}
        .header h1 {{ font-size: 2.2em; margin-bottom: 10px; }}
        .header p {{ font-size: 1.1em; opacity: 0.9; }}
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .stat-card {{ background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); text-align: center; }}
        .stat-card .number {{ font-size: 2.5em; font-weight: bold; color: #667eea; }}
        .stat-card .label {{ color: #666; margin-top: 5px; }}
        .section {{ background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); margin-bottom: 30px; }}
        .section h2 {{ font-size: 1.5em; margin-bottom: 20px; color: #333; border-left: 4px solid #667eea; padding-left: 15px; }}
        .chart {{ width: 100%; height: 500px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #eee; }}
        th {{ background: #f8f9fa; font-weight: 600; color: #555; }}
        tr:hover {{ background: #f8f9fa; }}
        a {{ color: #667eea; text-decoration: none; }}
        .tag {{ display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.85em; margin: 2px; background: #667eea; color: white; }}
        .search-box {{ width: 100%; padding: 15px; font-size: 1em; border: 2px solid #e0e0e0; border-radius: 8px; margin-bottom: 20px; }}
        .keyword-badge {{ display: inline-block; padding: 6px 14px; border-radius: 20px; font-size: 0.9em; margin: 3px; cursor: pointer; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 Transportation Research Part E</h1>
            <p>文献综述分析报告 | 2025年 | 共分析 {len(papers)} 篇文章 (总计575篇)</p>
        </div>
        
        <div class="stats">
            <div class="stat-card"><div class="number">{len(papers)}</div><div class="label">分析文章数</div></div>
            <div class="stat-card"><div class="number">{len(categories)}</div><div class="label">研究领域</div></div>
            <div class="stat-card"><div class="number">{len(keyword_freq)}</div><div class="label">关键词数</div></div>
            <div class="stat-card"><div class="number">{sum(p['citation_count'] for p in papers)}</div><div class="label">总被引次数</div></div>
        </div>
        
        <div class="section">
            <h2>📊 各领域文章数量分布</h2>
            <div id="barChart" class="chart"></div>
        </div>
        
        <div class="section">
            <h2>🔍 关键词频次气泡图</h2>
            <div id="bubbleChart" class="chart"></div>
        </div>
        
        <div class="section">
            <h2>📈 各领域发表趋势</h2>
            <div id="lineChart" class="chart"></div>
        </div>
        
        <div class="section">
            <h2>🔎 关键词搜索</h2>
            <input type="text" id="searchInput" class="search-box" placeholder="输入关键词搜索文章...">
            <div id="searchResults"></div>
        </div>
        
        <div class="section">
            <h2>📋 文献结构化解析表</h2>
            <table id="paperTable">
                <thead><tr><th>#</th><th>标题</th><th>作者</th><th>年份</th><th>卷号</th><th>类别</th><th>被引</th><th>链接</th></tr></thead>
                <tbody>
'''
    
    for i, paper in enumerate(papers, 1):
        title = paper['title'].replace('<', '&lt;').replace('>', '&gt;')
        authors = ', '.join(paper['authors'][:3]) + (' et al.' if len(paper['authors']) > 3 else '')
        year = paper['year'] or '2025'
        volume = paper['volume'] or '-'
        url = paper['url']
        citations = paper['citation_count']
        cats = extract_keywords(paper['title'], paper['abstract'])
        cat_labels = ' '.join([f'<span class="tag">{CATEGORY_NAMES.get(cat[0], cat[0])}</span>' for cat in cats[:2]]) if cats else '<span class="tag" style="background:#999">其他</span>'
        
        html += f'<tr data-title="{title.lower()}" data-categories="{" ".join([c[0] for c in cats])}"><td>{i}</td><td>{title}</td><td>{authors}</td><td>{year}</td><td>{volume}</td><td>{cat_labels}</td><td>{citations}</td><td><a href="{url}" target="_blank">🔗 DOI</a></td></tr>'
    
    cat_names = [CATEGORY_NAMES.get(k, k) for k in cat_counts.keys()]
    cat_values = list(cat_counts.values())
    
    bubble_data = []
    colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe', '#43e97b', '#fa709a', '#fee140', '#30cfd0']
    for i, (kw, count) in enumerate(top_keywords):
        bubble_data.append({'name': kw, 'value': count, 'itemStyle': {'color': colors[i % len(colors)]}})
    
    line_series = []
    for i, (cat, cat_name) in enumerate([(k, CATEGORY_NAMES.get(k, k)) for k in cat_counts.keys()]):
        data = [year_counts[cat].get(y, 0) for y in years]
        line_series.append({'name': cat_name, 'type': 'line', 'smooth': True, 'data': data, 'itemStyle': {'color': colors[i % len(colors)]}})
    
    html += f'''</tbody></table></div>
        <div class="section">
            <h2>🏷️ 关键词列表</h2>
            <div style="display:flex;flex-wrap:wrap;gap:10px;">
'''
    for kw, count in top_keywords:
        html += f'<span class="keyword-badge" onclick="filterByKeyword(\'{kw}\')">{kw} ({count})</span>'
    
    html += f'''</div></div></div>
<script>
    const barChart = echarts.init(document.getElementById('barChart'));
    barChart.setOption({{
        tooltip: {{ trigger: 'axis' }},
        xAxis: {{ type: 'category', data: {json.dumps(cat_names, ensure_ascii=False)}, axisLabel: {{ rotate: 30 }} }},
        yAxis: {{ type: 'value', name: '文章数量' }},
        series: [{{ data: {cat_values}, type: 'bar', itemStyle: {{ color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{{ offset: 0, color: '#667eea' }}, {{ offset: 1, color: '#764ba2' }}]) }}, barWidth: '60%' }}]
    }});
    
    const bubbleChart = echarts.init(document.getElementById('bubbleChart'));
    bubbleChart.setOption({{
        tooltip: {{ formatter: function(p) {{ return p.name + ': ' + p.value + ' 次'; }} }},
        series: [{{ type: 'graph', layout: 'force', roam: true, label: {{ show: true, fontSize: 12 }}, draggable: true, data: {json.dumps(bubble_data, ensure_ascii=False)}, force: {{ repulsion: 200, edgeLength: 5, gravity: 0.1 }}, symbolSize: function(v) {{ return Math.max(30, v * 8); }} }}]
    }});
    
    const lineChart = echarts.init(document.getElementById('lineChart'));
    lineChart.setOption({{
        tooltip: {{ trigger: 'axis' }},
        legend: {{ data: {json.dumps([s['name'] for s in line_series], ensure_ascii=False)}, top: 10 }},
        xAxis: {{ type: 'category', data: {json.dumps(years, ensure_ascii=False)} }},
        yAxis: {{ type: 'value', name: '文章数量' }},
        series: {json.dumps(line_series, ensure_ascii=False)}
    }});
    
    const searchInput = document.getElementById('searchInput');
    const paperTable = document.getElementById('paperTable');
    searchInput.addEventListener('input', function() {{
        const query = this.value.toLowerCase().trim();
        if (!query) {{ Array.from(paperTable.querySelectorAll('tbody tr')).forEach(r => r.style.display = ''); return; }}
        const kws = query.split(/\s+/);
        let matched = 0;
        Array.from(paperTable.querySelectorAll('tbody tr')).forEach(r => {{
            const title = r.getAttribute('data-title');
            const cats = r.getAttribute('data-categories');
            const match = kws.some(kw => title.includes(kw) || cats.includes(kw));
            r.style.display = match ? '' : 'none';
            if (match) matched++;
        }});
        document.getElementById('searchResults').innerHTML = '<p style="color:#667eea;font-weight:bold;">找到 ' + matched + ' 篇匹配文章</p>';
    }});
    function filterByKeyword(keyword) {{ searchInput.value = keyword; searchInput.dispatchEvent(new Event('input')); }}
    window.addEventListener('resize', function() {{ barChart.resize(); bubbleChart.resize(); lineChart.resize(); }});
</script>
</body>
</html>'''
    
    return html

def main():
    print("="*60)
    print("Transportation Research Part E 文献综述分析")
    print("="*60)
    
    print("\n步骤 1: 检索文献...")
    papers = fetch_papers()
    print(f"✓ 获取 {len(papers)} 篇文章")
    
    print("\n步骤 2-3: 提取关键词并聚类...")
    categories, keyword_freq, year_counts = categorize(papers)
    print(f"✓ 识别出 {len(categories)} 个研究领域")
    print(f"✓ 提取出 {len(keyword_freq)} 个关键词")
    
    print("\n领域分布:")
    for cat, cat_papers in sorted(categories.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"  - {CATEGORY_NAMES.get(cat, cat)}: {len(cat_papers)} 篇")
    
    print("\n步骤 4: 生成分析报告...")
    html = generate_report(papers, categories, keyword_freq, year_counts)
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    report_path = f"{OUTPUT_DIR}/TRE_2025_review.html"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✓ 报告已保存至: {report_path}")
    print(f"✓ 文件大小: {len(html)} 字符")
    
    print("\n" + "="*60)
    print("分析完成!")
    print("="*60)

if __name__ == '__main__':
    main()
