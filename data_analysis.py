"""
豆瓣电影Top250数据分析与可视化
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.font_manager import FontProperties
import numpy as np
import matplotlib

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False


class DataAnalyzer:
    def __init__(self, excel_file='douban_movies.xlsx'):
        self.df = pd.read_excel(excel_file)
        self.preprocess_data()

    def preprocess_data(self):
        """数据预处理"""
        # 转换数据类型
        self.df['评分'] = pd.to_numeric(self.df['评分'], errors='coerce')
        self.df['评价人数'] = pd.to_numeric(self.df['评价人数'], errors='coerce')
        self.df['年份'] = pd.to_numeric(self.df['年份'], errors='coerce')

        # 填充缺失值
        self.df['简介'].fillna('无', inplace=True)
        self.df['国家'].fillna('未知', inplace=True)

        print("数据预处理完成！")
        print(f"数据集形状: {self.df.shape}")
        print("\n数据基本信息:")
        print(self.df.info())

    def basic_statistics(self):
        """基本统计分析"""
        print("\n" + "=" * 50)
        print("基本统计分析")
        print("=" * 50)

        # 评分统计
        print(f"\n1. 评分统计:")
        print(f"   平均评分: {self.df['评分'].mean():.2f}")
        print(f"   最高评分: {self.df['评分'].max():.2f}")
        print(f"   最低评分: {self.df['评分'].min():.2f}")
        print(f"   评分标准差: {self.df['评分'].std():.2f}")

        # 年份分布
        print(f"\n2. 年份分布:")
        print(f"   最早电影年份: {int(self.df['年份'].min())}")
        print(f"   最新电影年份: {int(self.df['年份'].max())}")

        # 国家分布
        print(f"\n3. 国家分布（前5）:")
        country_counts = self.df['国家'].value_counts().head(5)
        for country, count in country_counts.items():
            print(f"   {country}: {count}部")

    def create_visualizations(self):
        """创建可视化图表"""
        plt.figure(figsize=(15, 10))

        # 1. 评分分布直方图
        plt.subplot(2, 2, 1)
        plt.hist(self.df['评分'].dropna(), bins=20, edgecolor='black', alpha=0.7)
        plt.title('豆瓣Top250电影评分分布')
        plt.xlabel('评分')
        plt.ylabel('电影数量')
        plt.grid(True, alpha=0.3)

        # 2. 评分与年份的关系
        plt.subplot(2, 2, 2)
        years = self.df['年份'].dropna().astype(int)
        ratings = self.df.loc[years.index, '评分']
        plt.scatter(years, ratings, alpha=0.6)
        plt.title('电影评分与年份的关系')
        plt.xlabel('年份')
        plt.ylabel('评分')
        plt.grid(True, alpha=0.3)

        # 3. 电影数量按年份分布
        plt.subplot(2, 2, 3)
        # 按十年分组
        self.df['十年区间'] = (self.df['年份'] // 10 * 10).astype(int)
        decade_counts = self.df['十年区间'].value_counts().sort_index()
        decade_counts.plot(kind='bar', color='skyblue')
        plt.title('各年代电影数量分布')
        plt.xlabel('年代')
        plt.ylabel('电影数量')
        plt.xticks(rotation=45)

        # 4. 评分最高的前10部电影
        plt.subplot(2, 2, 4)
        top10 = self.df.nlargest(10, '评分')[['电影名称', '评分']]
        top10 = top10.sort_values('评分', ascending=True)
        plt.barh(range(len(top10)), top10['评分'], color='lightcoral')
        plt.yticks(range(len(top10)), top10['电影名称'])
        plt.title('评分最高的前10部电影')
        plt.xlabel('评分')
        plt.tight_layout()

        plt.savefig('movie_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()

    def advanced_analysis(self):
        """高级分析"""
        print("\n" + "=" * 50)
        print("高级分析")
        print("=" * 50)

        # 1. 评分与评价人数的关系
        plt.figure(figsize=(12, 5))

        plt.subplot(1, 2, 1)
        plt.scatter(self.df['评价人数'], self.df['评分'], alpha=0.6)
        plt.title('评分与评价人数的关系')
        plt.xlabel('评价人数')
        plt.ylabel('评分')
        plt.grid(True, alpha=0.3)

        # 2. 各国电影平均评分
        plt.subplot(1, 2, 2)
        country_avg_rating = self.df.groupby('国家')['评分'].mean()
        top_countries = country_avg_rating.nlargest(8)
        top_countries.plot(kind='bar', color='lightgreen')
        plt.title('各国电影平均评分（前8）')
        plt.xlabel('国家')
        plt.ylabel('平均评分')
        plt.xticks(rotation=45)
        plt.tight_layout()

        plt.savefig('advanced_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()

        # 打印分析结果
        print(f"\n1. 评分与评价人数的相关系数: {self.df['评分'].corr(self.df['评价人数']):.3f}")
        print("\n2. 各国电影平均评分（前5）:")
        top5_countries = country_avg_rating.nlargest(5)
        for country, rating in top5_countries.items():
            print(f"   {country}: {rating:.2f}")

    def run_analysis(self):
        """运行完整分析"""
        print("开始数据分析...")
        self.basic_statistics()
        self.create_visualizations()
        self.advanced_analysis()
        print("\n数据分析完成！图表已保存为 PNG 文件。")


if __name__ == "__main__":
    analyzer = DataAnalyzer('douban_movies.xlsx')
    analyzer.run_analysis()