import requests
from bs4 import BeautifulSoup
import json
import random
import time
from requests.exceptions import RequestException
import hashlib
import os

# 初始页面URL
base_url = 'https://thehackernews.com/search/label/Cyber%20Attack'

def get_random_headers():
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.121 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Gecko/20100101 Firefox/89.0'
    ]
    return {'User-Agent': random.choice(user_agents), 'Accept-Language': 'en-US,en;q=0.9'}

def random_delay():
    time.sleep(random.uniform(1, 3))

def get_page_content(url, retries=3):
    for attempt in range(retries):
        try:
            response = requests.get(url, headers=get_random_headers(), timeout=10)
            if response.status_code == 200:
                return response.text
            else:
                print(f"[7] 请求失败，状态码: {response.status_code}")
        except RequestException as e:
            print(f"[7] 请求异常，重试 {attempt + 1}/{retries}：{e}")
            random_delay()
    print("[7] 最终失败，跳过此页面。")
    return None

def extract_content(div_element, part_name, newline_tags=None):
    if not div_element:
        print(f"[7] 未找到 {part_name} 部分")
        return ""

    if newline_tags is None:
        newline_tags = ['h1', 'h2', 'h3', 'h4', 'p', 'li', 'caption', 'td', 'th']

    text_content = ""
    for element in div_element.descendants:
        if element.name in newline_tags:
            text_content += element.get_text(strip=True) + "\n"
    return text_content.strip()

def get_content(link):
    html = get_page_content(link)
    if not html:
        return ""
    soup = BeautifulSoup(html, 'html.parser')
    article_body = soup.find('div', class_='articlebody clear cf')
    if not article_body:
        article_body = soup.find('div', class_='post-content')  # 有些页面结构略有不同
    main_content = extract_content(article_body, "main")
    return main_content

def parse_page_content(html, crawled_urls, new_urls):
    soup = BeautifulSoup(html, 'html.parser')
    report_list = soup.find_all('div', class_='body-post clear')
    reports_num = len(report_list)
    if reports_num == 0:
        print(f"[7]【空】\n")
    else:
        print(f"[7]【{reports_num}个报告】")
    reports = []
    new_report_count = 0
    for idx, report in enumerate(report_list, start=1):
        title_element = report.find('h2', class_='home-title')
        title = title_element.get_text(strip=True) if title_element else "N/A"
        link_element = title_element.find('a') if title_element else None
        link = link_element['href'] if link_element else "N/A"
        link_hash = hashlib.sha256(link.encode()).hexdigest()
        if link_hash in crawled_urls:
            print(f"[7] 报告 {title} 已爬取，跳过。")
            continue
        date_element = report.find('span', class_='h-datetime')
        date = date_element.get_text(strip=True) if date_element else "N/A"
        content = get_content(link)
        reports.append(
            {'platform': 'The Hacker News', 'title': title, 'link': link, 'date': date, 'content': content})
        print(f"[7] 正在爬取第 {idx} 个报告:")
        print(f"Platform: The Hacker News")
        print(f"Title: {title}")
        print(f"Link: {link}")
        print(f"Date: {date}")
        print(f"Content: \n{content[:500]}...\n")
        new_urls.add(link_hash)
        new_report_count += 1

    # 找下一页链接
    next_page_element = soup.find('a', class_='blog-pager-older-link')
    next_page_url = next_page_element['href'] if next_page_element else None

    return reports, next_page_url, new_report_count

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
    print(f'[7] 数据已保存到 {file}')

    with open(hash_file, 'w', encoding='utf-8') as f:
        json.dump(list(existing_hash), f, ensure_ascii=False, indent=4)
    print(f'[7] 已爬取网址哈希已保存到 {hash_file}')

def load_crawled_urls(hash_file):
    try:
        with open(hash_file, 'r', encoding='utf-8') as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    json_file_path = os.path.join(os.environ.get("CTI_TEX_DATA_DIR", os.path.join(script_dir, "..", "..", "Database")), "reports.json")
    hash_file_path = os.path.join(os.environ.get("CTI_TEX_DATA_DIR", os.path.join(script_dir, "..", "..", "Database")), "reports_urls_hash.json")

    reports = []
    new_urls = set()
    crawled_urls = load_crawled_urls(hash_file_path)
    url = base_url
    page = 1
    total_new_reports = 0

    while url:
        print(f"\n[7] 正在爬取第 {page} 页...")
        html = get_page_content(url)
        if html:
            new_reports, next_page_url, new_report_count = parse_page_content(html, crawled_urls, new_urls)
            reports.extend(new_reports)
            total_new_reports += new_report_count
            url = next_page_url
            page += 1
            random_delay()
        else:
            break

    save_to_json(reports, new_urls, json_file_path, hash_file_path)
    print(f'[7] 本次爬取到的新报告个数为: {total_new_reports}')
    print("[7] 爬取完成.")

if __name__ == '__main__':
    main()
