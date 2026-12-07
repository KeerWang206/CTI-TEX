from heapq import merge
import requests
import json
import os
import time
from requests.exceptions import ConnectionError, Timeout, RequestException
import random

# 设置 Mistral API 密钥和 URL
mistral_api_key = os.environ.get("MISTRAL_API_KEY")
mistral_api_url = "https://api.mistral.ai/v1/chat/completions"


# 确认报告类型的函数
def confirm_report_type(report_text):
    prompt = (
        "请根据输入判断这是否为勒索攻击事件分析报告，仅回答“yes”或 “no”。\n"
        "示例1:\n"
        "输入：DarkHydra Ransomware Emerges in Attacks Against Energy Sector in Europe\nSecurity researchers identified DarkHydra, a novel ransomware strain utilizing AES-256 encryption, targeting critical infrastructure operators since late 2022. Attack vectors include compromised VPN credentials.\n"
        "输出：yes\n"
        "示例2："
        "输入：Google Chrome 119 Update Fixes High-Severity Use-After-Free Flaw\nCVE-2023-6345, actively exploited in limited attacks, is patched alongside 12 other vulnerabilities; users advised to restart browsers to apply the security enhancements.\n"
        "输出：No\n"
        f"输入：{report_text}\n\n"
        "输出: \n"
    )

    headers = {
        "Authorization": f"Bearer {mistral_api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "mistral-large-2411",
        "messages": [
            {"role": "system", "content": "你是一个网络安全威胁情报分析的专家。"},
            {"role": "user", "content": prompt}
        ]
    }

    max_retries = 3
    backoff = 5  # 初始重试等待时间

    for attempt in range(max_retries):
        try:
            response = requests.post(mistral_api_url, headers=headers, json=data, timeout=500)
            if response.status_code == 200:
                confirmation = response.json()["choices"][0]["message"]["content"].strip().lower()
                if confirmation in ["yes", "no"]:
                    print("是否为勒索攻击事件分析报告: ", confirmation, "\n")
                    return confirmation
                else:
                    print(f"第 {attempt + 1} 次尝试: \n未识别出有效结果（得到 '{confirmation}'）")
            elif response.status_code == 429:
                print("速率限制：请稍后再试。")
                time.sleep(10)
            else:
                print(f"API 调用失败，状态码: {response.status_code}, 响应内容: {response.text}")
        except (ConnectionError, Timeout) as e:
            print(f"第 {attempt + 1} 次尝试出现连接问题: {e}")
            # 等待再试（指数退避）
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


def save_report_to_json(report_text, file_name, output_dir, confirmation):
    json_data = {
        "report": report_text,
        "topic": confirmation
    }

    with open(output_dir, "w", encoding="utf-8") as json_file:
        json.dump(json_data, json_file, ensure_ascii=False, indent=4)

    print(f"报告已保存到 JSON 文件: {output_dir}\n")


if __name__ == "__main__":
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))  # 获取当前脚本所在目录
        report_file_path = os.path.join(
            os.environ.get("CTI_TEX_DATA_DIR", os.path.join(script_dir, "..", "..", "Database")),
            "reports.json",
        )
        output_file_path = os.path.join(script_dir, "topic_data.json")

        with open(report_file_path, 'r', encoding='utf-8') as file:
            reports = json.load(file)

        # 检查 output_file_path 是否存在
        if os.path.exists(output_file_path):
            with open(output_file_path, 'r', encoding='utf-8') as file:
                merge_data = json.load(file)
        else:
            merge_data = []

        existing_inputs = [item['input'] for item in merge_data]

        # ...原有代码...

        num = 1
        counter = 0
        for report in reports:
            input_text = report['content']
            # 展示 input_text 的前五十个字符
            # print(f"报告内容前50个字符: {input_text[:50]}")
            if input_text not in existing_inputs and input_text.strip() != "":
                print(f"正在确认第{num}个报告的主题：{report['title']}")
                output = confirm_report_type(input_text)
                if output:
                    sample = {
                        "instruction": "请根据输入判断这是否为勒索攻击事件分析报告，仅回答“yes”或 “no”。",
                        "input": input_text,
                        "output": output
                    }
                    merge_data.append(sample)
                    counter += 1
                    if counter % 5 == 0:
                        # 将更新后的数据写回文件
                        with open(output_file_path, "w", encoding="utf-8") as file:
                            json.dump(merge_data, file, indent=4, ensure_ascii=False)
                        print(f"已处理 {num} 个报告，数据已保存到 {output_file_path}")
            num += 1

        # 处理完所有报告后，如果还有未保存的数据，进行最后一次保存
        if counter % 5 != 0:
            with open(output_file_path, "w", encoding="utf-8") as file:
                json.dump(merge_data, file, indent=4, ensure_ascii=False)
            print(f"已处理完所有报告，剩余数据已保存到 {output_file_path}")

        total_entries = len(merge_data)
        print(f"\n总处理条目数量: {total_entries}")

        sampled_data = random.sample(merge_data, min(4500, total_entries))

        # 覆盖写入抽样后的数据
        with open(output_file_path, "w", encoding="utf-8") as file:
            json.dump(sampled_data, file, indent=4, ensure_ascii=False)

        print(f"已随机抽取 {len(sampled_data)} 条数据，并更新保存到 {output_file_path}")

    except Exception as e:
        print(f"发生错误: {str(e)}")
        import traceback

        traceback.print_exc()  # 输出详细的异常信息
