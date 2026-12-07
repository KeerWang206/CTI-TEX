import requests
from bs4 import BeautifulSoup
import json
import random
import time
from requests.exceptions import RequestException
import hashlib
import re
import os

# 报告页面的基础URL
base_url = 'https://blog.talosintelligence.com/category/ransomware/'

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
def get_page_content(url, retries=3):
    for attempt in range(retries):
        try:
            response = requests.get(url, headers=get_random_headers(), timeout=10)
            if response.status_code == 200:
                return response.text
            else:
                print(f"[3] 请求失败，状态码: {response.status_code}")
        except RequestException as e:
            print(f"[3] 请求异常，重试 {attempt + 1}/{retries}：{e}")
            random_delay()
    print("[3] 最终失败，跳过此页面。")
    return None

# 解析获取报告正文
def extract_content(div_element, part_name, newline_tags=None):
    if not div_element:
        print(f"[3] 未找到 {part_name} 部分")
        return ""

    if newline_tags is None:
        newline_tags = ['h1', 'h2', 'h3', 'h4', 'p', 'li', 'caption', 'td', 'th']  # 默认的换行标签

    text_content = ""
    for element in div_element.descendants:
        if element.name in newline_tags:
            if element.name == 'h1':
                text_content += "Heading 1: "
            if element.name == 'h2':
                text_content += "Heading 2: "
            if element.name == 'h3':
                text_content += "Heading 3: "
            if element.name == 'h4':
                text_content += "Heading 4: "
            text_content += element.get_text() + " \n"

    return text_content.strip() + "\n"

def get_content(link):
    html = get_page_content(link)
    soup = BeautifulSoup(html, 'html.parser')
    main_div = soup.find('div', class_='post-content')
    main_content = extract_content(main_div, "main")
    return main_content

# 解析页面内容
def parse_page_content(html, crawled_urls, new_urls):
    soup = BeautifulSoup(html, 'html.parser')
    report_list = soup.find_all('div', class_="col-12 col-xl-4")  # 假设Cisco Talos Blog的报告在这个class中
    reports_num = len(report_list)
    if reports_num == 0:
        print(f"【空】")
    else:
        print(f"【{reports_num}个报告】")
    reports = []
    new_report_count = 0
    for idx, report in enumerate(report_list, start=1):
        title_element = report.find('h2')
        title = title_element.get_text(strip=True) if title_element else "N/A"
        link_element = report.find('a', href=True)
        link = link_element['href'] if link_element else "N/A"
        if not link.startswith('http'):
            link = "https://blog.talosintelligence.com" + link  # 确保链接完整
        link_hash = hashlib.sha256(link.encode()).hexdigest()
        if link_hash in crawled_urls:
            print(f"[3] 报告 {title} 已爬取，跳过。")
            continue
        date_element = report.find('span', class_="preview-attributes")
        date = date_element.get_text(strip=True) if date_element else "N/A"
        date = re.sub(r'\d{2}:\d{2}$', '', date).strip() # 去掉具体时刻（用正则匹配去掉时间部分）
        content = get_content(link)
        reports.append(
            {'platform': 'Cisco Talos Blog', 'title': title, 'link': link, 'date': date, 'content': content})
        print(f"[3] 正在爬取第 {idx} 个报告:")
        print(f"Platform: Cisco Talos Blog")
        print(f"Title: {title}")
        print(f"Link: {link}")
        print(f"Date: {date}")
        print(f"Content: \n{content[:500]}...\n")
        new_urls.add(link_hash)
        new_report_count += 1
    return reports, not report_list, new_report_count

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
    print(f'[3] 数据已保存到 {file}')

    with open(hash_file, 'w', encoding='utf-8') as f:
        json.dump(list(existing_hash), f, ensure_ascii=False, indent=4)
    print(f'[3] 已爬取网址哈希已保存到 {hash_file}')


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
    page = 1
    empty_page_count = 0
    crawled_urls = load_crawled_urls(hash_file_path)
    total_new_reports = 0

    while True:
        url = f'{base_url}/page/{page}/'
        html = get_page_content(url)
        if html:
            print(f"\n[3] 正在爬取第 {page} 页...")
            new_reports, is_empty, new_report_count = parse_page_content(html, crawled_urls, new_urls)
            total_new_reports += new_report_count
            if is_empty:
                empty_page_count += 1
            else:
                reports.extend(new_reports)
                empty_page_count = 0
        else:
            break
        page += 1
        random_delay()
        if empty_page_count >= 3:
            break

    save_to_json(reports, new_urls, json_file_path, hash_file_path)
    print(f'[3] 本次爬取到的新报告个数为: {total_new_reports}')
    print('[3] 爬取完成')

if __name__ == '__main__':
    main()