from transformers import LlamaForCausalLM, LlamaTokenizer, BitsAndBytesConfig
import json
import time
import re
import numpy as np
import torch
from sklearn.metrics import precision_recall_fscore_support, confusion_matrix
from matplotlib import pyplot as plt
from tqdm import tqdm
import os

# =====================
# 路径配置
# =====================
BASE_MODEL = "autodl-tmp/llama_2_7b_hf"
EVAL_DATA_PATH = "ttp_data_eval.json"
OUTPUT_DIR = "./autodl-tmp"
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

PATHS = {
    "report": f"{OUTPUT_DIR}/evaluation_report.txt",
}

# =====================
# 模型加载
# =====================
print("正在加载模型...")
tokenizer = LlamaTokenizer.from_pretrained(BASE_MODEL)
tokenizer.pad_token = tokenizer.eos_token

quantization_config = BitsAndBytesConfig(
    load_in_8bit=True,
    llm_int8_threshold=6.0
)

model = LlamaForCausalLM.from_pretrained(
    BASE_MODEL,
    quantization_config=quantization_config,
    device_map="auto",
    torch_dtype=torch.float16
)
model.eval()

# =====================
# 推理 & 评估相关函数
# =====================
def generate_response(text, instruction=""):
    if text.strip():
        full_prompt = f"""Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Input:
{text}

### Response:
"""
    else:
        full_prompt = f"""Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Response:
"""

    inputs = tokenizer(full_prompt, return_tensors="pt", max_length=512, truncation=True, padding="max_length")
    inputs = {k: v.to(model.device) for k, v in inputs.items()}

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=64,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
            do_sample=True,
            top_k=50,
            top_p=0.95
        )

    input_length = inputs["input_ids"].shape[1]
    generated_ids = output[0][input_length:]
    return tokenizer.decode(generated_ids, skip_special_tokens=True)

def extract_main_technique(text):
    """严格匹配完整技术ID（包含小数点），找出所有匹配项并用逗号分隔"""
    # 匹配 T开头+数字+可选小数点+数字组合，必须包含完整格式
    matches = re.findall(r'T\d+(?:\.\d+)?', text.upper())
    result = ", ".join(matches)
    return result if result else ""


def evaluate_main_technique(dataset, max_samples):
    results = {"main_acc": 0, "precision": 0, "recall": 0, "F1_Score": 0, "latency": [], "confusion": []}
    true_main, pred_main, all_samples = [], [], []

    for item in tqdm(dataset[:max_samples]):
        start_time = time.time()
        generated = generate_response(item["input"], item["instruction"])
        latency = time.time() - start_time

        true_id = extract_main_technique(item["output"])
        pred_id = extract_main_technique(generated)

        true_main.append(true_id)
        pred_main.append(pred_id)

        all_samples.append({
            "instruction": item["instruction"],
            "input": item["input"],
            "expected_output": item["output"],
            "predicted_output": generated,
            "true_technique": true_id,
            "predicted_technique": pred_id,
            "latency": latency
        })
        results["latency"].append(latency)

    results["main_acc"] = sum(1 for t, p in zip(true_main, pred_main) if t == p) / len(true_main)
    precision, recall, f1, _ = precision_recall_fscore_support(true_main, pred_main, average='macro', zero_division=0)
    results.update({"precision": precision, "recall": recall, "F1_Score": f1})
    unique_main = sorted(set(true_main + pred_main))
    results["confusion"] = confusion_matrix(true_main, pred_main, labels=unique_main)

    return results, true_main, pred_main, all_samples

# =====================
# 结果保存
# =====================

def save_report_text(results, true_labels, path):
    report = f"""
主要技术评估结果:
------------------------------------
准确率: {results['main_acc']:.2%}
精确率（宏平均）: {results['precision']:.4f}
召回率（宏平均）: {results['recall']:.4f}
F1值（宏平均）: {results['F1_Score']:.4f}
平均延迟: {np.mean(results['latency']):.2f}s
支持度最高类别: {max(set(true_labels), key=true_labels.count)}
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(report)
    print(report)

# =====================
# 主执行逻辑
# =====================
if __name__ == "__main__":
    print("正在加载评估数据...")
    with open(EVAL_DATA_PATH, "r") as f:
        eval_data = json.load(f)

    # 获取样本数量
    total_samples = len(eval_data)
    max_samples = 1000 if total_samples >= 1000 else total_samples
    print(f"正在评估模型，样本数: {max_samples}（总数据量: {total_samples}）")

    results, true_labels, pred_labels, all_outputs = evaluate_main_technique(eval_data, max_samples)


    print("正在写入报告...")
    save_report_text(results, true_labels, PATHS["report"])

    print("所有流程完成！输出文件保存在:", OUTPUT_DIR)