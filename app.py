"""
码上进化 — AI全栈开发日记
Flask动态博客 + Matter.js物理引擎
"""
from flask import Flask, render_template, jsonify, request
import markdown
import os
import json
import glob
from datetime import datetime

app = Flask(__name__,
    static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static'),
    template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
)

# ============================================================
# Blog Posts Data (in production, use a database)
# ============================================================
POSTS = [
    {
        "id": 1,
        "slug": "why-i-start-blogging",
        "title": "我为什么开始写博客",
        "tag": "story",
        "tag_label": "个人故事",
        "excerpt": "我第一次对编程产生兴趣，是高中那会儿看到表哥坐在电脑前敲代码。那时候连'运维'是什么都不知道，只觉得屏幕上一行行东西敲进去，电脑就会有反应，好像在和机器交流一样……",
        "date": "2026-07-12",
        "read_time": "8 分钟",
        "featured": True,
        "content_file": "post-01.md"
    },
    {
        "id": 2,
        "slug": "auto-file-organizer",
        "title": "用 Python 做一个自动整理文件夹的小工具",
        "tag": "tutorial",
        "tag_label": "入门科普",
        "excerpt": "适合新手入门的第一个 Python 实战项目。用 pathlib + shutil 自动按文件类型整理下载目录，顺手学会文件操作、异常处理和脚本封装。",
        "date": "2026-07-14",
        "read_time": "8 分钟",
        "content_file": "post-02.md"
    },
    {
        "id": 3,
        "slug": "python-toolbox",
        "title": "我的 Python 工具箱：按场景整理的实用库清单",
        "tag": "resource",
        "tag_label": "资源整理",
        "excerpt": "把我平时常用的 Python 库按数据处理、可视化、Web、AI、自动化几个方向整理了一遍。不是堆名单，而是讲清楚每个库到底适合拿来做什么。",
        "date": "2026-07-15",
        "read_time": "6 分钟",
        "content_file": "post-03.md"
    },
    {
        "id": 4,
        "slug": "excel-to-python",
        "title": "从 Excel 到 Python：数据分析的第一步怎么跨出去",
        "tag": "tutorial",
        "tag_label": "入门科普",
        "excerpt": "如果你已经会用 Excel，但想开始学 Python 做数据分析，这篇文章就是写给你的。用同一份数据，对比两种处理方式的差别。",
        "date": "2026-07-17",
        "read_time": "8 分钟",
        "content_file": "post-04.md"
    },
    {
        "id": 5,
        "slug": "learn-by-doing",
        "title": "为什么我不建议「学完基础再做项目」",
        "tag": "opinion",
        "tag_label": "深度观点",
        "excerpt": "很多人总想等基础学完再动手，结果越学越不敢做。结合我自己的经历，我更相信边做边学，问题会逼着你真正理解知识。",
        "date": "2026-07-19",
        "read_time": "7 分钟",
        "content_file": "post-05.md"
    },
    {
        "id": 6,
        "slug": "ai-job-platform-architecture",
        "title": "从零搭建 AI 就业服务平台：我是怎么做架构设计的",
        "tag": "opinion",
        "tag_label": "深度观点",
        "excerpt": "不是单纯展示技术栈，而是复盘一个完整项目从需求梳理、前后端拆分、数据库设计到部署方案的思路。",
        "date": "2026-07-21",
        "read_time": "12 分钟",
        "content_file": "post-06.md"
    },
    {
        "id": 7,
        "slug": "tfrs-two-tower",
        "title": "用 TensorFlow Recommenders 做一个双塔推荐系统",
        "tag": "tutorial",
        "tag_label": "入门科普",
        "excerpt": "从推荐系统最常见的双塔结构讲起，尽量用直白的方式解释用户塔、物品塔、embedding 和召回到底是什么。",
        "date": "2026-07-24",
        "read_time": "10 分钟",
        "content_file": "post-07.md"
    },
    {
        "id": 8,
        "slug": "dify-voice-interaction",
        "title": "Dify + 语音交互：打造会说话的 AI 助手",
        "tag": "tutorial",
        "tag_label": "入门科普",
        "excerpt": "ASR 语音识别 + LLM 大模型 + TTS 语音合成，全链路集成。从 API 调用到完整语音交互系统。",
        "date": "2026-07-28",
        "read_time": "9 分钟",
        "content_file": "post-08.md"
    },
    {
        "id": 9,
        "slug": "freelance-lessons",
        "title": "接「代做」项目教会我的三件事",
        "tag": "story",
        "tag_label": "个人故事",
        "excerpt": "从代做经历中提炼出的需求理解、快速交付、质量把控的实战经验。不是教你怎么接单，而是怎么成长。",
        "date": "2026-07-30",
        "read_time": "6 分钟",
        "content_file": "post-09.md"
    },
    {
        "id": 10,
        "slug": "multi-agent-talenlink",
        "title": "Multi-Agent 协作系统设计：TalenLink 项目复盘",
        "tag": "opinion",
        "tag_label": "深度观点",
        "excerpt": "多智能体编排、通信机制、任务分配的架构思考，附架构图和流程图。",
        "date": "2026-08-02",
        "read_time": "15 分钟",
        "content_file": "post-10.md"
    },
    {
        "id": 11,
        "slug": "hermes-feishu-bot",
        "title": "我用 Hermes Agent 搭了一个飞书机器人",
        "tag": "story",
        "tag_label": "个人故事",
        "excerpt": "从想法到部署的全过程，踩过的坑（WebSocket 模式、权限配置、定时任务）和解决方案。",
        "date": "2026-08-05",
        "read_time": "7 分钟",
        "content_file": "post-11.md"
    },
    {
        "id": 12,
        "slug": "yolo-campus-security",
        "title": "校园安防系统：YOLO + 手势识别实战",
        "tag": "tutorial",
        "tag_label": "入门科普",
        "excerpt": "计算机视觉在校园安全场景的应用，从模型选型到实时检测的完整实现。",
        "date": "2026-08-08",
        "read_time": "11 分钟",
        "content_file": "post-12.md"
    },
    {
        "id": 13,
        "slug": "ai-dev-environment",
        "title": "AI 开发环境搭建指南：从 Anaconda 到 GPU 加速",
        "tag": "resource",
        "tag_label": "资源整理",
        "excerpt": "完整的 AI 开发环境配置教程，涵盖 Python 虚拟环境、CUDA 配置、常用框架安装、国内镜像源。",
        "date": "2026-08-11",
        "read_time": "8 分钟",
        "content_file": "post-13.md"
    },
    {
        "id": 14,
        "slug": "ev-data-analysis",
        "title": "新能源汽车数据里的秘密：一次数据分析实验",
        "tag": "opinion",
        "tag_label": "深度观点",
        "excerpt": "用数据驱动的视角分析新能源汽车行业趋势，展示数据分析如何产生商业洞察。",
        "date": "2026-08-14",
        "read_time": "10 分钟",
        "content_file": "post-14.md"
    },
    {
        "id": 15,
        "slug": "auto-answer-system",
        "title": "自动化答题系统是怎么实现的",
        "tag": "tutorial",
        "tag_label": "入门科普",
        "excerpt": "爬虫 + NLP + 自动化流程的技术拆解，从需求分析到系统实现。",
        "date": "2026-08-18",
        "read_time": "8 分钟",
        "content_file": "post-15.md"
    },
    {
        "id": 16,
        "slug": "2026-h1-review",
        "title": "从数据分析到 AI 开发：我的 2026 上半年复盘",
        "tag": "story",
        "tag_label": "个人故事",
        "excerpt": "半年成长总结，项目列表、技能树变化、踩过的坑、下阶段计划。",
        "date": "2026-08-21",
        "read_time": "9 分钟",
        "content_file": "post-16.md"
    },
    {
        "id": 17,
        "slug": "data-analysis-template",
        "title": "Python 数据分析项目模板：拿来就能用的代码框架",
        "tag": "resource",
        "tag_label": "资源整理",
        "excerpt": "标准化的项目目录结构、常用函数封装、数据清洗模板、可视化模板。",
        "date": "2026-08-25",
        "read_time": "7 分钟",
        "content_file": "post-17.md"
    },
    {
        "id": 18,
        "slug": "book-drifting-gamification",
        "title": "图书漂流站：游戏化设计在阅读推广中的应用",
        "tag": "opinion",
        "tag_label": "深度观点",
        "excerpt": "从游戏化理论出发，分析图书漂流站的互动系统设计，探讨技术如何促进阅读。",
        "date": "2026-08-28",
        "read_time": "10 分钟",
        "content_file": "post-18.md"
    },
    {
        "id": 19,
        "slug": "nlp-business-analysis",
        "title": "商务文本智能分析：NLP 在商业场景的落地",
        "tag": "tutorial",
        "tag_label": "入门科普",
        "excerpt": "文本分类、情感分析、关键词提取在商务场景中的实际应用。",
        "date": "2026-09-01",
        "read_time": "9 分钟",
        "content_file": "post-19.md"
    },
    {
        "id": 20,
        "slug": "cv-beginner-guide",
        "title": "计算机视觉入门指南：从安装到第一个项目",
        "tag": "resource",
        "tag_label": "资源整理",
        "excerpt": "OpenCV + YOLO 入门路线图，推荐学习资源、数据集、社区。",
        "date": "2026-09-04",
        "read_time": "7 分钟",
        "content_file": "post-20.md"
    },
    {
        "id": 21,
        "slug": "agent-future",
        "title": "AI Agent 的未来：从工具到伙伴的进化",
        "tag": "opinion",
        "tag_label": "深度观点",
        "excerpt": "结合自己的 Agent 开发经验，探讨 Agent 技术的发展方向和可能的应用场景。",
        "date": "2026-09-08",
        "read_time": "12 分钟",
        "content_file": "post-21.md"
    },
    {
        "id": 22,
        "slug": "ai-tech-stack-2026h2",
        "title": "2026 下半年值得学习的 AI 技术栈",
        "tag": "resource",
        "tag_label": "资源整理",
        "excerpt": "前沿技术盘点：Agent 框架、多模态模型、RAG 优化、端侧部署，附学习路径。",
        "date": "2026-09-11",
        "read_time": "8 分钟",
        "content_file": "post-22.md"
    },
]

PROJECTS = [
    {
        "id": 1,
        "slug": "ai-job-platform",
        "title": "AI 就业服务平台",
        "image": "/static/images/projects/ai-job.svg",
        "desc": "学生端 + 教师端双系统，Dark Mode + Glassmorphism 设计，AI 聊天面板（SSE 流式），Docker 容器化部署。经历 V1-V7 共 7 个版本迭代。",
        "tech": ["Flask", "Vue.js", "Docker", "SQLite", "SSE"],
        "gradient": "linear-gradient(135deg, rgba(99,102,241,0.2), rgba(139,92,246,0.2))",
        "demo_url": None
    },
    {
        "id": 2,
        "slug": "talenlink",
        "title": "TalenLink 多 Agent 协作系统",
        "image": "/static/images/projects/agent.svg",
        "desc": "多智能体协作架构，UniApp 跨平台前端，挑战系统、职位匹配、消息系统。丰富的可视化架构文档。",
        "tech": ["Multi-Agent", "UniApp", "Python", "SQLite"],
        "gradient": "linear-gradient(135deg, rgba(6,182,212,0.2), rgba(34,197,94,0.2))",
        "demo_url": None
    },
    {
        "id": 3,
        "slug": "recommendation-system",
        "title": "推荐系统（双塔模型）",
        "image": "/static/images/projects/recommend.svg",
        "desc": "基于 TensorFlow Recommenders 的双塔推荐系统，用户塔 + 物品塔架构，多维特征 embedding 融合。",
        "tech": ["TensorFlow", "TFRS", "Python", "Embedding"],
        "gradient": "linear-gradient(135deg, rgba(251,146,60,0.2), rgba(239,68,68,0.2))",
        "demo_url": None
    },
    {
        "id": 4,
        "slug": "campus-security",
        "title": "校园安防系统",
        "image": "/static/images/projects/security.svg",
        "desc": "YOLO-World 目标检测 + 手势识别 + 雷达可视化，实时视频流处理，WebSocket 告警推送。",
        "tech": ["YOLO", "OpenCV", "Flask", "WebSocket", "Qt"],
        "gradient": "linear-gradient(135deg, rgba(239,68,68,0.2), rgba(251,146,60,0.2))",
        "demo_url": None
    },
    {
        "id": 5,
        "slug": "dify-voice",
        "title": "Dify 语音交互应用",
        "image": "/static/images/projects/voice.svg",
        "desc": "ASR 语音识别 + Dify 工作流 API + TTS 语音合成，全链路语音交互系统。支持流式与非流式两种模式。",
        "tech": ["Dify", "Vosk", "TTS", "Python"],
        "gradient": "linear-gradient(135deg, rgba(139,92,246,0.2), rgba(99,102,241,0.2))",
        "demo_url": None
    },
    {
        "id": 6,
        "slug": "ecommerce-analysis",
        "title": "电商数据分析看板",
        "image": "/static/images/projects/ecommerce.svg",
        "desc": "完整的电商数据分析可视化看板：月度趋势、品类占比、省份分布、24小时订单热力图。ECharts 驱动。",
        "tech": ["Python", "ECharts", "pandas", "数据可视化"],
        "gradient": "linear-gradient(135deg, rgba(99,254,19,0.15), rgba(34,197,94,0.15))",
        "demo_url": "/demos/ecommerce.html"
    },
    {
        "id": 7,
        "slug": "ev-analysis",
        "title": "新能源汽车市场分析",
        "image": "/static/images/projects/ev.svg",
        "desc": "2025年新能源汽车市场趋势分析：品牌销量、动力类型变化、价格区间、各省保有量与充电桩对比。",
        "tech": ["Python", "ECharts", "pandas", "行业分析"],
        "gradient": "linear-gradient(135deg, rgba(6,182,212,0.15), rgba(99,102,241,0.15))",
        "demo_url": "/demos/ev-dashboard.html"
    },
    {
        "id": 8,
        "slug": "midea-finance",
        "title": "美的集团财务分析仪表板",
        "image": "/static/images/projects/ecommerce.svg",
        "desc": "上市公司财务数据可视化：营收趋势、利润分析、资产负债结构、现金流分析。交互式 ECharts 仪表板。",
        "tech": ["Python", "ECharts", "pandas", "财务分析"],
        "gradient": "linear-gradient(135deg, rgba(251,146,60,0.15), rgba(239,68,68,0.15))",
        "demo_url": "/demos/midea-finance.html"
    },
    {
        "id": 9,
        "slug": "chain-store",
        "title": "连锁店经营分析报表",
        "image": "/static/images/projects/ecommerce.svg",
        "desc": "连锁门店经营数据可视化报表：门店对比、销售趋势、品类分析、区域分布。完整的 BI 分析看板。",
        "tech": ["Python", "ECharts", "pandas", "BI报表"],
        "gradient": "linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.15))",
        "demo_url": "/demos/chain-store.html"
    },
    {
        "id": 10,
        "slug": "insurance-dashboard",
        "title": "保险行业数据看板",
        "image": "/static/images/projects/ecommerce.svg",
        "desc": "保险行业数据分析可视化：保费趋势、理赔分布、客户画像、产品对比。数据驱动的决策支持。",
        "tech": ["Python", "ECharts", "pandas", "保险分析"],
        "gradient": "linear-gradient(135deg, rgba(34,197,94,0.15), rgba(6,182,212,0.15))",
        "demo_url": "/demos/insurance.html"
    },
    {
        "id": 11,
        "slug": "erp-dashboard",
        "title": "ERP 管理仪表板",
        "image": "/static/images/projects/ai-job.svg",
        "desc": "企业资源管理系统可视化仪表板：库存管理、订单跟踪、财务概览、供应链分析。",
        "tech": ["Python", "ECharts", "Flask", "ERP"],
        "gradient": "linear-gradient(135deg, rgba(139,92,246,0.15), rgba(99,102,241,0.15))",
        "demo_url": "/demos/erp.html"
    },
    {
        "id": 12,
        "slug": "text-analysis",
        "title": "商务文本智能分析",
        "image": "/static/images/projects/voice.svg",
        "desc": "NLP 在商业场景的落地应用：文本分类、情感分析、关键词提取、词云可视化。",
        "tech": ["Python", "NLP", "jieba", "文本分析"],
        "gradient": "linear-gradient(135deg, rgba(251,146,60,0.15), rgba(239,68,68,0.15))",
        "demo_url": "/demos/text-analysis.html"
    },
]


# ============================================================
# Routes
# ============================================================

@app.route('/')
def home():
    featured = [p for p in POSTS if p.get('featured')]
    latest = [p for p in POSTS if not p.get('featured')][:6]
    return render_template('index.html', featured=featured, latest=latest, projects=PROJECTS[:6])


@app.route('/blog')
def blog():
    tag = request.args.get('tag', 'all')
    if tag == 'all':
        posts = POSTS
    else:
        posts = [p for p in POSTS if p['tag'] == tag]
    return render_template('blog.html', posts=posts, current_tag=tag)


@app.route('/post/<slug>')
def post_detail(slug):
    post = next((p for p in POSTS if p['slug'] == slug), None)
    if not post:
        return render_template('404.html'), 404

    # Load markdown content
    content_html = ""
    content_path = os.path.join(app.root_path, 'content', post.get('content_file', ''))
    if os.path.exists(content_path):
        with open(content_path, 'r', encoding='utf-8') as f:
            md_content = f.read()
        content_html = markdown.markdown(md_content, extensions=['fenced_code', 'tables', 'codehilite'])

    return render_template('post.html', post=post, content_html=content_html)


@app.route('/demos/<path:filename>')
def demo_page(filename):
    """Serve interactive demo pages."""
    return app.send_static_file(f'demos/{filename}')


@app.route('/projects')
def projects():
    return render_template('projects.html', projects=PROJECTS)


@app.route('/about')
def about():
    return render_template('about.html')


# ============================================================
# API Endpoints (for AJAX filtering etc.)
# ============================================================

@app.route('/api/posts')
def api_posts():
    tag = request.args.get('tag', 'all')
    if tag == 'all':
        return jsonify(POSTS)
    return jsonify([p for p in POSTS if p['tag'] == tag])


@app.route('/api/projects')
def api_projects():
    return jsonify(PROJECTS)


# ============================================================
# Error Handlers
# ============================================================

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
