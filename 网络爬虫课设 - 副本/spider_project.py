
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import os
import re
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment


class DoubanMovieSpiderEnhanced:
    def __init__(self):
        self.base_url = "https://movie.douban.com/top250"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0',
            'Referer': 'https://www.douban.com/',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'same-origin',
            'Sec-Fetch-User': '?1',
            'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
        }
        self.session = requests.Session()
        self.movies_data = []

    def get_html_content(self, page_num):
        """获取网页HTML内容"""
        try:
            if page_num == 0:
                url = self.base_url
            else:
                url = f"{self.base_url}?start={page_num * 25}"

            # 添加更长的延迟和随机性
            delay = random.uniform(2, 5)
            time.sleep(delay)

            # 使用session保持连接
            response = self.session.get(url, headers=self.headers, timeout=15)

            # 检查响应状态
            if response.status_code != 200:
                print(f"第{page_num + 1}页请求失败，状态码: {response.status_code}")
                return None

            response.encoding = 'utf-8'

            # 检查是否是验证页面
            if "verify" in response.url or "sec.douban.com" in response.url:
                print(f"第{page_num + 1}页触发了反爬验证，尝试更换策略...")
                return None

            # 保存HTML到txt文件
            self.save_html_to_txt(response.text, page_num + 1)

            return response.text

        except Exception as e:
            print(f"获取第{page_num + 1}页失败: {str(e)[:100]}")
            return None

    def save_html_to_txt(self, html_content, page_num):
        """将HTML保存到txt文件"""
        # 创建html_pages文件夹
        if not os.path.exists('html_pages'):
            os.makedirs('html_pages')

        filename = f"html_pages/page{page_num}.html.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"已保存第{page_num}页HTML到: {filename}")
        return filename

    def parse_html(self, html_content):
        if not html_content:
            return []

        # 检查是否是有效的电影页面
        if "豆瓣电影Top250" not in html_content and "item" not in html_content:
            print("页面内容异常，可能不是电影列表页面")
            return []

        soup = BeautifulSoup(html_content, 'html.parser')

        # 查找所有电影项目 - 使用更宽松的选择器
        movie_items = soup.find_all('div', class_='item')

        # 如果找不到，尝试其他选择器
        if not movie_items:
            movie_items = soup.find_all('div', attrs={'class': re.compile('item')})

        movies = []
        print(f"找到 {len(movie_items)} 个电影项目")

        for idx, item in enumerate(movie_items):
            try:
                movie_info = {}

                # 1. 排名
                rank_elem = item.find('em')
                movie_info['排名'] = rank_elem.text.strip() if rank_elem else str(idx + 1)

                # 2. 电影标题（中文）
                title_elem = item.find('span', class_='title')
                if title_elem:
                    movie_info['电影名称'] = title_elem.text.strip()
                else:
                    # 尝试其他选择器
                    title_elem = item.find('a')
                    movie_info['电影名称'] = title_elem.get('title', '').strip() if title_elem else f'电影{idx + 1}'

                # 3. 评分
                rating_elem = item.find('span', class_='rating_num')
                movie_info['评分'] = rating_elem.text.strip() if rating_elem else '0.0'

                # 4. 评价人数 - 更稳健的提取方法
                star_div = item.find('div', class_='star')
                if star_div:
                    spans = star_div.find_all('span')
                    if len(spans) >= 4:
                        rating_num_text = spans[3].text.strip()
                        # 提取数字
                        numbers = re.findall(r'\d+', rating_num_text)
                        movie_info['评价人数'] = numbers[0] if numbers else '0'
                    else:
                        movie_info['评价人数'] = '0'
                else:
                    movie_info['评价人数'] = '0'

                # 5. 年份和国家 - 从bd信息中提取
                bd_elem = item.find('p', class_='')
                if bd_elem:
                    bd_text = bd_elem.text.strip()
                    # 提取年份
                    year_match = re.search(r'(\d{4})', bd_text)
                    movie_info['年份'] = year_match.group(1) if year_match else ''

                    # 提取国家 - 改进的提取方法
                    # 国家通常在年份后面，类型前面
                    parts = bd_text.split('/')
                    if len(parts) >= 2:
                        # 尝试从不同位置提取国家
                        country_candidate = parts[1].strip() if len(parts) > 1 else ''
                        # 如果包含中文，可能是国家
                        if any('\u4e00' <= char <= '\u9fff' for char in country_candidate):
                            movie_info['国家'] = country_candidate
                        else:
                            movie_info['国家'] = '未知'
                    else:
                        movie_info['国家'] = '未知'
                else:
                    movie_info['年份'] = ''
                    movie_info['国家'] = '未知'

                # 6. 导演/主演 - 简化提取
                info_text = ''
                if bd_elem:
                    # 获取第一个p标签的文本，去除空白字符
                    info_text = ' '.join(bd_elem.text.split())
                movie_info['导演/主演'] = info_text[:50]  # 限制长度

                # 7. 简介
                quote_elem = item.find('span', class_='inq')
                movie_info['简介'] = quote_elem.text.strip() if quote_elem else ''

                # 8. 电影链接
                link_elem = item.find('a')
                movie_info['链接'] = link_elem.get('href', '') if link_elem else ''

                movies.append(movie_info)
                print(f"  解析电影: {movie_info['电影名称']} (排名: {movie_info['排名']})")

            except Exception as e:
                print(f"解析第{idx + 1}个电影项目时出错: {str(e)[:50]}")
                continue

        return movies

    def crawl(self, pages=10):
        """爬取指定页数的电影数据"""
        print("开始爬取豆瓣电影Top250数据...")
        print("注意：为了避免反爬，每页之间有2-5秒的延迟")

        for page in range(pages):
            print(f"\n正在爬取第 {page + 1} 页...")

            # 获取HTML内容
            html = self.get_html_content(page)

            if html:
                # 解析HTML
                movies = self.parse_html(html)
                if movies:
                    self.movies_data.extend(movies)
                    print(f"第 {page + 1} 页爬取完成，获取到 {len(movies)} 部电影信息")
                else:
                    print(f"第 {page + 1} 页没有解析到电影信息")
            else:
                print(f"第 {page + 1} 页获取HTML失败")

            # 如果连续失败，尝试更换User-Agent
            if page > 0 and len(self.movies_data) == 0:
                print("检测到连续失败，更换User-Agent...")
                self.headers['User-Agent'] = self.get_random_user_agent()

        print(f"\n爬取完成！总共获取到 {len(self.movies_data)} 部电影信息")

    def get_random_user_agent(self):
        """获取随机User-Agent"""
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
        ]
        return random.choice(user_agents)

    def save_to_excel(self, filename='douban_movies.xlsx'):
        """将数据保存到Excel文件"""
        if not self.movies_data:
            print("没有数据可保存！")
            return None

        # 创建DataFrame
        df = pd.DataFrame(self.movies_data)

        # 选择要保存的列
        columns_to_save = ['排名', '电影名称', '评分', '评价人数', '年份', '国家', '导演/主演', '简介']

        # 确保所有列都存在
        available_columns = [col for col in columns_to_save if col in df.columns]
        df = df[available_columns]

        # 转换数据类型
        df['排名'] = pd.to_numeric(df['排名'], errors='coerce')
        df['评分'] = pd.to_numeric(df['评分'], errors='coerce')
        df['评价人数'] = pd.to_numeric(df['评价人数'], errors='coerce')

        # 按排名排序
        df = df.sort_values('排名').reset_index(drop=True)

        try:
            # 保存到Excel
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='豆瓣电影Top250', index=False)

                # 获取workbook和worksheet对象
                workbook = writer.book
                worksheet = writer.sheets['豆瓣电影Top250']

                # 设置列宽
                column_widths = {
                    'A': 8,  # 排名
                    'B': 30,  # 电影名称
                    'C': 10,  # 评分
                    'D': 12,  # 评价人数
                    'E': 8,  # 年份
                    'F': 15,  # 国家
                    'G': 40,  # 导演/主演
                    'H': 50  # 简介
                }

                for col, width in column_widths.items():
                    if col in worksheet.column_dimensions:
                        worksheet.column_dimensions[col].width = width

                # 设置标题样式
                for cell in worksheet[1]:
                    cell.font = Font(bold=True, size=12)
                    cell.alignment = Alignment(horizontal='center')

                # 设置数字列的对齐方式
                for row in range(2, len(df) + 2):
                    worksheet[f'A{row}'].alignment = Alignment(horizontal='center')
                    worksheet[f'C{row}'].alignment = Alignment(horizontal='center')
                    worksheet[f'D{row}'].alignment = Alignment(horizontal='center')
                    worksheet[f'E{row}'].alignment = Alignment(horizontal='center')

            print(f"数据已保存到 {filename}")
            return df

        except Exception as e:
            print(f"保存Excel文件时出错: {str(e)}")
            # 尝试简单的保存方法
            try:
                df.to_excel(filename, index=False)
                print(f"数据已保存到 {filename}（简单格式）")
                return df
            except:
                print("保存失败")
                return None

    def run(self):
        """运行爬虫"""
        self.crawl(pages=10)
        df = self.save_to_excel()
        return df


if __name__ == "__main__":
    # 创建爬虫实例
    spider = DoubanMovieSpiderEnhanced()

    # 运行爬虫
    print("=" * 60)
    print("豆瓣电影Top250爬虫程序（增强版）")
    print("=" * 60)

    try:
        df = spider.run()

        # 显示数据统计
        if df is not None and not df.empty:
            print("\n" + "=" * 60)
            print("数据统计信息:")
            print("=" * 60)
            print(f"总电影数量: {len(df)}")
            print(f"平均评分: {df['评分'].mean():.2f}")
            print(f"最高评分: {df['评分'].max():.2f}")
            print(f"最低评分: {df['评分'].min():.2f}")
            print(f"数据年份范围: {int(df['年份'].min())} - {int(df['年份'].max())}")

            print("\n数据预览（前5行）:")
            print(df.head().to_string())
        else:
            print("\n警告：没有获取到有效数据！")
            print("可能的原因：")
            print("1. 网络连接问题")
            print("2. 豆瓣反爬机制加强")
            print("3. IP被暂时限制")
            print("\n建议：")
            print("1. 检查网络连接")
            print("2. 等待一段时间再试")
            print("3. 使用代理IP")

    except Exception as e:
        print(f"程序运行出错: {str(e)}")