import os
import requests
import json
from googletrans import Translator
from typing import List

# 实例化翻译器
translator = Translator()

# 设置 Mistral API 密钥和 URL
mistral_api_key = os.environ.get("MISTRAL_API_KEY")
mistral_api_url = "https://api.mistral.ai/v1/chat/completions"

def back_translate(text: str, pivot_langs: List[str] = ["de", "fr"]) -> str:
    try:
        src_lang = 'en'
        for lang in pivot_langs:
            text = translator.translate(text, src=src_lang, dest=lang).text
            src_lang = lang
        # 回到英文
        final_text = translator.translate(text, src=src_lang, dest='en').text
        return final_text
    except Exception as e:
        print(f"回译失败: {e}")
        return text  # 回退到原始文本

# 提取实体和关系的函数
def rewrite_attack_description(report_text):
    prompt = (
        "请保持输入内容的原始语义不变， 保留关键技术信息， 重写给定句子，并严格遵循以下示例的格式输出。\n"
        "Input: \n"
        "Malware obfuscates C2 communication using a 1-byte XOR with the key OxBE.\n"
        "Output: \n"
        "Malware employs a 1-byte XOR operation with the key 0xBE to obscure C2 communication.\n"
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
            {"role": "system", "content": "你是一个网络安全威胁情报分析的专家。"},
            {"role": "user", "content": prompt}
        ]
    }

    response = requests.post(mistral_api_url, headers=headers, json=data)

    if response.status_code == 200:
        rewritten_description = response.json()["choices"][0]["message"]["content"].strip()
        return rewritten_description
    else:
        raise Exception(f"API 调用失败，状态码: {response.status_code}, 响应内容: {response.text}")

def process_json_file(data_file):
    # 读取输入 JSON 文件
    with open(data_file, 'r', encoding='utf-8') as file:
        data = json.load(file)

    # 处理每个条目
    for entry in data:
        original_description = entry["description"]

        # 跨语言回译
        backtranslated = back_translate(original_description)

        # 调用大模型重写
        rewritten_description = rewrite_attack_description(backtranslated)

        # 更新描述
        entry["description"] = rewritten_description
        print(f"original: {original_description}\nbacktranslated: {backtranslated}\nrewritten: {rewritten_description}\n\n")

    # 将处理后的数据保存到输出文件
    with open(data_file, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    try:
        data_file = "mitre_attack_data.json"

        # 处理 JSON 文件
        process_json_file(data_file)

    except Exception as e:
        print(f"发生错误: {str(e)}")
        import traceback
        traceback.print_exc()  # 输出详细的异常信息
