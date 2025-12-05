from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.admin import bp
from app.models import db, User, Role, SystemSetting, CapturedNews, ScrapingRule, CapturedNewsDetail, AIEngine
from functools import wraps

from tools.baidu_scraper import fetch_baidu_news, fetch_news_detail
from tools.xinhua_scraper import fetch_xinhua_news
from tools.rule_based_scraper import fetch_by_rule
import urllib.parse

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            flash('您没有权限访问此页面。')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/users')
@login_required
@admin_required
def users():
    users = User.query.all()
    roles = Role.query.all()
    return render_template('admin/users.html', users=users, roles=roles)

@bp.route('/users/add', methods=['POST'])
@login_required
@admin_required
def add_user():
    username = request.form['username']
    password = request.form['password']
    role_id = request.form['role_id']
    
    if User.query.filter_by(username=username).first():
        flash('用户名已存在。')
        return redirect(url_for('admin.users'))
        
    user = User(username=username, role_id=role_id)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    flash('用户添加成功。')
    return redirect(url_for('admin.users'))

@bp.route('/users/delete/<int:user_id>')
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.username == 'admin':
        flash('无法删除默认管理员用户。')
        return redirect(url_for('admin.users'))
        
    db.session.delete(user)
    db.session.commit()
    flash('用户删除成功。')
    return redirect(url_for('admin.users'))

@bp.route('/settings', methods=['GET', 'POST'])
@login_required
@admin_required
def settings():
    if request.method == 'POST':
        app_name = request.form.get('app_name')
        app_logo = request.form.get('app_logo')
        
        # Update app_name
        setting_name = SystemSetting.query.filter_by(key='app_name').first()
        if not setting_name:
            setting_name = SystemSetting(key='app_name')
            db.session.add(setting_name)
        setting_name.value = app_name
        
        # Update app_logo
        setting_logo = SystemSetting.query.filter_by(key='app_logo').first()
        if not setting_logo:
            setting_logo = SystemSetting(key='app_logo')
            db.session.add(setting_logo)
        setting_logo.value = app_logo
        
        db.session.commit()
        flash('设置已更新。')
        return redirect(url_for('admin.settings'))
        
    app_name = SystemSetting.query.filter_by(key='app_name').first()
    app_logo = SystemSetting.query.filter_by(key='app_logo').first()
    return render_template('admin/settings.html', 
                           app_name=app_name.value if app_name else '',
                           app_logo=app_logo.value if app_logo else '')

@bp.route('/search')
@login_required
def search():
    keyword = request.args.get('keyword')
    results = []
    if keyword:
        results = fetch_baidu_news(keyword)
    return render_template('admin/search.html', keyword=keyword, results=results)

# Data Collection Management Routes

@bp.route('/collection')
@login_required
@admin_required
def collection():
    return render_template('admin/collection.html')

@bp.route('/collection/do_collect', methods=['POST'])
@login_required
@admin_required
def do_collect():
    source = request.form.get('source', 'baidu')
    keyword = request.form.get('keyword')
    max_pages = request.form.get('max_pages', 1, type=int)
    
    if source == 'baidu' and not keyword:
        return jsonify({'success': False, 'message': '请输入采集关键字'})
    
    try:
        if source == 'xinhua':
            data = fetch_xinhua_news()
        else:
            data = fetch_baidu_news(keyword, max_pages=max_pages)
            
        return jsonify({'success': True, 'data': data})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# AI Engine Management Routes

@bp.route('/ai_engines')
@login_required
@admin_required
def ai_engines():
    engines = AIEngine.query.order_by(AIEngine.created_at.desc()).all()
    return render_template('admin/ai_engines.html', engines=engines)

@bp.route('/ai_engines/save', methods=['POST'])
@login_required
@admin_required
def save_ai_engine():
    try:
        engine_id = request.form.get('id')
        provider = request.form.get('provider')
        api_base_url = request.form.get('api_base_url')
        api_key = request.form.get('api_key')
        model_name = request.form.get('model_name')
        is_active = request.form.get('is_active') == 'on'
        
        if not provider or not api_base_url or not api_key or not model_name:
             return jsonify({'success': False, 'message': '所有字段均为必填项'})

        if engine_id:
            # Update
            engine = AIEngine.query.get_or_404(int(engine_id))
            engine.provider = provider
            engine.api_base_url = api_base_url
            engine.api_key = api_key
            engine.model_name = model_name
            engine.is_active = is_active
        else:
            # Create
            engine = AIEngine(
                provider=provider,
                api_base_url=api_base_url,
                api_key=api_key,
                model_name=model_name,
                is_active=is_active
            )
            db.session.add(engine)
            
        db.session.commit()
        return jsonify({'success': True, 'message': '保存成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@bp.route('/ai_engines/delete/<int:engine_id>', methods=['POST'])
@login_required
@admin_required
def delete_ai_engine(engine_id):
    try:
        engine = AIEngine.query.get_or_404(engine_id)
        db.session.delete(engine)
        db.session.commit()
        return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

import requests

@bp.route('/ai_engines/test_chat', methods=['POST'])
@login_required
@admin_required
def test_ai_chat():
    try:
        engine_id = request.form.get('id')
        message = request.form.get('message')
        
        if not engine_id or not message:
            return jsonify({'success': False, 'message': '参数缺失'})
            
        engine = AIEngine.query.get_or_404(engine_id)
        
        # Prepare request to AI provider (OpenAI compatible)
        url = f"{engine.api_base_url.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {engine.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": engine.model_name,
            "messages": [{"role": "user", "content": message}],
            "stream": False
        }
        
        # Make request
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            # Extract reply
            if 'choices' in result and len(result['choices']) > 0:
                reply = result['choices'][0]['message']['content']
                return jsonify({'success': True, 'reply': reply})
            else:
                return jsonify({'success': False, 'message': 'API 返回格式异常: ' + str(result)})
                
        except requests.exceptions.RequestException as e:
             return jsonify({'success': False, 'message': f'API 请求失败: {str(e)}'})
             
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# Scraping Rules Management Routes

@bp.route('/rules')
@login_required
@admin_required
def rules():
    rules_list = ScrapingRule.query.order_by(ScrapingRule.created_at.desc()).all()
    return render_template('admin/rules.html', rules=rules_list)

import json

@bp.route('/rules/save', methods=['POST'])
@login_required
@admin_required
def save_rule():
    try:
        rule_id = request.form.get('id')
        site_name = request.form.get('site_name')
        domain = request.form.get('domain')
        title_xpath = request.form.get('title_xpath')
        content_xpath = request.form.get('content_xpath')
        headers_raw = request.form.get('headers')
        
        headers_json = None
        if headers_raw:
            # Try parsing as JSON first
            try:
                json.loads(headers_raw)
                headers_json = headers_raw
            except json.JSONDecodeError:
                # Try parsing raw headers format
                headers_dict = {}
                lines = [line.strip() for line in headers_raw.strip().split('\n') if line.strip()]
                
                # Strategy 1: Key: Value (standard)
                is_colon_format = any(':' in line for line in lines)
                
                if is_colon_format:
                    # Check if it's actually colon format or just keys with colons (less likely in headers but possible)
                    # A better check is if *most* lines have colons.
                    # But let's stick to "if it looks like colon format, treat as such"
                    # UNLESS it's the alternating format where values might have colons (like URLs) but keys don't.
                    # The user input example has colons in values (https://...) but no colons in keys.
                    
                    # Let's refine: If lines are clearly alternating Key/Value (no colons in even lines, potentially colons in odd lines),
                    # treat as alternating.
                    
                    # However, "host" has no colon, "referer" has colon in value.
                    # The input provided:
                    # accept
                    # text/html...
                    # host
                    # www.scpublic.cn
                    
                    # This is definitely alternating.
                    # But "referer" value `https://...` has a colon.
                    # The key lines (0, 2, 4...) do NOT have colons typically.
                    
                    # Let's try to detect alternating format more robustly:
                    # If line 0 has no colon, it's likely alternating (Header keys usually don't have colons).
                    # Exception: Pseudo-headers like :authority start with colon.
                    # So if line 0 starts with :, it might be alternating pseudo-header OR standard format.
                    # Standard: :authority: m.bjnews.com.cn (2 colons)
                    # Alternating: :authority \n m.bjnews.com.cn (1 colon at start)
                    
                    first_line = lines[0]
                    is_likely_alternating = False
                    
                    if len(lines) % 2 == 0:
                        # Check if even lines look like keys (no internal colons usually, unless pseudo)
                        # Check if odd lines look like values
                        
                        # Heuristic: If first line has NO colon OR (starts with colon and has no other colon), it's a key in alternating format
                        # Standard ":authority: value" has 2 colons. Alternating ":authority" has 1.
                        
                        colons_in_first = first_line.count(':')
                        if colons_in_first == 0:
                             is_likely_alternating = True
                        elif colons_in_first == 1 and first_line.startswith(':'):
                             is_likely_alternating = True
                             
                    if is_likely_alternating:
                         is_colon_format = False
                    
                if is_colon_format:
                    for line in lines:
                        if ':' in line:
                            # Handle pseudo-headers in standard format ":authority: value" -> key=":authority", val="value"
                            # But split(':', 1) on ":authority: value" gives ["", "authority: value"] - WRONG for standard split
                            # Standard split usually expects "Key: Value". 
                            # If it starts with :, it's special.
                            
                            # Actually, standard headers string usually is "Key: Value". 
                            # Pseudo headers in HTTP/2 raw text might be ":authority: value" or just ":authority" key in map.
                            # But here we assume "Key: Value" string format.
                            
                            # If line starts with :, treat as pseudo header key.
                            if line.startswith(':'):
                                # Look for second colon
                                parts = line.split(':', 2)
                                if len(parts) >= 3:
                                    key = ':' + parts[1].strip()
                                    value = parts[2].strip()
                                    headers_dict[key] = value
                            else:
                                key, value = line.split(':', 1)
                                headers_dict[key.strip()] = value.strip()
                else:
                    # Strategy 2: Alternating Key \n Value (Chrome DevTools raw copy sometimes)
                    if len(lines) % 2 == 0:
                        for i in range(0, len(lines), 2):
                            key = lines[i].strip() # Don't strip trailing colon for pseudo headers like :authority
                            # If it was a standard header "Accept:", we might want to strip.
                            # But for ":authority", we don't.
                            # Chrome copy: ":authority" (no trailing colon). "accept" (no trailing colon).
                            # So generally just strip whitespace.
                            
                            # If user pasted "Key:" (with colon), we should strip it. 
                            # But we must NOT strip the leading colon of pseudo-headers.
                            if key.endswith(':') and not key.startswith(':'):
                                key = key[:-1]
                                
                            value = lines[i+1].strip()
                            # Remove surrounding quotes if present (e.g. "Chromium")
                            if value.startswith('"') and value.endswith('"'):
                                value = value[1:-1]
                            headers_dict[key] = value
                
                if headers_dict:
                    headers_json = json.dumps(headers_dict, ensure_ascii=False, indent=4)
                else:
                    # If raw parsing failed too, and it wasn't valid JSON, return error
                     return jsonify({'success': False, 'message': 'Headers 格式不正确，请提供 JSON 或标准请求头格式'})
        
        if not site_name:
             return jsonify({'success': False, 'message': '站点名称不能为空'})

        if rule_id:
            # Update
            rule = ScrapingRule.query.get_or_404(int(rule_id))
            rule.site_name = site_name
            rule.domain = domain
            rule.title_xpath = title_xpath
            rule.content_xpath = content_xpath
            rule.headers = headers_json
        else:
            # Create
            rule = ScrapingRule(
                site_name=site_name,
                domain=domain,
                title_xpath=title_xpath,
                content_xpath=content_xpath,
                headers=headers_json
            )
            db.session.add(rule)
            
        db.session.commit()
        return jsonify({'success': True, 'message': '保存成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@bp.route('/rules/delete/<int:rule_id>', methods=['POST'])
@login_required
@admin_required
def delete_rule(rule_id):
    try:
        rule = ScrapingRule.query.get_or_404(rule_id)
        db.session.delete(rule)
        db.session.commit()
        return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

# Data Repository Management Routes

@bp.route('/repository')
@login_required
@admin_required
def repository():
    # Simple pagination
    page = request.args.get('page', 1, type=int)
    per_page = 10
    pagination = CapturedNews.query.order_by(CapturedNews.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    news_items = pagination.items
    return render_template('admin/repository.html', news_items=news_items, pagination=pagination)

@bp.route('/repository/delete/<int:news_id>', methods=['POST'])
@login_required
@admin_required
def delete_news(news_id):
    try:
        news = CapturedNews.query.get_or_404(news_id)
        db.session.delete(news)
        db.session.commit()
        return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@bp.route('/repository/update/<int:news_id>', methods=['POST'])
@login_required
@admin_required
def update_news(news_id):
    try:
        news = CapturedNews.query.get_or_404(news_id)
        title = request.form.get('title')
        content = request.form.get('content')
        
        if title:
            news.title = title
        if content:
            news.content = content
            
        db.session.commit()
        return jsonify({'success': True, 'message': '更新成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@bp.route('/repository/ai_analyze/<int:news_id>', methods=['POST'])
@login_required
@admin_required
def ai_analyze(news_id):
    # Placeholder for AI analysis logic
    try:
        news = CapturedNews.query.get_or_404(news_id)
        if not news.content:
             return jsonify({'success': False, 'message': '该条数据没有正文内容，无法分析'})
             
        # Mock response for now
        mock_analysis = f"【AI分析结果】\n针对文章《{news.title}》的分析：\n本文主要讲述了相关事件的发展经过。情感倾向：中性。"
        
        return jsonify({'success': True, 'analysis': mock_analysis})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@bp.route('/repository/preview/<int:news_id>', methods=['GET'])
@login_required
@admin_required
def preview_news(news_id):
    try:
        # Check if detail exists
        detail = CapturedNewsDetail.query.filter_by(news_id=news_id).first()
        if not detail:
            # Fallback to main table content if legacy or check fails
            news = CapturedNews.query.get_or_404(news_id)
            if news.content:
                 return jsonify({'success': True, 'title': news.title, 'content': news.content})
            return jsonify({'success': False, 'message': '暂无详细内容，请先进行深度采集'})
            
        return jsonify({'success': True, 'title': detail.title or '无标题', 'content': detail.content})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@bp.route('/repository/deep_collect_by_rule/<int:news_id>', methods=['POST'])
@login_required
@admin_required
def deep_collect_by_rule(news_id):
    try:
        news = CapturedNews.query.get_or_404(news_id)
        
        # 1. Find matching rule based on site_name or domain
        # Heuristic: Check if source matches site_name
        rule = None
        
        # Try to match by site_name (fuzzy match)
        if news.source:
            # news.source might contain date "新华网四川 2023...", rule.site_name is "新华网"
            # Order by length desc to match longest site name first (specific rules)
            all_rules = ScrapingRule.query.order_by(db.func.length(ScrapingRule.site_name).desc()).all()
            for r in all_rules:
                if r.site_name in news.source:
                    rule = r
                    break
        
        # If not matched by source name, try domain matching
        if not rule and news.original_url:
            parsed_url = urllib.parse.urlparse(news.original_url)
            domain = parsed_url.netloc
            
            # Find rule where domain is substring of news domain
            rules_by_domain = ScrapingRule.query.filter(ScrapingRule.domain != None).all()
            for r in rules_by_domain:
                if r.domain and r.domain in domain:
                    rule = r
                    break
        
        if not rule:
            return jsonify({'success': False, 'message': '未找到匹配的采集规则，请先在规则库中配置'})
            
        # 2. Perform scraping
        result = fetch_by_rule(news.original_url, rule)
        
        if result and 'error' in result:
            return jsonify({'success': False, 'message': f"采集出错: {result['error']}"})
            
        if result and (result.get('content') or result.get('title')):
            # Update news
            # If result.get('title'): news.title = result['title'] # Optional: Update main title? Maybe keep original.
            
            # Save to CapturedNewsDetail
            detail = CapturedNewsDetail.query.filter_by(news_id=news.id).first()
            if not detail:
                detail = CapturedNewsDetail(news_id=news.id)
                db.session.add(detail)
            
            if result.get('title'):
                detail.title = result['title']
            if result.get('content'):
                detail.content = result['content']
                
            # Mark as deep collected in main table
            news.is_deep_collected = True
            
            db.session.commit()
            return jsonify({'success': True, 'message': '深度采集成功'})
        else:
             return jsonify({'success': False, 'message': '采集成功但未提取到有效内容，请检查XPath规则'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@bp.route('/collection/do_deep_collect', methods=['POST'])
@login_required
@admin_required
def do_deep_collect():
    url = request.form.get('url')
    if not url:
        return jsonify({'success': False, 'message': 'URL is required'})
    
    try:
        content = fetch_news_detail(url)
        return jsonify({'success': True, 'content': content})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@bp.route('/collection/save', methods=['POST'])
@login_required
@admin_required
def save_collection():
    try:
        data = request.get_json()
        items = data.get('items', [])
        count = 0
        
        for item in items:
            # Check if URL already exists
            existing = CapturedNews.query.filter_by(original_url=item.get('original_url')).first()
            if not existing:
                news = CapturedNews(
                    title=item.get('title'),
                    summary=item.get('summary'),
                    source=item.get('source'),
                    original_url=item.get('original_url'),
                    cover_url=item.get('cover'),
                    content=item.get('content'),
                    is_deep_collected=item.get('is_deep_collected', False)
                )
                db.session.add(news)
                count += 1
            else:
                # Update existing record if deep collection data is present
                if item.get('is_deep_collected'):
                    existing.content = item.get('content')
                    existing.is_deep_collected = True
                    # Update other fields if necessary, though usually URL is the key
                    count += 1 # Count updates as "saved" too
        
        db.session.commit()
        return jsonify({'success': True, 'count': count})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})
