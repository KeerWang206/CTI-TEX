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
from googletrans import Translator
from requests.exceptions import Timeout
from langdetect import detect


translator = Translator()

# 配置信息
mistral_api_key = os.environ.get("MISTRAL_API_KEY")
mistral_api_url = "https://api.mistral.ai/v1/chat/completions"

def translate_to_english(text):
    try:
        if not text or not isinstance(text, str):
            print("[10] 翻译失败：输入为空或格式错误")
            return None

        # 发送翻译请求
        headers = {
            "Authorization": f"Bearer {mistral_api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": "mistral-large-2411",
            "messages": [
                # {"role": "system", "content": "You are a professional Chinese to English translator."},
                # {"role": "user", "content": f"Please translate the following text from Chinese to English. If the text is already in English, return it as-is:\n\n{text}"}
                {"role": "system",
                 "content": "You are a professional translator. Translate Chinese text into fluent, natural English. Only return the translated content. Do not explain or include any additional messages."},
                {"role": "user", "content": f"{text}"}
            ],
            "temperature": 0.3  # 降低随机性保证结果稳定性
        }

        max_retries = 3
        backoff = 5  # 初始重试等待时间

        for attempt in range(max_retries):
            try:
                response = requests.post(mistral_api_url, headers=headers, json=data, timeout=500)

                if response.status_code == 200:
                    translated_text = response.json()["choices"][0]["message"]["content"].strip()
                    return translated_text

                elif response.status_code == 429:
                    print("速率限制：请稍后再试。")
                    time.sleep(10)

                else:
                    print(f"API 调用失败，状态码: {response.status_code}, 响应内容: {response.text}")

            except (ConnectionError, Timeout) as e:
                print(f"第 {attempt + 1} 次尝试出现连接问题: {e}")
                wait_time = backoff * (2 ** attempt)
                print(f"等待 {wait_time} 秒后重试...\n")
                time.sleep(wait_time)
            except RequestException as e:
                print(f"第 {attempt + 1} 次尝试遇到请求异常: {e}")
                wait_time = backoff * (2 ** attempt)
                print(f"等待 {wait_time} 秒后重试...\n")
                time.sleep(wait_time)

        print(f"经过 {max_retries} 次尝试后，仍未得到有效的翻译结果。")
        return None

    except Exception as e:
        print(f"[10] 翻译失败: {e}")
        return None  # 出错时返回原文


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
    time.sleep(10)  # 等待页面加载完成
    html = driver.page_source
    driver.quit()
    return html


# 报告页面的基础 URL
url = 'https://xz.aliyun.com/news?cate_id=20'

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
            response = requests.get(url, headers=get_random_headers(), timeout=3)
            if response.status_code == 200:
                return response.text
            else:
                print(f"[10] 请求失败，状态码: {response.status_code}")
        except RequestException as e:
            print(f"[10] 请求异常，重试 {attempt + 1}/{retries}：{e}")
            random_delay()
    print("[10] 最终失败，跳过此页面。")
    return None

# 解析获取报告正文
def extract_content(div_element, part_name, newline_tags=None):
    if not div_element:
        print(f"[10] 未找到 {part_name} 部分")
        return ""

    if newline_tags is None:
        newline_tags = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li', 'caption', 'td', 'th']  # 默认的换行标签

    text_content = "" # f"-------{part_name.upper()}-------\n"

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
        main_div = soup.find('div', class_='content')
        main_content = main_div.get_text(strip=True) if main_div else ""
        all_content = f"{main_content}"
        return all_content
    return ""  # 如果html为空，返回空字符串

# 解析页面内容，提取文章
def parse_page_content(html, crawled_urls, new_urls):
    if html:
        soup = BeautifulSoup(html, 'html.parser')
        report_list = soup.find_all('article')
        # print(f"[10] 总共找到 {len(report_list)} 篇文章")

        reports = []
        new_report_count = 0
        for idx, report in enumerate(report_list, start=1):
            title_element = report.find('h2')
            title = title_element.get_text(strip=True) if title_element else "N/A"
            title_en = translate_to_english(title)
            # 仅当标题不是英文时才翻译
            try:
                if detect(title) != 'en':
                    title_en = translate_to_english(title).strip().split('\n')[0]
                else:
                    title_en = title
            except Exception as e:
                print(f"[9] 语言检测失败: {e}")
                continue
            link_element = report.find('a', href=True)
            link = link_element['href'] if link_element else "N/A"
            if not link.startswith('http'):
                link = "https://blog.netlab.360.com/" + link
            link_hash = hashlib.sha256(link.encode()).hexdigest()
            if link_hash in crawled_urls:
                print(f"[10] 报告 {title} 已爬取，跳过。")
                continue
            date_element = report.find('time')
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
            # 仅当内容不是英文时才翻译
            try:
                if detect(title) != 'en':
                    content_en = translate_to_english(content)
                else:
                    content_en = content
            except Exception as e:
                print(f"[9] 语言检测失败: {e}")
                continue
            if content:
                reports.append(
                    {'platform': 'FreeBuf', 'title': title_en, 'link': link, 'date': new_date, 'content': content})
                print(f"[10] 正在爬取第 {idx} 个报告:")
                print(f"Platform: FreeBuf")
                print(f"Title: {title_en}")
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
    print(f'[10] 数据已保存到 {file}')

    with open(hash_file, 'w', encoding='utf-8') as f:
        json.dump(list(existing_hash), f, ensure_ascii=False, indent=4)
    print(f'[10] 已爬取网址哈希已保存到 {hash_file}')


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
            print("[10] 网页为空，未找到文章")
        else:
            print("[10] 成功爬取文章")
            reports.extend(new_reports)
    else:
        print("[10] 无法获取网页内容")

    save_to_json(reports, new_urls, json_file_path, hash_file_path)
    print(f'[10] 本次爬取到的新报告个数为: {new_report_count}')
    print('[10] 爬取完成')

if __name__ == '__main__':
    main()