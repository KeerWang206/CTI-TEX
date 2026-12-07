import requests
import json
import os
import time
from requests.exceptions import ConnectionError, Timeout, RequestException
import re  # 引入re模块用于正则表达式匹配
import random

# 配置信息
mistral_api_key = os.environ.get("MISTRAL_API_KEY")
mistral_api_url = "https://api.mistral.ai/v1/chat/completions"


def extract_malware_objects(report_text):
    prompt = (
        "请根据输入的勒索攻击事件分析报告，提取并输出其最主要阐述的对象（唯一）。\n"
        "严格遵循以下示例格式输出。"  # "严格遵循以下示例格式输出。若不唯一，用', '间隔。"
        "Input: \n"
        "ShadowHive Ransomware Targets Healthcare Providers in North America with ChaCha20 Encryption Cybersecurity firms report ShadowHive, a newly observed ransomware variant, actively compromising hospital networks since early 2023 via phishing campaigns and unpatched EHR systems. Patient data encryption and $5M ransom demands have disrupted critical care operations.\n"
        "Output: \n"
        "ShadowHive\n"
        "现在，处理以下输入: \n"
        "Input: \n"
        f"{report_text}\n"
        "Output: \n"
    )

    headers = {
        "Authorization": f"Bearer {mistral_api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "mistral-large-2411",
        "messages": [
            {"role": "system", "content": "你是一个专业的网络安全分析师。"},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3  # 降低随机性保证结果稳定性
    }

    max_retries = 3
    backoff = 5  # 初始重试等待时间

    for attempt in range(max_retries):
        try:
            response = requests.post(mistral_api_url, headers=headers, json=data, timeout=500)

            if response.status_code == 200:
                object = response.json()["choices"][0]["message"]["content"].strip()  # .lower()
                # pattern = r'^[a-z0-9]+(?:, [a-z0-9]+)*$'
                # if re.match(pattern, object, re.IGNORECASE) or object == "":
                pattern = r'^[^\s,\n]+(?: [^\s,\n]+)*$'
                if re.match(pattern, object) and object in report_text:
                    print("核心对象：", object)
                    return object
                else:
                    print(f"第 {attempt + 1} 次尝试:\n未识别出有效结果（得到 '{object}'）")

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

    print(f"经过 {max_retries} 次尝试后，仍未得到有效的识别结果。")
    return None


def process_reports():
    # 文件路径配置
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.normpath(os.path.join(script_dir, "..", "Topic", "topic_data.json"))
    output_path = os.path.join(script_dir, "object_data.json")

    try:
        # 读取输入文件
        with open(input_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        # 筛选需要处理的条目
        input_data = [entry for entry in raw_data
                      if isinstance(entry, dict)
                      and entry.get("output", "").lower() == "yes"]

        if os.path.exists(output_path):
            with open(output_path, 'r', encoding='utf-8') as file:
                processed = json.load(file)
        else:
            processed = []

        # 提取已处理条目的input内容
        processed_inputs = [entry["input"] for entry in processed]

        # 处理进度跟踪
        total = len(input_data)
        counter = 0  # 新增计数器

        for idx, entry in enumerate(input_data, 1):
            print(f"处理进度：{idx}/{total}")
            input_text = entry["input"]
            # 检查input_text是否已存在于已处理的条目中
            if input_text not in processed_inputs:
                print("报告摘要:", input_text[:150].replace("\n", " ") + "...")

                # 提取对象
                start_time = time.time()
                output_text = extract_malware_objects(input_text)
                elapsed = time.time() - start_time
                if (output_text):
                    # 构建输出条目
                    output_entry = {
                        "instruction": "请根据输入的勒索攻击事件分析报告，提取并输出其最主要阐述的对象。",
                        "input": input_text,
                        "output": output_text
                    }
                    processed.append(output_entry)
                    print(f"处理耗时：{elapsed:.2f}s\n")

                counter += 1
                if counter % 5 == 0:  # 每处理5个保存一次
                    with open(output_path, "w", encoding="utf-8") as f:
                        json.dump(processed, f, ensure_ascii=False, indent=2)
                    print("已保存当前处理结果")

        # 处理完所有报告后，如果还有未保存的数据，进行最后一次保存
        if counter % 5 != 0:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(processed, f, ensure_ascii=False, indent=2)
            print("已保存所有处理结果")

        total_entries = len(processed)
        print(f"\n总处理条目数量: {total_entries}")

        sampled_data = random.sample(processed, min(2500, total_entries))

        # 覆盖写入抽样后的数据
        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(sampled_data, file, indent=4, ensure_ascii=False)

        print(f"已随机抽取 {len(sampled_data)} 条数据，并更新保存到 {output_path}")

    except Exception as e:
        print(f"严重错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    process_reports()