import requests
from bs4 import BeautifulSoup
import json
import random
import time
from datetime import datetime
from requests.exceptions import RequestException
import hashlib
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import os


# 使用 Selenium 获取页面内容
def get_page_content_1(url):
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # 无头模式
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    service = Service(executable_path=os.environ["CHROMEDRIVER_PATH"]) if os.environ.get("CHROMEDRIVER_PATH") else Service()
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.get(url)
    time.sleep(5)  # 等待页面加载完成
    html = driver.page_source
    driver.quit()
    return html


# 报告页面的基础URL
url = 'https://www.fortinet.com/fortiguard/outbreak-alert?tab=outbreak-alerts'

# 生成随机请求头
def get_random_headers():
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.121 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Gecko/20100101 Firefox/89.0'
    ]
    return {'User-Agent': random.choice(user_agents), 'Accept-Language': 'en-US,en;q=0.9'}

# 随机延迟请求
def random_delay():
    time.sleep(random.uniform(1, 3))

# 获取页面内容（含异常重试机制）
def get_page_content_2(url, retries=3):
    for attempt in range(retries):
        try:
            response = requests.get(url, headers=get_random_headers(), timeout=10)
            if response.status_code == 200:
                return response.text
            else:
                print(f"[6] 请求失败，状态码: {response.status_code}")
        except RequestException as e:
            print(f"[6] 请求异常，重试 {attempt + 1}/{retries}：{e}")
            random_delay()
    print("[6] 最终失败，跳过此页面。")
    return None

# 解析获取报告正文
def extract_content(div_element, part_name, newline_tags=None):
    if not div_element:
        print(f"[6] 未找到 {part_name} 部分")
        return ""

    if newline_tags is None:
        newline_tags = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li', 'caption', 'td', 'th']  # 默认的换行标签

    text_content = f"-------{part_name.upper()}-------\n"

    # 遍历指定部分的所有子元素
    for element in div_element.descendants:
        # 如果元素是标签，并且属于需要换行的标签
        if element.name in newline_tags:
            if element.name == 'h1':
                text_content += "Heading 1: "
            if element.name == 'h2':
                text_content += "Heading 2: "
            if element.name == 'h3':
                text_content += "Heading 3: "
            if element.name == 'h4':
                text_content += "Heading 4: "
            if element.name == 'h5':
                text_content += "Heading 5: "
            if element.name == 'h6':
                text_content += "Heading 6: "
            text_content += element.get_text() + " \n"  # 去掉 strip=True，保留原始空格

    return text_content.strip() + "\n"

def get_content(link):
    html = get_page_content_2(link)
    if html:
        soup = BeautifulSoup(html, 'html.parser')
        #description_tag = soup.find('p', class_='article-details__description')
        #description = description_tag.get_text(strip=True) if description_tag else ""
        #main_div = soup.find('main')  # 根据trendmicro网站的结构，可能需要调整
        #main_content = extract_content(main_div, "main")
        overview_div = soup.find('div', id='pills-overview')
        overview_content = extract_content(overview_div, "overview")
        analysis_div = soup.find('div', id='pills-analysis')
        analysis_content = extract_content(analysis_div, "analysis")
        #if(overview_content!="" or analysis_content!=""):
        all_content = f"{overview_content}\n{analysis_content}"
        #else:
        #    all_content = f"{description}\n{main_content}"
        return all_content
    return ""  # 如果html为空，返回空字符串

# 解析页面内容，提取文章
def parse_page_content(html, crawled_urls, new_urls):
    if html:
        soup = BeautifulSoup(html, 'html.parser')
        report_list = soup.find_all('div', class_='alert-cell')
        print(f"[6] 总共找到 {len(report_list)} 篇文章")


        reports = []
        new_report_count = 0
        for idx, report in enumerate(report_list, start=1):
            title_element = report.find('div', class_='alert-title')
            title = title_element.get_text(strip=True) if title_element else "N/A"
            link_element = report.find('a', href=True)
            link = link_element['href'] if link_element else "N/A"
            if not link.startswith('http'):
                link = "https://www.fortiguard.com/outbreak-alert/" + link
            link_hash = hashlib.sha256(link.encode()).hexdigest()
            if link_hash in crawled_urls:
                print(f"[6] 报告 {title} 已爬取，跳过。")
                continue
            date_element = report.find('div', class_='alert-date')
            date = date_element.get_text(strip=True) if date_element else "N/A"
            formats = ["%b  %d,%Y", "%b %d, %Y", "%b %d %Y", "%B %d, %Y", "%B %d %Y"]  # 多种可能的格式

            date_obj = None
            for fmt in formats:
                try:
                    date_obj = datetime.strptime(date, fmt)
                    break
                except ValueError:
                    continue
            new_date = date_obj.strftime("%B %d, %Y")
            content = get_content(link)
            reports.append(
                {'platform': 'Fortinet', 'title': title, 'link': link, 'date': new_date, 'content': content})
            print(f"[6] 正在爬取第 {idx} 个报告:")
            print(f"Platform: Fortinet")
            print(f"Title: {title}")
            print(f"Link: {link}")
            print(f"Date: {new_date}")
            print(f"Content: \n{content[:500]}...\n")
            new_urls.add(link_hash)
            new_report_count += 1
        return reports, not report_list, new_report_count
    return [], True, 0


# 保存数据到JSON文件
def save_to_json(reports, new_urls, file, hash_file):
    try:
        with open(file, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        existing_data = []
    existing_data.extend(reports)

    existing_hash = load_crawled_urls(hash_file)
    existing_hash.update(new_urls)

    with open(file, 'w', encoding='utf-8') as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=4)
    print(f'[6] 数据已保存到 {file}')

    with open(hash_file, 'w', encoding='utf-8') as f:
        json.dump(list(existing_hash), f, ensure_ascii=False, indent=4)
    print(f'[6] 已爬取网址哈希已保存到 {hash_file}')


# 加载已爬取网址的哈希
def load_crawled_urls(hash_file):
    try:
        with open(hash_file, 'r', encoding='utf-8') as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


# 主函数
def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    json_file_path = os.path.join(os.environ.get("CTI_TEX_DATA_DIR", os.path.join(script_dir, "..", "..", "Database")), "reports.json")
    hash_file_path = os.path.join(os.environ.get("CTI_TEX_DATA_DIR", os.path.join(script_dir, "..", "..", "Database")), "reports_urls_hash.json")

    new_urls = set()
    reports = []
    crawled_urls = load_crawled_urls(hash_file_path)
    html = get_page_content_1(url)
    if html:
        new_reports, is_empty, new_report_count = parse_page_content(html, crawled_urls, new_urls)
        if is_empty:
            print("[6] 网页为空，未找到文章")
        else:
            print("[6] 成功爬取文章")
            reports.extend(new_reports)
    else:
        print("[6] 无法获取网页内容")

    save_to_json(reports, new_urls, json_file_path, hash_file_path)
    print(f'[6] 本次爬取到的新报告个数为: {new_report_count}')
    print('[6] 爬取完成')

if __name__ == '__main__':
    main()