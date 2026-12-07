from datetime import datetime
import requests
from bs4 import BeautifulSoup
import json
import random
import time
from requests.exceptions import RequestException, Timeout
import hashlib
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os

mistral_api_key = os.environ.get("MISTRAL_API_KEY")
mistral_api_url = "https://api.mistral.ai/v1/chat/completions"



def translate_to_english(text: str | None) -> str | None:
    """使用 Mistral API 将中文翻译成英文。如果原文已是英文则原样返回。"""
    try:
        if not text or not isinstance(text, str):
            print("[9] 翻译失败：输入为空或格式错误")
            return None

        headers = {
            "Authorization": f"Bearer {mistral_api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "mistral-large-2411",
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a professional translator. "
                        "Translate Chinese text into fluent, natural English. "
                        "Only return the translated content."
                    ),
                },
                {"role": "user", "content": text},
            ],
            "temperature": 0.3,
        }

        max_retries = 3
        backoff = 5
        for attempt in range(max_retries):
            try:
                response = requests.post(
                    mistral_api_url, headers=headers, json=data, timeout=500
                )
                if response.status_code == 200:
                    return response.json()["choices"][0]["message"]["content"].strip()
                elif response.status_code == 429:
                    print("速率限制：请稍后再试。")
                    time.sleep(10)
                else:
                    print(
                        f"API 调用失败，状态码: {response.status_code}, "
                        f"响应内容: {response.text}"
                    )
            except (ConnectionError, Timeout) as e:
                wait = backoff * (2 ** attempt)
                print(f"连接问题: {e}，{wait}s 后重试…")
                time.sleep(wait)
            except RequestException as e:
                wait = backoff * (2 ** attempt)
                print(f"请求异常: {e}，{wait}s 后重试…")
                time.sleep(wait)
        print("多次尝试后仍未得到有效的翻译结果。")
        return None
    except Exception as e:
        print(f"[9] 翻译失败: {e}")
        return None


def scroll_and_load_more(driver: webdriver.Chrome):
    """不断点击页面中的“加载更多”按钮，直到按钮消失。"""
    while True:
        try:
            btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(@class, 'btn-load-more')]"))
            )
            print("点击 '加载更多' 按钮…")
            driver.execute_script("arguments[0].click();", btn)
            time.sleep(3)
        except Exception:
            print("未找到 '加载更多' 或已全部加载完毕。")
            break


def get_page_content_1(url: str) -> str:
    """使用 Selenium 获取完整页面 HTML。"""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    service = Service(executable_path=os.environ["CHROMEDRIVER_PATH"]) if os.environ.get("CHROMEDRIVER_PATH") else Service()
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        print("访问页面中…")
        driver.get(url)
        time.sleep(5)
        scroll_and_load_more(driver)
        return driver.page_source
    finally:
        driver.quit()


def get_random_headers() -> dict:
    uas = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/85.0.4183.121 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
    ]
    return {
        "User-Agent": random.choice(uas),
        "Accept-Language": "en-US,en;q=0.9",
    }


def random_delay():
    time.sleep(random.uniform(1, 3))


def get_page_content_2(url: str, retries: int = 3) -> str | None:
    for attempt in range(retries):
        try:
            resp = requests.get(url, headers=get_random_headers(), timeout=10)
            if resp.status_code == 200:
                return resp.text
            print(f"[11] 请求失败，状态码: {resp.status_code}")
        except RequestException as e:
            print(f"[11] 请求异常({attempt + 1}/{retries}): {e}")
            random_delay()
    print("[11] 多次请求失败，跳过。")
    return None


# 解析获取报告正文
def extract_content(div_element, part_name, newline_tags=None):
    if not div_element:
        print(f"[14] 未找到 {part_name} 部分")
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


def get_content(link: str) -> str:
    html = get_page_content_2(link)
    soup = BeautifulSoup(html, "html.parser") if html else None
    main_div = soup.find("div", class_="content") if soup else None
    return extract_content(main_div, "main")



def contains_chinese(text):
    return any('\u4e00' <= char <= '\u9fff' for char in text)

def parse_page_content(html: str, crawled_urls: set[str]):
    """生成器：逐篇产出新报告及其哈希。"""
    soup = BeautifulSoup(html, "html.parser")
    report_list = soup.find_all("div", class_="article-item common-item")
    print(f"[11] 总共找到 {len(report_list)} 篇文章")

    for idx, rpt in enumerate(report_list, 1):
        link_el = rpt.find("a", href=True)
        link = (
            link_el["href"] if link_el else "N/A"
        )
        if not link.startswith("http"):
            link = "https://www.anquanke.com/" + link
        link_hash = hashlib.sha256(link.encode()).hexdigest()
        if link_hash in crawled_urls:
            print(f"[11] 报告 {link} 已爬取，跳过。")
            continue

        title_el = rpt.find("div", class_="title")
        title = title_el.get_text(strip=True) if title_el else "N/A"
        # 翻译标题
        if contains_chinese(title):
            title_en = translate_to_english(title).split("\n")[0]
        else:
            title_en = title

        date_el = rpt.find("span", class_="date")
        raw_date = (
            date_el.get_text(strip=True).replace("发布时间：", "") if date_el else "N/A"
        )
        if raw_date:
            try:
                dt = datetime.strptime(raw_date, "%Y-%m-%d %H:%M:%S")
                formatted_date = dt.strftime("%B %d, %Y")
            except ValueError:
                formatted_date = "Invalid date format"
        else:
            formatted_date = "N/A"

        # 内容及翻译
        content = get_content(link)
        if not content.strip():
            print(f"[11] 报告 {link} 内容为空，跳过。")
            continue

        if contains_chinese(content):
            content_en = translate_to_english(content).split("\n")[0]
        else:
            content_en = content

        report_data = {
            "platform": "安全客",
            "title": title_en,
            "link": link,
            "date": formatted_date,
            "content": content_en,
        }

        print(
            f"[11] 正在爬取第 {idx} 个报告:\n"
            f"Title: {title_en}\nLink: {link}\nDate: {formatted_date}\ncontent: {content_en[:500]}"
        )
        yield report_data, link_hash



def save_to_json(reports: list[dict], new_urls: set[str], file_path: str, hash_path: str):
    # 读取已有数据
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            existing_data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        existing_data = []

    existing_data.extend(reports)

    # 写数据文件
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=4)
    print(f"[11] 数据已保存到 {file_path}")

    # 更新 hash 文件
    existing_hash = load_crawled_urls(hash_path)
    existing_hash.update(new_urls)
    with open(hash_path, "w", encoding="utf-8") as f:
        json.dump(list(existing_hash), f, ensure_ascii=False, indent=4)
    print(f"[11] 已爬取网址哈希已保存到 {hash_path}")


def load_crawled_urls(hash_path: str) -> set[str]:
    try:
        with open(hash_path, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()



REPORT_LIST_URL = "https://www.anquanke.com/tag/%E7%BD%91%E7%BB%9C%E6%94%BB%E5%87%BB"


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    json_file = os.path.join(os.environ.get("CTI_TEX_DATA_DIR", os.path.join(base_dir, "..", "..", "Database")), "reports.json")
    hash_file = os.path.join(os.environ.get("CTI_TEX_DATA_DIR", os.path.join(base_dir, "..", "..", "Database")), "reports_urls_hash.json")

    crawled_urls = load_crawled_urls(hash_file)

    html = get_page_content_1(REPORT_LIST_URL)
    if not html:
        print("[11] 无法获取网页内容")
        return

    batch_reports: list[dict] = []
    batch_hashes: set[str] = set()
    total_new = 0

    for report_data, link_hash in parse_page_content(html, crawled_urls):
        batch_reports.append(report_data)
        batch_hashes.add(link_hash)
        total_new += 1

        # 每 5 篇保存一次
        if len(batch_reports) >= 5:
            save_to_json(batch_reports, batch_hashes, json_file, hash_file)
            batch_reports.clear()
            batch_hashes.clear()

    # 保存余下不足 5 篇的报告
    if batch_reports:
        save_to_json(batch_reports, batch_hashes, json_file, hash_file)

    print(f"[11] 本次爬取到的新报告个数为: {total_new}")
    print("[11] 爬取完成")


if __name__ == "__main__":
    main()
