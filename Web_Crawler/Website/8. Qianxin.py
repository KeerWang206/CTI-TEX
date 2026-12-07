import requests
from bs4 import BeautifulSoup
import json
import random
import time
from requests.exceptions import RequestException
import hashlib
import os
import re
import json5
from requests.exceptions import Timeout
from langdetect import detect

# 配置信息
mistral_api_key = os.environ.get("MISTRAL_API_KEY")
mistral_api_url = "https://api.mistral.ai/v1/chat/completions"

def translate_to_english(text):
    try:
        if not text or not isinstance(text, str):
            print("[9] 翻译失败：输入为空或格式错误")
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
        print(f"[9] 翻译失败: {e}")
        return None  # 出错时返回原文

# 报告页面的基础URL
base_url = 'https://ti.qianxin.com/blog/tag/%E5%8B%92%E7%B4%A2%E8%BD%AF%E4%BB%B6/'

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
                print(f"[8] 请求失败，状态码: {response.status_code}")
        except RequestException as e:
            print(f"[8] 请求异常，重试 {attempt + 1}/{retries}：{e}")
            random_delay()
    print("[8] 最终失败，跳过此页面。")
    return None


# 提取window.__NUXT__数据
def extract_nuxt_data(html):
    match = re.search(r'window\.__NUXT__=(.*?);</script>', html, re.DOTALL)
    if match:
        nuxt_data_raw = match.group(1)
        try:
            nuxt_data = json5.loads(nuxt_data_raw)
            return nuxt_data
        except Exception as e:
            print(f"[8] __NUXT__数据解析失败：{e}")
    # else:
        # print("[8] 没有找到__NUXT__数据")
    return None


# 解析单篇报告的正文内容
def get_article_content(slug):
    article_url = f"https://ti.qianxin.com/blog/articles/{slug}/"
    html = get_page_content(article_url)
    if not html:
        return ""
    soup = BeautifulSoup(html, 'html.parser')
    main_div = soup.find('div', class_='entry-content')
    if not main_div:
        return ""
    paragraphs = main_div.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'li'])
    content = ""
    for p in paragraphs:
        content += p.get_text(strip=True) + "\n"
    return content.strip()


# 解析页面内容
def parse_page_content(html, crawled_urls, new_urls):
    nuxt_data = extract_nuxt_data(html)
    if not nuxt_data:
        return [], True, 0

    article_list = nuxt_data.get('data', [{}])[0].get('tagAlllist', [{}])[0].get('articleId', [])

    if not article_list:
        print(f"[8]【空】")
        return [], True, 0

    print(f"[8]【{len(article_list)}个报告】")
    reports = []
    new_report_count = 0
    for idx, article in enumerate(article_list, start=1):
        title = article.get('title', 'N/A')
        # 仅当标题不是英文时才翻译
        try:
            if detect(title) != 'en':
                title_en = translate_to_english(title).strip().split('\n')[0]
            else:
                title_en = title
        except Exception as e:
            print(f"[8] 语言检测失败: {e}")
            continue

        slug = article.get('slug', '')
        if not slug:
            continue
        link = f"https://ti.qianxin.com/blog/articles/{slug}/"

        link_hash = hashlib.sha256(link.encode()).hexdigest()
        if link_hash in crawled_urls:
            print(f"[8] 报告 {title} 已爬取，跳过。")
            continue

        date = article.get('publishTime', 'N/A')  # 如果data中有时间戳

        content = get_article_content(slug)
        # 仅当内容不是英文时才翻译
        try:
            if detect(title) != 'en':
                content_en = translate_to_english(content)
            else:
                content_en = content
        except Exception as e:
            print(f"[9] 语言检测失败: {e}")
            continue

        reports.append({
            'platform': 'Qianxin',
            'title': title,
            'link': link,
            'date': date,
            'content': content
        })

        print(f"[8] 正在爬取第 {idx} 个报告:")
        print(f"Platform: Qianxin")
        print(f"Title: {title_en}")
        print(f"Link: {link}")
        print(f"Date: {date}")
        print(f"Content: \n{content_en[:500]}...\n")

        new_urls.add(link_hash)
        new_report_count += 1

    return reports, False, new_report_count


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
    print(f'[8] 数据已保存到 {file}')

    with open(hash_file, 'w', encoding='utf-8') as f:
        json.dump(list(existing_hash), f, ensure_ascii=False, indent=4)
    print(f'[8] 已爬取网址哈希已保存到 {hash_file}')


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

    reports = []
    new_urls = set()
    crawled_urls = load_crawled_urls(hash_file_path)
    page = 1
    empty_page_count = 0
    total_new_reports = 0

    while True:
        if page > 1:
            url = f'{base_url}{page}/'
        else:
            url = base_url
        html = get_page_content(url)
        if html:
            print(f"\n[8] 正在爬取第 {page} 页...")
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
    print(f'[8] 本次爬取到的新报告个数为: {total_new_reports}')
    print("[8] 爬取完成.")


if __name__ == '__main__':
    main()