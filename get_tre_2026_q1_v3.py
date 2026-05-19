import urllib.request
import urllib.parse
import json
import time
from collections import Counter, defaultdict
import os

# ============ 配置 ============
JOURNAL_ISSN = "1366-5545"
START_DATE = "2026-01-01"
END_DATE = "2026-04-30"
ROWS_PER_PAGE = 50
OUTPUT_FILE = "TRE_2026_Q1_v3.html"

# ============ 领域关键词词典 ============
DOMAIN_KEYWORDS = {
    'maritime': ['maritime', 'ship', 'shipping', 'vessel', 'port', 'terminal', 'seaport', 'container', 'cargo', 'fleet', 'berth', 'quay', 'crane', 'yard', 'hinterland', 'nautical', 'freeport', 'customs', 'maritime decarbonization'],
    'green_energy': ['green', 'sustainable', 'emission', 'carbon', 'decarbonization', 'fuel', 'refuel', 'energy', 'electric', 'ev ', 'battery', 'renewable', 'environmental', 'hydrogen', 'eco-', 'sustainab', 'zero-emission', 'zev', 'green hydrogen', 'fuel cell'],
    'autonomous': ['autonomous', 'automation', 'agv', 'uav', 'drone', 'self-driving', 'unmanned', 'robot', 'robotic', 'automated', 'smart ', 'intelligent ', 'evt', 'robotaxi', 'robotic mobile'],
    'last_mile': ['last mile', 'last-mile', 'delivery', 'e-commerce', 'parcel', 'courier', 'urban delivery', 'home delivery', 'on-demand', 'crowdsourc', 'fulfillment', 'omnichannel', 'retail store'],
    'VRP_routing': ['vrp', 'vehicle routing', 'route ', 'routing', 'scheduling', 'dispatch', 'tsp', 'pickup and delivery', 'arc routing', 'traveling salesman', 'timetabling', 'roll', 'trajectory optimization'],
    'supply_chain': ['supply chain', 'supply-chain', 'procurement', 'inventory', 'warehouse', 'distribution', 'logistics', 'bullwhip', 'sourcing', 'reverse supply', 'network design', 'corrigendum'],
    'disruption': ['disruption', 'resilience', 'pandemic', 'covid', 'crisis', 'risk', 'uncertainty', 'recovery', 'robust', 'shock', 'emergency', 'humanitarian', 'product-harm', 'contamination', 'super-disruption'],
    'data_ml': ['machine learning', 'deep learning', 'neural network', 'ai ', 'artificial intelligence', 'data-driven', 'big data', 'prediction', 'forecast', 'reinforcement learning', 'neural', 'predict', 'data driven', 'graph neural', 'simulation', 'genetic algorithm', 'column-and-constraint', 'stochastic optimization'],
    'sharing_mobility': ['sharing', 'shared', 'mobility', 'ride-hailing', 'ridesharing', 'carpool', 'maas', 'bike-sharing', 'e-scooter', 'peer-to-peer', 'flexible transit', 'transit'],
    'intermodal': ['intermodal', 'multimodal', 'transshipment', 'rail', 'highway', 'inland', 'barge', 'waterway', 'dry port', 'train', 'rolling stock', 'coupling']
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

def fetch_all_papers():
    """从 Crossref API 获取全部文章"""
    all_papers = []
    offset = 0
    
    while True:
        base_url = f"https://api.crossref.org/journals/{JOURNAL_ISSN}/works"
        params = {
            'filter': f'from-pub-date:{START_DATE},until-pub-date:{END_DATE}',
            'rows': str(ROWS_PER_PAGE),
            'offset': str(offset),
            'sort': 'published',
            'order': 'desc',
            'select': 'title,author,DOI,published-print,volume,is-referenced-by-count'
        }
        query = urllib.parse.urlencode(params)
        url = f"{base_url}?{query}"
        
        try:
            print(f"  正在获取 offset={offset}...")
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Academic Bot)'})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode('utf-8'))
            
            items = data['message']['items']
            total = data['message']['total-results']
            
            if not items:
                break
            
            for item in items:
                authors = []
                for a in item.get('author', [])[:4]:
                    name = f"{a.get('given', '')} {a.get('family', '')}".strip()
                    if name:
                        authors.append(name)
                
                paper = {
                    'id': len(all_papers) + 1,
                    'title': ' '.join(item.get('title', [])) if item.get('title') else 'Untitled',
                    'authors': ', '.join(authors) + (' et al.' if len(item.get('author', [])) > 4 else ''),
                    'doi': item.get('DOI', ''),
                    'year': item.get('published-print', {}).get('date-parts', [[None]])[0][0] if item.get('published-print') else 2026,
                    'volume': item.get('volume', ''),
                    'cites': item.get('is-referenced-by-count', 0)
                }
                all_papers.append(paper)
            
            print(f"    已获取 {len(items)} 篇 (总计: {len(all_papers)}/{total})")
            
            if len(items) < ROWS_PER_PAGE or len(all_papers) >= total:
                break
            
            offset += ROWS_PER_PAGE
            time.sleep(0.3)
            
        except Exception as e:
            print(f"    错误 at offset {offset}: {e}")
            break
    
    return all_papers

def extract_keywords(title):
    """从标题提取关键词和领域"""
    t = title.lower()
    cats = set()
    kws = []
    for cat, keywords in DOMAIN_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in t:
                cats.add(cat)
                if kw not in kws:
                    kws.append(kw)
                break
    if not cats:
        cats.add('other')
    return list(cats), kws

def generate_html(papers):
    """生成交互式 HTML 报告 v3（搜索框放顶部，支持动态多关键词）"""
    
    # 预处理
    for p in papers:
        p['categories'], p['keywords'] = extract_keywords(p['title'])
    
    cat_counts = defaultdict(int)
    kw_counts = Counter()
    year_counts = defaultdict(int)
    
    for p in papers:
        for c in p['categories']:
            cat_counts[c] += 1
        for k in p['keywords']:
            kw_counts[k] += 1
        year_counts[p['year']] += 1
    
    # 排序
    cat_data = sorted(cat_counts.items(), key=lambda x: x[1], reverse=True)
    kw_data = kw_counts.most_common(30)
    years = sorted(year_counts.keys())
    
    # JS 数据
    papers_js = json.dumps(papers, ensure_ascii=False)
    cat_names_js = json.dumps([CATEGORY_NAMES.get(k, k) for k, v in cat_data], ensure_ascii=False)
    cat_keys_js = json.dumps([k for k, v in cat_data])
    cat_values_js = json.dumps([v for k, v in cat_data])
    kw_names_js = json.dumps([k for k, v in kw_data], ensure_ascii=False)
    kw_values_js = json.dumps([v for k, v in kw_data])
    years_js = json.dumps(years)
    year_values_js = json.dumps([year_counts[y] for y in years])
    
    # 领域卡片 HTML
    area_html = ''
    for cat_key, count in cat_data:
        cat_papers = [p for p in papers if cat_key in p['categories']]
        pct = round(count / len(papers) * 100, 1)
        area_html += f'<div class="area-card" onclick="showPapersByCategory(\'{cat_key}\',\'{CATEGORY_NAMES.get(cat_key, cat_key)}\')">'
        area_html += f'<h3><span>{CATEGORY_NAMES.get(cat_key, cat_key)}</span><span class="count">{count} 篇</span></h3>'
        area_html += f'<div class="progress-bar"><div class="progress-fill" style="width:{pct}%"></div></div>'
        area_html += f'<p style="color:#666;font-size:0.85em;margin-top:8px;">{pct}% | 点击查看全部文章</p></div>'
    
    # 关键词 HTML
    kw_html = ''
    for kw, count in kw_data:
        kw_html += f'<span class="keyword-badge" onclick="showPapersByKeyword(\'{kw}\')">{kw} ({count})</span>'
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Transportation Research Part E 文献综述 v3 ({len(papers)}篇文章)</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Microsoft YaHei', sans-serif; background: #f5f7fa; color: #333; line-height: 1.6; }}
        .container {{ max-width: 1500px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; border-radius: 12px; margin-bottom: 30px; text-align: center; }}
        .header h1 {{ font-size: 2.2em; margin-bottom: 10px; }}
        
        /* ===== 高级搜索框（页面顶部） ===== */
        .search-section {{ background: white; border-radius: 12px; padding: 25px; margin-bottom: 30px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); border: 2px solid #667eea; }}
        .search-section h2 {{ font-size: 1.3em; color: #333; margin-bottom: 15px; display: flex; align-items: center; gap: 10px; }}
        .search-section h2 .icon {{ font-size: 1.2em; }}
        
        .search-collapsed {{ display: flex; align-items: center; gap: 15px; cursor: pointer; padding: 15px; background: #f8f9ff; border-radius: 8px; transition: all 0.3s; }}
        .search-collapsed:hover {{ background: #e8eaff; }}
        .search-collapsed .placeholder {{ color: #888; font-size: 1em; flex: 1; }}
        .search-collapsed .expand-hint {{ color: #667eea; font-size: 0.85em; font-weight: 600; }}
        
        .search-expanded {{ display: none; }}
        .search-expanded.active {{ display: block; animation: fadeIn 0.3s ease; }}
        @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(-10px); }} to {{ opacity: 1; transform: translateY(0); }} }}
        
        .search-field-row {{ display: flex; gap: 15px; margin-bottom: 15px; align-items: end; }}
        .search-field {{ flex: 1; display: flex; flex-direction: column; }}
        .search-field label {{ font-weight: 600; color: #555; margin-bottom: 6px; font-size: 0.9em; }}
        .search-field input {{ padding: 12px 15px; border: 2px solid #ddd; border-radius: 8px; font-size: 1em; transition: border-color 0.2s; }}
        .search-field input:focus {{ outline: none; border-color: #667eea; }}
        .search-field input::placeholder {{ color: #aaa; }}
        
        .keyword-row {{ display: flex; gap: 10px; align-items: center; margin-bottom: 10px; background: #f8f9ff; padding: 10px; border-radius: 8px; }}
        .keyword-row input {{ flex: 1; padding: 10px 15px; border: 2px solid #ddd; border-radius: 6px; font-size: 0.95em; }}
        .keyword-row input:focus {{ outline: none; border-color: #667eea; }}
        .keyword-row .remove-btn {{ background: #ff6b6b; color: white; border: none; padding: 8px 12px; border-radius: 6px; cursor: pointer; font-size: 0.9em; transition: all 0.2s; }}
        .keyword-row .remove-btn:hover {{ background: #ee5a5a; }}
        
        .add-keyword-btn {{ background: #667eea; color: white; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-size: 0.95em; font-weight: 600; transition: all 0.2s; display: inline-flex; align-items: center; gap: 5px; margin-top: 5px; }}
        .add-keyword-btn:hover {{ background: #5a6fd6; transform: translateY(-1px); box-shadow: 0 4px 12px rgba(102,126,234,0.3); }}
        
        .logic-group {{ display: flex; gap: 20px; margin: 15px 0; padding: 10px 0; border-top: 1px solid #eee; }}
        .logic-option {{ display: flex; align-items: center; gap: 8px; cursor: pointer; }}
        .logic-option input[type="radio"] {{ width: 18px; height: 18px; accent-color: #667eea; cursor: pointer; }}
        .logic-option label {{ font-weight: 500; color: #555; cursor: pointer; }}
        
        .search-actions {{ display: flex; gap: 15px; margin-top: 15px; }}
        .search-btn {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: none; padding: 12px 30px; border-radius: 8px; font-size: 1em; cursor: pointer; transition: all 0.2s; font-weight: 600; }}
        .search-btn:hover {{ transform: translateY(-2px); box-shadow: 0 4px 15px rgba(102,126,234,0.4); }}
        .clear-btn {{ background: #f0f0f0; color: #666; border: 2px solid #ddd; padding: 12px 25px; border-radius: 8px; font-size: 1em; cursor: pointer; transition: all 0.2s; font-weight: 600; }}
        .clear-btn:hover {{ background: #e0e0e0; }}
        .collapse-btn {{ background: transparent; color: #667eea; border: 2px solid #667eea; padding: 12px 25px; border-radius: 8px; font-size: 1em; cursor: pointer; transition: all 0.2s; font-weight: 600; }}
        .collapse-btn:hover {{ background: #667eea; color: white; }}
        
        .search-hint {{ color: #888; font-size: 0.85em; margin-top: 10px; }}
        
        /* ===== 统计卡片 ===== */
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .stat-card {{ background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); text-align: center; cursor: pointer; transition: all 0.3s; border: 2px solid transparent; }}
        .stat-card:hover {{ transform: translateY(-5px); box-shadow: 0 8px 25px rgba(102,126,234,0.2); border-color: #667eea; }}
        .stat-card .number {{ font-size: 2.5em; font-weight: bold; color: #667eea; }}
        .stat-card .label {{ color: #666; margin-top: 5px; }}
        .stat-card .hint {{ color: #999; font-size: 0.8em; margin-top: 8px; }}
        
        .section {{ background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); margin-bottom: 30px; }}
        .section h2 {{ font-size: 1.5em; margin-bottom: 20px; color: #333; border-left: 4px solid #667eea; padding-left: 15px; }}
        .chart {{ width: 100%; height: 500px; }}
        .area-card {{ background: #f8f9fa; border-radius: 10px; padding: 20px; margin-bottom: 15px; cursor: pointer; transition: all 0.3s; border-left: 4px solid #667eea; }}
        .area-card:hover {{ background: #e8eaff; transform: translateX(5px); }}
        .area-card h3 {{ color: #333; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center; }}
        .area-card .count {{ background: #667eea; color: white; padding: 2px 12px; border-radius: 20px; font-size: 0.85em; }}
        .progress-bar {{ background: #e0e0e0; border-radius: 10px; height: 20px; margin: 10px 0; overflow: hidden; }}
        .progress-fill {{ background: linear-gradient(90deg, #667eea, #764ba2); height: 100%; border-radius: 10px; transition: width 0.5s; }}
        .keyword-badge {{ display: inline-block; padding: 6px 14px; border-radius: 20px; font-size: 0.9em; margin: 3px; cursor: pointer; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; transition: all 0.2s; }}
        .keyword-badge:hover {{ transform: scale(1.08); box-shadow: 0 4px 15px rgba(102,126,234,0.3); }}
        
        /* ===== 弹窗 ===== */
        .modal-overlay {{ display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); z-index: 1000; justify-content: center; align-items: center; padding: 20px; }}
        .modal-overlay.active {{ display: flex; }}
        .modal-content {{ background: white; border-radius: 12px; max-width: 1200px; width: 100%; max-height: 90vh; overflow: hidden; display: flex; flex-direction: column; box-shadow: 0 20px 60px rgba(0,0,0,0.3); }}
        .modal-header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px 25px; display: flex; justify-content: space-between; align-items: center; }}
        .modal-header h3 {{ font-size: 1.2em; }}
        .modal-close {{ background: rgba(255,255,255,0.2); border: none; color: white; width: 32px; height: 32px; border-radius: 50%; cursor: pointer; font-size: 1.2em; }}
        .modal-close:hover {{ background: rgba(255,255,255,0.4); }}
        .modal-body {{ overflow-y: auto; max-height: calc(90vh - 65px); }}
        .modal-search {{ padding: 15px 20px; border-bottom: 1px solid #eee; position: sticky; top: 0; background: white; z-index: 10; }}
        .modal-search input {{ width: 100%; padding: 12px 15px; border: 2px solid #e0e0e0; border-radius: 8px; font-size: 1em; }}
        .modal-search input:focus {{ outline: none; border-color: #667eea; }}
        .paper-table {{ width: 100%; border-collapse: collapse; font-size: 0.9em; }}
        .paper-table th {{ background: #f8f9fa; padding: 12px 15px; text-align: left; font-weight: 600; color: #555; position: sticky; top: 58px; z-index: 5; border-bottom: 2px solid #667eea; }}
        .paper-table td {{ padding: 12px 15px; border-bottom: 1px solid #eee; vertical-align: top; }}
        .paper-table tr:hover {{ background: #f5f7ff; }}
        .paper-table .title {{ font-weight: 500; max-width: 500px; }}
        .paper-table .title a {{ color: #667eea; text-decoration: none; }}
        .paper-table .title a:hover {{ text-decoration: underline; }}
        .tag {{ display: inline-block; padding: 3px 10px; border-radius: 15px; font-size: 0.75em; margin: 2px; background: #667eea; color: white; }}
        .year-group {{ background: #f0f2ff; padding: 8px 15px; font-weight: 600; color: #667eea; font-size: 0.9em; position: sticky; top: 106px; z-index: 4; }}
        .modal-footer {{ padding: 15px 20px; border-top: 1px solid #eee; background: #f8f9fa; display: flex; justify-content: space-between; font-size: 0.9em; color: #666; }}
        
        @media (max-width: 768px) {{
            .search-field-row {{ flex-direction: column; }}
            .stats {{ grid-template-columns: repeat(2, 1fr); }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 Transportation Research Part E</h1>
            <p>交互式文献综述分析报告 v3 | 2026年1月-4月 | 总计 <strong>{len(papers)}</strong> 篇文章</p>
        </div>
        
        <!-- ===== 高级搜索框（页面最顶部） ===== -->
        <div class="search-section">
            <h2><span class="icon">🔍</span> 高级搜索</h2>
            
            <!-- 折叠状态 -->
            <div class="search-collapsed" id="searchCollapsed" onclick="expandSearch()">
                <span class="placeholder">点击展开搜索面板，可按年份、多个关键词（AND/OR）组合搜索...</span>
                <span class="expand-hint">⬇ 点击展开</span>
            </div>
            
            <!-- 展开状态 -->
            <div class="search-expanded" id="searchExpanded">
                <div class="search-field-row">
                    <div class="search-field" style="flex: 0 0 200px;">
                        <label>📅 年份</label>
                        <input type="text" id="searchYear" placeholder="如: 2026">
                    </div>
                    <div class="search-field">
                        <label>🏷️ 关键词（点击下方按钮添加更多）</label>
                        <div id="keywordsContainer">
                            <div class="keyword-row">
                                <input type="text" class="keyword-input" placeholder="输入关键词，如: electric">
                            </div>
                        </div>
                        <button class="add-keyword-btn" onclick="addKeywordRow()">➕ 添加关键词</button>
                    </div>
                </div>
                
                <div class="logic-group">
                    <span style="font-weight:600;color:#555;">关键词匹配逻辑：</span>
                    <div class="logic-option">
                        <input type="radio" name="searchLogic" id="logicAnd" value="and" checked>
                        <label for="logicAnd">AND（同时包含所有关键词）</label>
                    </div>
                    <div class="logic-option">
                        <input type="radio" name="searchLogic" id="logicOr" value="or">
                        <label for="logicOr">OR（包含任一关键词即可）</label>
                    </div>
                </div>
                
                <div class="search-actions">
                    <button class="search-btn" onclick="performSearch()">🔍 搜索</button>
                    <button class="clear-btn" onclick="clearSearch()">🔄 清空</button>
                    <button class="collapse-btn" onclick="collapseSearch()">⬆ 收起面板</button>
                </div>
                
                <div class="search-hint">
                    💡 提示：可以只输入年份、只输入关键词，或同时输入两者。点击"添加关键词"可增加更多搜索词，支持 AND/OR 逻辑筛选。
                </div>
            </div>
        </div>
        
        <div class="stats">
            <div class="stat-card" onclick="showAllPapers()">
                <div class="number">{len(papers)}</div>
                <div class="label">总文章数</div>
                <div class="hint">👆 点击查看全部</div>
            </div>
            <div class="stat-card" onclick="showCategories()">
                <div class="number">{len(cat_data)}</div>
                <div class="label">研究领域</div>
                <div class="hint">👆 点击查看详情</div>
            </div>
            <div class="stat-card" onclick="showKeywords()">
                <div class="number">{len(kw_data)}</div>
                <div class="label">核心关键词</div>
                <div class="hint">👆 点击查看全部</div>
            </div>
            <div class="stat-card" onclick="showYearDist()">
                <div class="number">{len(years)}</div>
                <div class="label">发表年份</div>
                <div class="hint">👆 点击查看分布</div>
            </div>
        </div>
        
        <div class="section">
            <h2>📊 各领域文章数量分布（点击柱状查看文章）</h2>
            <div id="barChart" class="chart"></div>
        </div>
        
        <div class="section">
            <h2>🔍 关键词频次气泡图（点击气泡查看文章）</h2>
            <div id="bubbleChart" class="chart"></div>
        </div>
        
        <div class="section">
            <h2>📝 研究领域详细分析（点击卡片查看文章）</h2>
            {area_html}
        </div>
        
        <div class="section">
            <h2>🏷️ 核心关键词（点击标签查看文章）</h2>
            <div style="display:flex;flex-wrap:wrap;gap:10px;padding:10px 0;">
                {kw_html}
            </div>
        </div>
    </div>

    <div class="modal-overlay" id="paperModal" onclick="closeModal(event)">
        <div class="modal-content" onclick="event.stopPropagation()">
            <div class="modal-header">
                <h3 id="modalTitle">文章列表</h3>
                <button class="modal-close" onclick="closeModal()">✕</button>
            </div>
            <div class="modal-body">
                <div class="modal-search">
                    <input type="text" id="modalSearch" placeholder="🔍 在列表中搜索文章标题或关键词..." oninput="filterModalPapers()">
                </div>
                <div id="modalTableContainer"></div>
            </div>
            <div class="modal-footer">
                <span id="modalCount">共 0 篇文章</span>
                <span>💡 点击标题跳转期刊页面</span>
            </div>
        </div>
    </div>

    <script>
        const PAPERS = {papers_js};
        const CATEGORY_NAMES = {json.dumps(CATEGORY_NAMES, ensure_ascii=False)};
        
        // ===== 搜索面板展开/收起 =====
        function expandSearch() {{
            document.getElementById('searchCollapsed').style.display = 'none';
            document.getElementById('searchExpanded').classList.add('active');
        }}
        
        function collapseSearch() {{
            document.getElementById('searchExpanded').classList.remove('active');
            document.getElementById('searchCollapsed').style.display = 'flex';
        }}
        
        // ===== 动态添加/删除关键词行 =====
        let keywordRowCount = 1;
        
        function addKeywordRow() {{
            keywordRowCount++;
            const container = document.getElementById('keywordsContainer');
            const row = document.createElement('div');
            row.className = 'keyword-row';
            row.innerHTML = `
                <input type="text" class="keyword-input" placeholder="关键词 ${keywordRowCount}">
                <button class="remove-btn" onclick="removeKeywordRow(this)">✕ 删除</button>
            `;
            container.appendChild(row);
        }}
        
        function removeKeywordRow(btn) {{
            const row = btn.parentElement;
            row.remove();
            // 重新编号placeholder
            const rows = document.querySelectorAll('.keyword-row');
            rows.forEach((r, i) => {{
                const input = r.querySelector('.keyword-input');
                if (input && !r.querySelector('.remove-btn')) {{
                    input.placeholder = '输入关键词';
                }} else if (input) {{
                    input.placeholder = `关键词 ${{i + 1}}`;
                }}
            }});
            keywordRowCount = rows.length;
        }}
        
        // ===== 高级搜索功能 =====
        function performSearch() {{
            const yearInput = document.getElementById('searchYear').value.trim();
            const logic = document.querySelector('input[name="searchLogic"]:checked').value;
            
            // 收集所有关键词
            const keywordInputs = document.querySelectorAll('.keyword-input');
            const keywords = [];
            keywordInputs.forEach(input => {{
                const val = input.value.trim().toLowerCase();
                if (val) keywords.push(val);
            }});
            
            let results = [...PAPERS];
            let filterDesc = [];
            
            // 年份筛选
            if (yearInput) {{
                results = results.filter(p => String(p.year) === yearInput);
                filterDesc.push(`年份=${{yearInput}}`);
            }}
            
            // 关键词筛选
            if (keywords.length > 0) {{
                results = results.filter(p => {{
                    const text = (p.title + ' ' + p.keywords.join(' ')).toLowerCase();
                    if (logic === 'and') {{
                        return keywords.every(kw => text.includes(kw));
                    }} else {{
                        return keywords.some(kw => text.includes(kw));
                    }}
                }});
                filterDesc.push(`关键词[${{logic.toUpperCase()}}]=${{keywords.join(', ')}}`);
            }}
            
            // 展示结果
            const title = `🔍 搜索结果: ${{filterDesc.join(' + ') || '全部文章'}} — ${{results.length}} 篇`;
            currentModalPapers = results;
            showModal(title, results);
        }}
        
        function clearSearch() {{
            document.getElementById('searchYear').value = '';
            const container = document.getElementById('keywordsContainer');
            container.innerHTML = `
                <div class="keyword-row">
                    <input type="text" class="keyword-input" placeholder="输入关键词，如: electric">
                </div>
            `;
            keywordRowCount = 1;
        }}
        
        // ===== 弹窗系统 =====
        function showModal(title, papers) {{
            document.getElementById('modalTitle').textContent = title;
            document.getElementById('modalSearch').value = '';
            renderModalTable(papers);
            document.getElementById('paperModal').classList.add('active');
            document.body.style.overflow = 'hidden';
        }}
        
        function closeModal(event) {{
            if (event && event.target !== document.getElementById('paperModal')) return;
            document.getElementById('paperModal').classList.remove('active');
            document.body.style.overflow = '';
        }}
        
        function renderModalTable(papers) {{
            let html = '<table class="paper-table"><thead><tr><th>#</th><th>文章标题</th><th>作者</th><th>年份</th><th>类别</th><th>被引</th><th>链接</th></tr></thead><tbody>';
            const byYear = {{}};
            papers.forEach(p => {{ byYear[p.year] = byYear[p.year] || []; byYear[p.year].push(p); }});
            Object.keys(byYear).sort((a,b)=>b-a).forEach(year => {{
                html += `<tr><td colspan="7" class="year-group">📅 ${{year}}年 (${{byYear[year].length}} 篇)</td></tr>`;
                byYear[year].forEach(p => {{
                    const cats = p.categories.map(c => `<span class="tag">${{CATEGORY_NAMES[c] || c}}</span>`).join(' ');
                    html += `<tr>
                        <td>${{p.id}}</td>
                        <td class="title"><a href="https://doi.org/${{p.doi}}" target="_blank">${{p.title}}</a></td>
                        <td>${{p.authors}}</td>
                        <td>${{p.year}}</td>
                        <td>${{cats}}</td>
                        <td>${{p.cites}}</td>
                        <td><a href="https://doi.org/${{p.doi}}" target="_blank" style="color:#667eea;">🔗 DOI</a></td>
                    </tr>`;
                }});
            }});
            html += '</tbody></table>';
            document.getElementById('modalTableContainer').innerHTML = html;
            document.getElementById('modalCount').textContent = `共 ${{papers.length}} 篇文章`;
        }}
        
        function filterModalPapers() {{
            const q = document.getElementById('modalSearch').value.toLowerCase();
            const rows = document.querySelectorAll('.paper-table tbody tr:not(.year-group)');
            let visible = 0;
            rows.forEach(r => {{
                const show = !q || r.textContent.toLowerCase().includes(q);
                r.style.display = show ? '' : 'none';
                if (show) visible++;
            }});
            document.getElementById('modalCount').textContent = `显示 ${{visible}} 篇 / 共 ${{currentModalPapers.length}} 篇`;
        }}
        
        let currentModalPapers = [];
        function showAllPapers() {{ currentModalPapers = PAPERS; showModal('📚 全部文章列表', PAPERS); }}
        
        function showCategories() {{
            let html = '<table class="paper-table"><thead><tr><th>领域</th><th>文章数</th><th>占比</th><th>操作</th></tr></thead><tbody>';
            {cat_keys_js}.forEach((k,i) => {{
                const name = CATEGORY_NAMES[k] || k;
                const count = {cat_values_js}[i];
                const pct = ((count/{len(papers)})*100).toFixed(1);
                html += `<tr><td><strong>${{name}}</strong></td><td>${{count}}</td><td>${{pct}}%</td><td><button onclick="showPapersByCategory('${{k}}','${{name}}')" style="padding:4px 12px;background:#667eea;color:white;border:none;border-radius:4px;cursor:pointer;">查看</button></td></tr>`;
            }});
            html += '</tbody></table>';
            document.getElementById('modalTitle').textContent = '📂 研究领域详情';
            document.getElementById('modalSearch').style.display = 'none';
            document.getElementById('modalTableContainer').innerHTML = html;
            document.getElementById('modalCount').textContent = '';
            document.getElementById('paperModal').classList.add('active');
        }}
        
        function showKeywords() {{
            let html = '<div style="padding:20px;display:flex;flex-wrap:wrap;gap:10px;">';
            {kw_names_js}.forEach(kw => {{
                const count = PAPERS.filter(p => p.keywords.includes(kw)).length;
                html += `<span class="keyword-badge" onclick="showPapersByKeyword('${{kw}}')">${{kw}} (${{count}})</span>`;
            }});
            html += '</div>';
            document.getElementById('modalTitle').textContent = '🏷️ 全部核心关键词';
            document.getElementById('modalSearch').style.display = 'none';
            document.getElementById('modalTableContainer').innerHTML = html;
            document.getElementById('modalCount').textContent = '';
            document.getElementById('paperModal').classList.add('active');
        }}
        
        function showYearDist() {{
            let html = '<table class="paper-table"><thead><tr><th>年份</th><th>文章数</th><th>操作</th></tr></thead><tbody>';
            {years_js}.forEach(y => {{
                const count = PAPERS.filter(p => p.year === y).length;
                html += `<tr><td>${{y}}年</td><td>${{count}}</td><td><button onclick="showPapersByYear(${{y}})" style="padding:4px 12px;background:#667eea;color:white;border:none;border-radius:4px;cursor:pointer;">查看</button></td></tr>`;
            }});
            html += '</tbody></table>';
            document.getElementById('modalTitle').textContent = '📅 各年份文章分布';
            document.getElementById('modalSearch').style.display = 'none';
            document.getElementById('modalTableContainer').innerHTML = html;
            document.getElementById('modalCount').textContent = '';
            document.getElementById('paperModal').classList.add('active');
        }}
        
        function showPapersByCategory(catKey, catName) {{
            document.getElementById('modalSearch').style.display = 'block';
            const papers = PAPERS.filter(p => p.categories.includes(catKey));
            currentModalPapers = papers;
            showModal(`📂 ${{catName}} - ${{papers.length}}篇文章`, papers);
        }}
        
        function showPapersByKeyword(kw) {{
            document.getElementById('modalSearch').style.display = 'block';
            const papers = PAPERS.filter(p => p.keywords.includes(kw));
            currentModalPapers = papers;
            showModal(`🏷️ 关键词 "${{kw}}" - ${{papers.length}}篇文章`, papers);
        }}
        
        function showPapersByYear(year) {{
            document.getElementById('modalSearch').style.display = 'block';
            const papers = PAPERS.filter(p => p.year === year);
            currentModalPapers = papers;
            showModal(`📅 ${{year}}年 - ${{papers.length}}篇文章`, papers);
        }}
        
        // 柱状图
        const barChart = echarts.init(document.getElementById('barChart'));
        barChart.setOption({{
            tooltip: {{ trigger: 'axis' }},
            grid: {{ left: '3%', right: '4%', bottom: '10%', containLabel: true }},
            xAxis: {{ type: 'category', data: {cat_names_js}, axisLabel: {{ rotate: 35, fontSize: 11 }} }},
            yAxis: {{ type: 'value', name: '文章数量' }},
            series: [{{ data: {cat_values_js}, type: 'bar',
                itemStyle: {{ color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{{ offset: 0, color: '#667eea' }}, {{ offset: 1, color: '#764ba2' }}]) }},
                barWidth: '55%', cursor: 'pointer'
            }}]
        }});
        barChart.on('click', params => {{
            const key = {cat_keys_js}[params.dataIndex];
            const name = {cat_names_js}[params.dataIndex];
            showPapersByCategory(key, name);
        }});
        
        // 气泡图
        const bubbleChart = echarts.init(document.getElementById('bubbleChart'));
        const colors = ['#667eea','#764ba2','#f093fb','#f5576c','#4facfe','#00f2fe','#43e97b','#fa709a','#fee140','#30cfd0','#ff6b6b','#4ecdc4','#45b7d1','#96ceb4','#ffeaa7'];
        bubbleChart.setOption({{
            tooltip: {{ formatter: p => `${{p.name}}: ${{p.value[2]}} 次` }},
            series: [{{ type: 'scatter', symbolSize: d => Math.max(15, d[2] * 3),
                data: {json.dumps([[i%5, i//5, v] for i,(k,v) in enumerate(kw_data)], ensure_ascii=False)},
                label: {{ show: true, formatter: p => {kw_names_js}[p.dataIndex], fontSize: 10, position: 'top' }},
                itemStyle: {{ color: p => colors[p.dataIndex % colors.length] }},
                cursor: 'pointer'
            }}],
            xAxis: {{ show: false, type: 'value', min: -0.5, max: 4.5 }},
            yAxis: {{ show: false, type: 'value', min: -0.5, max: {max(1, (len(kw_data)-1)//5)}.5 }}
        }});
        bubbleChart.on('click', params => {{
            const kw = {kw_names_js}[params.dataIndex];
            showPapersByKeyword(kw);
        }});
        
        window.addEventListener('resize', () => {{
            barChart.resize(); bubbleChart.resize();
        }});
        document.addEventListener('keydown', e => {{ if (e.key === 'Escape') closeModal(); }});
    </script>
</body>
</html>'''
    
    return html

def main():
    print("=" * 60)
    print("Transportation Research Part E 文献综述分析 v3")
    print(f"期刊: {JOURNAL_ISSN} | 时间: {START_DATE} ~ {END_DATE}")
    print("=" * 60)
    
    print("\n[1/3] 从 Crossref API 获取文章数据...")
    papers = fetch_all_papers()
    if not papers:
        print("错误: 未能获取任何文章")
        return
    print(f"✓ 成功获取 {len(papers)} 篇文章")
    
    print("\n[2/3] 分析关键词和领域...")
    for p in papers:
        p['categories'], p['keywords'] = extract_keywords(p['title'])
    
    cat_counts = defaultdict(int)
    for p in papers:
        for c in p['categories']:
            cat_counts[c] += 1
    print(f"✓ 识别出 {len(cat_counts)} 个研究领域")
    
    print("\n[3/3] 生成交互式 HTML 报告 v3（搜索框置顶，支持动态多关键词）...")
    html = generate_html(papers)
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✓ 报告已保存: {OUTPUT_FILE}")
    print(f"✓ 文件大小: {len(html):,} 字符")
    print(f"\n{'='*60}")
    print("完成! 用浏览器打开 HTML 文件即可查看")
    print(f"{'='*60}")

if __name__ == '__main__':
    main()
