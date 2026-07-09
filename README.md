# 🟢 LeetCode 刷题追踪器

一个桌面端 LeetCode 刷题记录查看工具，GitHub 风格热力图 + 实时数据统计。

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ 功能特性

- 📊 **GitHub 风格热力图** — 一年刷题记录一目了然
- 🔥 **连续刷题天数** — 保持你的 streak
- 📅 **今日刷题统计** — 每日目标追踪
- 📝 **最近提交列表** — 快速查看已通过的题目
- 🔄 **力扣中国 / 国际版切换** — 支持两个平台
- 💾 **本地缓存** — 减少重复请求
- 🌙 **暗黑主题** — 护眼舒适

## 🖼️ 截图

> 运行后的界面包含：用户名输入栏、统计面板、热力图、最近提交列表

## 🚀 快速开始

### 环境要求

- Python 3.8+
- pip

### 安装

```bash
git clone https://github.com/your-username/leetcode-tracker.git
cd leetcode-tracker
pip install -r requirements.txt
```

### 运行

```bash
python main.py
```

启动后在顶部输入你的 LeetCode 用户名，点击 **刷新数据** 即可。

## 📁 项目结构

```
leetcode-tracker/
├── main.py              # 程序入口
├── requirements.txt     # 依赖
├── LICENSE              # MIT 协议
├── .gitignore
└── src/
    ├── __init__.py
    ├── api_client.py    # LeetCode GraphQL API 客户端
    ├── heatmap.py       # 热力图 Canvas 组件
    └── app.py           # 主窗口 & 数据管理
```

## 🔧 技术细节

| 模块 | 说明 |
|------|------|
| `api_client.py` | 通过 GraphQL 查询力扣 API，获取提交日历和最近提交 |
| `heatmap.py` | 自定义 tkinter Canvas，绘制 GitHub 风格贡献热力图 |
| `app.py` | 主窗口 UI、多线程数据加载、本地配置与缓存持久化 |

### 数据源

- **力扣中国**: `https://leetcode.cn/graphql/`
- **国际版**: `https://leetcode.com/graphql/`

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## 📄 协议

本项目采用 [MIT](LICENSE) 协议开源。
