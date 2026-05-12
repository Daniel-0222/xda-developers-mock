### 描述

应用启动时崩溃，因为缺少 `seed_data` 模块。Flask 应用无法正常运行，所有页面都无法访问。

### 复现步骤

1. 进入 `site_sim/` 目录
2. 运行 `python app.py` 或 `flask run` 启动应用
3. 观察终端输出

### 期望行为

应用应该成功启动，数据库自动创建并填充示例数据，终端显示 Flask 开发服务器正在运行的信息。

### 实际行为

应用在启动时抛出 `ImportError: No module named 'seed_data'` 或 `ModuleNotFoundError`，因为 `app.py` 中引用了 `from seed_data import seed_database`，但 `seed_data.py` 文件不存在。应用完全无法启动。

### 补充信息

- 这是一个阻断性问题，所有后续功能都依赖于应用能够正常启动
- `app.py` 第 20 行和第 182 行都引用了 `seed_data` 模块
- 需要创建 `seed_data.py` 文件，包含填充示例文章、作者、分类、标签和优惠信息的逻辑
