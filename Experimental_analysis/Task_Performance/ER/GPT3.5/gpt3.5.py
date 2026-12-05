import openai
import json
import time
import re
import numpy as np
from tqdm import tqdm
import os

# ============ 路径配置 ===============
EVAL_DATA_PATH = os.path.abspath(os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "..",
    "Dataset_Generation", "ER", "er_data_1800_eval.json"
))
OUTPUT_DIR = "./"  # 当前目录
PATHS = {
    "report": f"{OUTPUT_DIR}/evaluation_report.txt",
}

# ============ 设置 OpenAI API Key ===============
openai.api_key = os.environ.get("OPENAI_API_KEY")

# ============ 生成函数 ===============
def generate_response(text, instruction=""):
    if text.strip():
        prompt = (
            "请从输入的描述中，识别出所给类型的实体，并提取实体之间的关系（下方给定实体与关系的限制范围）。\n"
            "需要识别的实体类型有以下16种：\n"
            "（1）Malware: 例如 'Emotet', 'LockBit'等；\n"
            "（2）Attacker: 例如 'Lazarus Group', 'FIN7'等；\n"
            "（3）Victim: 例如 'Hospital A', 'Company X'等；\n"  ###
            "（4）Technique: 例如 'TA0001', 'TA0004', 'T1203', 'Initial Access', 'Exploitation for Client Execution', 'Privilege Escalation'等；\n"
            "（5）Tool: 例如 'PowerShell script', 'EHole'等；\n"
            "（6）Vulnerability: 例如 'CVE-2021-34527', 'CVE-2019-0708'等；\n"
            "（7）IP: 例如 '192.168.1.1', '8.8.8.8'等；\n"
            "（8）Domain: 例如 'malicious[.]example[.]com', 'attack-site[.]org'等；\n"
            "（9）URL: 例如 'http://malicious-site.com/payload.exe', 'https://secure-site.org/resource'等；\n"
            "（10）File: 例如 'payload.exe', 'document.docx'等；\n"
            "（11）Data Type: 泄露数据类型，例如 'PII', 'Personally Identifiable Information', 'Financial Data', 'R&D Documents'等；\n"  ###
            "（12）Hash: 例如 'd41d8cd98f00b204e9800998ecf8427e (MD5)', '5f4dcc3b5aa765d61d8327deb882cf99 (SHA256)'等；\n"
            "（13）Encryption Algorithm: 例如 'AES', 'RSA'等；\n"  ###
            "（14）Ransom Demand: 例如 '10 BTC', '5000 USD'等；\n"  ###
            "（15）Payment Method: 例如 'Bitcoin', 'Monero'等；\n"  ###
            "（16）Propagation Method: 例如 'Phishing Email', 'Exploit Kit'等。\n"  ###
            "注意：识别的以上类型的实体，必须在输入的攻击描述中出现（上方16个类型后所给只是方便模型理解的示例，不要盲目加入到识别出的实体中）。\n"
            "需要识别关系有以下24种：\n"
            "（1）aka: 多个Attack/Malware/Victim等互为别名或绰号.\n"  ###
            "（2）use: Attack/Malware-使用/操作/操纵-Malware, Attack/Malware-使用/下载-Tool.\n"
            "（3）work_for: Attack/Malware/Tool-为-Attack/Malware-工作.\n"
            "（4）include: 恶意软件组织/攻击者组织等-包含-恶意软件/攻击者等.\n"
            "（5）create: Attack-创建-Malware.\n"
            "（6）collaborate: 多个Attack/Malware协作.\n"
            "（7）evolve_into: Attack/Malware-演变/进化为-Attack/Malware.\n"
            "（8）similar_to: Attack/Malware-类似于-Attack/Malware\n"
            "（9）associated_with: 多个Attack/Malware/Tool等存在关联或相似（仅当没有其他上述关系匹配时使用）.\n"
            "（10）target: Attack/Malware/Tool-瞄准/攻击/影响/侵害-Victim.\n"  ###
            "（11）exploit: Attack/Malware/Tool-利用-Vulnerability.\n"  ###
            "（12）contain: Victim/File/Domain等-存在-Vulnerability.\n"  ###
            "（13）execute: Attack/Malware/Tool-执行-Technique.\n"  ###
            "（14）manipulate: Attack/Malware/Tool-创建/下载/修改/执行-File.\n"
            "（15）steal: Attack/Malware/Tool-窃取/渗出-Data Type.\n"
            "（16）encrypt: Attack/Malware/Tool-加密-Data Type/File等.\n"
            "（17）demand: Attack/Malware-索要-Ransom Demand/Payment Method.\n"  ####
            "（18）pay: Victim-支付-Ransom Demand/Payment Method.\n"  ###
            "（19）hash: Attack/Malware/File等-哈希为-Hash, Attack/Malware-与-Hash-有关.\n"
            "（20）ip: Attack/Malware/Tool-使用-IP.\n"  ###
            "（21）url: Attack/Malware/Tool-使用-URL.\n"  ###
            "（22）domain: Attack/Malware/Tool-使用-Domain.\n"
            "（23）encrypt_with: Attack/Malware/tool-使用-Encryption Algorithm-加密.\n"
            "（24）propagate_use: Attack/Malware/tool-使用-Propagation Method-传播.\n"
            "注意：注重每个词语所给的对应含义；上面“:”后表示的是可能存在对应关系的两个实体类别，实际输出的是从攻击描述中提取的存在对应关系的具体实体，不要直接输出实体类别；攻击描述中，只要发现近似上面24种的关系，将其识别出来并保证运用上面所给的对应单词（不要自己创造，或从文中直接提取其他新的单词）。\n"
            "如果没有识别出属于指定类型的实体或关系，请仅输出\"None\"这个单词；反之则严格遵循以下示例的格式输出（！！不要盲目添加Note模块）。\n"
            "Input: \n"
            "A hitherto unknown attack group has been observed targeting a materials research organization in Asia. The group, which Symantec calls Clasiopa, is characterized by a distinct toolset, which includes one piece of custom malware (Backdoor.Atharvan).At present, there is no firm evidence on where Clasiopa is based or whom it acts on behalf.\n"
            "Output: \n"
            "Named Entities: (Clasiopa, attacker), (custom malware, malware), (Backdoor.Atharvan, malware)\nRelationships: (Clasiopa, use, custom malware), (custom malware, name, Backdoor.Atharvan)"
            "现在，处理以下输入: \n"
            "Input: \n"
            f"{text}\n"
            "Output: \n"
        )

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=256,
        )
        return response.choices[0].message['content'].strip()
    except Exception as e:
        print(f"OpenAI API Error: {e}")
        return ""

# ============ 实体提取 ===============
def extract_named_entities(text):
    entity_pattern = re.compile(r'\(([^,]+),\s*([^)]+)\)')
    named_entities = []

    match = re.search(r"Named Entities\s*:\s*(.*?)\n", text, re.DOTALL)
    if match:
        entities_str = match.group(1)
        named_entities = entity_pattern.findall(entities_str)

    return named_entities

# ============ 评估主逻辑 ===============
def evaluate_named_entities(dataset, max_samples):
    results = {"precision": 0, "recall": 0, "F1_Score": 0, "latency": []}
    true_all, pred_all = [], []

    for item in tqdm(dataset[:max_samples]):
        start_time = time.time()
        generated = generate_response(item["input"], item.get("instruction", ""))
        latency = time.time() - start_time

        true_entities = extract_named_entities(item["output"])
        pred_entities = extract_named_entities(generated)

        true_set = set(true_entities)
        pred_set = set(pred_entities)

        true_all.append(true_set)
        pred_all.append(pred_set)
        results["latency"].append(latency)

    all_true_pairs = set.union(*true_all) if true_all else set()
    all_pred_pairs = set.union(*pred_all) if pred_all else set()

    tp = len(all_true_pairs & all_pred_pairs)
    fp = len(all_pred_pairs - all_true_pairs)
    fn = len(all_true_pairs - all_pred_pairs)

    precision = tp / (tp + fp) if (tp + fp) else 0
    recall = tp / (tp + fn) if (tp + fn) else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0

    exact_match_count = sum(1 for t, p in zip(true_all, pred_all) if t == p)
    accuracy = exact_match_count / len(true_all) if true_all else 0

    results.update({
        "precision": precision,
        "recall": recall,
        "F1_Score": f1,
        "accuracy": accuracy
    })

    return results

# ============ 保存评估报告 ===============
def save_report_text(results, path):
    report = f"""
GPT-3.5 实体识别评估结果:
------------------------------------
准确率: {results['accuracy']:.4f}
精确率: {results['precision']:.4f}
召回率: {results['recall']:.4f}
F1值: {results['F1_Score']:.4f}
平均延迟: {np.mean(results['latency']):.2f}s
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(report)
    print(report)

# ============ 主函数入口 ===============
if __name__ == "__main__":
    print("正在加载评估数据...")
    with open(EVAL_DATA_PATH, "r", encoding="utf-8") as f:
        eval_data = json.load(f)

    # 获取样本数量
    total_samples = len(eval_data)
    max_samples = 1000 if total_samples >= 1000 else total_samples
    print(f"正在评估 GPT-3.5 模型，样本数: {max_samples}（总数据量: {total_samples}）")

    results = evaluate_named_entities(eval_data, max_samples)

    print("写入报告...")
    save_report_text(results, PATHS["report"])

    print("所有流程完成！evaluation_report.txt 已生成。")
