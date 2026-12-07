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
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os


# 自动点击 "Load More" 按钮
def scroll_and_load_more(driver):
    while True:
        try:
            load_more_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Load More')]"))
            )
            print("点击 'Load More' 按钮")
            driver.execute_script("arguments[0].click();", load_more_button)
            time.sleep(3)  # 等待加载
        except Exception:
            print("没有找到 'Load More' 按钮或已经加载完所有内容")
            break


# 使用 Selenium 获取完整页面内容
def get_page_content_1(url):
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # 无头模式
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    service = Service(executable_path=os.environ["CHROMEDRIVER_PATH"]) if os.environ.get("CHROMEDRIVER_PATH") else Service()
    driver = webdriver.Chrome(service=service, options=chrome_options)

    print("访问页面中...")
    driver.get(url)
    time.sleep(5)  # 等待页面初次加载

    # 自动点击 "Load More" 直到所有文章加载完成
    scroll_and_load_more(driver)

    # 获取完整 HTML
    html = driver.page_source
    driver.quit()

    return html

# 报告页面的基础URL
url = 'https://www.trendmicro.com/en_us/research.html?category=trend-micro-research:threats/ransomware'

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
                print(f"[2] 请求失败，状态码: {response.status_code}")
        except RequestException as e:
            print(f"[2] 请求异常，重试 {attempt + 1}/{retries}：{e}")
            random_delay()
    print("[2] 最终失败，跳过此页面。")
    return None

# 解析获取报告正文
def extract_content(div_element, part_name, newline_tags=None):
    if not div_element:
        print(f"[2] 未找到 {part_name} 部分")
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
    html = get_page_content_2(link)
    soup = BeautifulSoup(html, 'html.parser')

    description_tag = soup.find('p', class_='article-details__description')
    description = description_tag.get_text(strip=True) if description_tag else ""
    main_div = soup.find('main')  # 根据trendmicro网站的结构，可能需要调整
    main_content = extract_content(main_div, "main")
    all_content = f"{description}\n{main_content}"
    return all_content

# 解析页面内容，提取文章
def parse_page_content(html, crawled_urls, new_urls):
    soup = BeautifulSoup(html, 'html.parser')
    report_list = soup.find_all('article')
    print(f"[2] 总共找到 {len(report_list)} 篇文章")

    reports = []
    new_report_count = 0
    for idx, report in enumerate(report_list, start=1):
        title_element = report.find('h3')
        title = title_element.get_text(strip=True) if title_element else "N/A"
        link_element = report.find('a', href=True)
        link = link_element['href'] if link_element else "N/A"
        if not link.startswith('http'):
            link = "https://www.trendmicro.com/en_us/research/" + link
        link_hash = hashlib.sha256(link.encode()).hexdigest()
        if link_hash in crawled_urls:
            print(f"[2] 报告 {title} 已爬取，跳过。")
            continue
        date_element = report.find('div', class_='properties').find_all('span')[-1]
        date = date_element.get_text(strip=True) if date_element else "N/A"
        date_obj = datetime.strptime(date, "%b %d, %Y")
        new_date = date_obj.strftime("%B %d, %Y")
        content = get_content(link)
        reports.append(
            {'platform': 'Trend Micro', 'title': title, 'link': link, 'date': new_date, 'content': content})
        print(f"[2] 正在爬取第 {idx} 个报告:")
        print(f"Platform: Trend Micro")
        print(f"Title: {title}")
        print(f"Link: {link}")
        print(f"Date: {new_date}")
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
    print(f'[2] 数据已保存到 {file}')

    with open(hash_file, 'w', encoding='utf-8') as f:
        json.dump(list(existing_hash), f, ensure_ascii=False, indent=4)
    print(f'[2] 已爬取网址哈希已保存到 {hash_file}')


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
            print("[2] 网页为空，未找到文章")
        else:
            print("[2] 成功爬取文章")
            reports.extend(new_reports)
    else:
        print("[2] 无法获取网页内容")

    save_to_json(reports, new_urls, json_file_path, hash_file_path)
    print(f'[2] 本次爬取到的新报告个数为: {new_report_count}')
    print('[2] 爬取完成')

if __name__ == '__main__':
    main()