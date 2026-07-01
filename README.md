# Douban Movie Top250 Spider

豆瓣电影 Top250 爬虫与数据分析项目，使用 requests + BeautifulSoup 爬取榜单数据，并进行统计可视化。

## 技术栈

- Python 3.9+
- requests
- BeautifulSoup4
- pandas
- matplotlib / seaborn
- openpyxl

## 项目结构

```
.
├── spider_project.py           # 爬虫主程序
├── data_analysis.py            # 数据分析与可视化
├── douban_movies.xlsx          # 爬取结果
├── requirements.txt            # 依赖
└── README.md
```

## 运行方式

1. 安装依赖
```bash
pip install requests beautifulsoup4 pandas matplotlib seaborn openpyxl
```

2. 运行爬虫
```bash
python spider_project.py
```

3. 数据分析
```bash
python data_analysis.py
```

## 主要功能

- 爬取豆瓣电影 Top250 的名称、评分、评价人数、年份、国家、简介等信息
- 处理反爬策略：请求头伪装、随机延迟、验证页面检测
- 保存原始 HTML 与 Excel 结果
- 生成评分分布、年份趋势、国家占比等可视化图表

## 说明

本项目仅供学习交流使用，请遵守豆瓣 robots.txt 与相关法律法规。
