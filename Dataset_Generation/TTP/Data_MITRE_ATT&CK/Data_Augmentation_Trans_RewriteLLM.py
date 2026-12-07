import copy
import json
import os
from typing import List

import requests
from googletrans import Translator

# 实例化翻译器
translator = Translator()

# 设置 Mistral API 密钥和 URL
mistral_api_key = os.environ.get("MISTRAL_API_KEY")
mistral_api_url = "https://api.mistral.ai/v1/chat/completions"


def back_translate(text: str, pivot_langs: List[str] = None) -> str:
    if pivot_langs is None:
        pivot_langs = ["de", "fr"]
    try:
        src_lang = "en"
        for lang in pivot_langs:
            text = translator.translate(text, src=src_lang, dest=lang).text
            src_lang = lang
        # 回到英文
        return translator.translate(text, src=src_lang, dest="en").text
    except Exception as e:
        print(f"回译失败: {e}")
        return text  # 回退到原始文本


def rewrite_attack_description(report_text: str) -> str:
    if not mistral_api_key:
        raise RuntimeError("请先设置环境变量 MISTRAL_API_KEY。")

    prompt = (
        "请保持输入内容的原始语义不变，保留关键技术信息，重写给定句子，并严格遵循以下示例的格式输出。\n"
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
        "Content-Type": "application/json",
    }

    payload = {
        "model": "mistral-large-2411",
        "messages": [
            {"role": "system", "content": "你是一个网络安全威胁情报分析的专家。"},
            {"role": "user", "content": prompt},
        ],
    }

    response = requests.post(mistral_api_url, headers=headers, json=payload, timeout=60)
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"].strip()
    raise RuntimeError(f"API 调用失败，状态码: {response.status_code}, 响应内容: {response.text}")


def augment_json_file(input_file: str, output_file: str = None) -> None:
    """保留原始条目，并追加经过跨语言回译与大模型重写后的增强条目。"""
    if output_file is None:
        output_file = input_file

    with open(input_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    augmented_data = []
    seen_pairs = set()

    for entry in data:
        original_description = entry.get("description", "")
        technique = entry.get("technique", "")

        # 保留原始样本
        orig_key = (original_description, technique)
        if orig_key not in seen_pairs:
            seen_pairs.add(orig_key)
            augmented_data.append(entry)

        # 生成增强样本：跨语言回译 -> 大模型重写
        backtranslated = back_translate(original_description)
        rewritten_description = rewrite_attack_description(backtranslated)

        aug_key = (rewritten_description, technique)
        if rewritten_description and aug_key not in seen_pairs:
            seen_pairs.add(aug_key)
            augmented_entry = copy.deepcopy(entry)
            augmented_entry["description"] = rewritten_description
            augmented_data.append(augmented_entry)

        print(
            f"original: {original_description}\n"
            f"backtranslated: {backtranslated}\n"
            f"rewritten: {rewritten_description}\n"
        )

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(augmented_data, file, ensure_ascii=False, indent=4)

    print(f"数据增强完成：原始 {len(data)} 条 -> 增强后共 {len(augmented_data)} 条，已保存到 {output_file}")


if __name__ == "__main__":
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        data_file = os.path.join(script_dir, "mitre_attack_data.json")
        augment_json_file(data_file)
    except Exception as e:
        print(f"发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
