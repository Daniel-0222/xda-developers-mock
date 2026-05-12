### 描述

所有页面路由都返回 500 错误，因为 `templates/` 目录为空，没有任何 HTML 模板文件。

### 复现步骤

1. 启动应用（假设 seed_data 问题已修复）
2. 在浏览器中访问 `http://localhost:5000/`
3. 尝试访问任意页面：首页、文章页、分类页、作者页、搜索页、优惠页、标签页

### 期望行为

每个页面应该渲染对应的 HTML 内容，展示与 XDA Developers 网站类似的页面布局和内容。原始网站的首页包含导航栏、精选文章、最新文章网格等。

### 实际行为

所有页面都返回 `jinja2.exceptions.TemplateNotFound` 错误（500 Internal Server Error）。`templates/` 目录完全为空，但 `app.py` 中引用了以下模板文件：
- `index.html`（首页）
- `article.html`（文章详情页）
- `category.html`（分类页）
- `author.html`（作者页）
- `search.html`（搜索页）
- `deals.html`（优惠页）
- `tag.html`（标签页）

### 补充信息

- 这是一个阻断性问题，没有模板则整个网站无法正常显示
- 原始 XDA Developers 网站的页面风格为深色主题、卡片式布局、科技媒体风格
