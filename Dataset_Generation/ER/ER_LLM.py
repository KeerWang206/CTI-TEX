import requests
from requests.exceptions import ConnectionError, Timeout, RequestException
import json
import os
import time
import re
import random

# 设置 Mistral API 密钥和 URL
mistral_api_key = os.environ.get("MISTRAL_API_KEY")
mistral_api_url = "https://api.mistral.ai/v1/chat/completions"


# 定义标准的16种实体类型
STANDARD_ENTITY_TYPES = [
    "Malware", "Attacker", "Victim", "Technique", "Tool", "Vulnerability",
    "IP", "Domain", "URL", "File", "Data Type", "Hash", "Encryption Algorithm",
    "Ransom Demand", "Payment Method", "Propagation Method"
]


SECURITY_ORGANISATIONS = [
    "DHS", "Department of Homeland Security",
    "HHS", "Department of Health and Human Services",
    "NCA", "National Crime Agency",
    "Europol", "European Police Office"
    "Cisco Systems", "Cisco",
    "Kaspersky Lab", "Kaspersky",
    "FBI", "U.S. Federal Bureau of Investigation", "Federal Bureau of Investigation",
    "OPP", "Ontario Provincial Police",
    "Cisco Talos Incident Response", "Talos IR",
    "Checkpoint", "Check Point Software", "Check Point Technologies", "Check Point",
    "Broadcom", "Symantec Corp", "Symantec",
    "Intel Security", "McAfee LLC", "McAfee",
    "Palo Alto", "PANW", "Palo Alto Networks",
    "FortiNet", "Fortinet Inc", "Fortinet",
    "TrendMicro", "Trend Micro Inc", "Trend Micro",
    "Crowd Strike", "CrowdStrike Inc", "CrowdStrike",
    "Fire Eye", "Mandiant", "FireEye",
    "Sophos Ltd", "Sophos",
    "IBM X-Force", "IBM Security Team", "IBM Security"
    "ESET Inc", "ESET Security", "ESET",
    "Bit Defender", "Bitdefender",
    "RSA", "RSA Conference", "RSA Security",
    "F Secure", "FSecure", "F-Secure",
    "Tenable Inc", "Tenable",
    "Rapid 7", "RapidSeven", "Rapid7",
    "Qualys Inc", "Qualys",
    "Dark Trace", "Darktrace",
    "Proof Point", "Proofpoint",
    "Akamai", "Akamai Tech", "Akamai Technologies",
    "Varonis Systems", "Varonis",
    "Zscaler Inc", "Zscaler",
    "Sentinel One", "Sentinel 1", "SentinelOne",
    "Norton", "LifeLock", "Norton Life Lock", "NortonLifeLock",
    "Splunk Inc", "Splunk",
    "Okta Inc", "Okta",
    "Barracuda", "Barracuda Net", "Barracuda Networks",
    "CB", "VMware Carbon Black", "Carbon Black",
    "HoldSec", "Hold Security",
    "Emsi Soft", "Emsisoft",
    "Flash Point", "Flashpoint Intel", "Flashpoint",
    "U.S. CISA", "Cybersecurity and Infrastructure Security Agency", "CISA",
    "National Security Agency", "NSA",
    "US FBI", "U.S. FBI", "Federal Bureau of Investigation", "U.S. Federal Bureau of Investigation", "FBI",
    "Ontario Police", "Ontario Provincial Police", "OPP",
    "Cisco", "Cisco Inc", "Cisco Systems",
    "Cisco Talos", "Talos", "Talos IR", "Cisco Talos Incident Response",
    # 后缀或前缀
    "Authorities", "Authority"
]

STANDARD_RELATIONSHIP_TYPES = [
    "aka", "use", "work_for", "contain", "create", "collaborate",
    "evolve_into", "similar_to", "associated_with", "target",
    "exploit", "contain", "execute", "manipulate", "steal", "encrypt",
    "demand", "pay", "hash", "ip", "url", "domain",
    "encrypt_with", "propagate_use"
]

def check_format(result):
    if result == "None":
        return True

    lines = result.strip().split("\n")
    entities_section_started = False
    relationships_section_started = False
    in_entities_section = False
    in_relationships_section = False

    for line in lines:
        line = line.strip()
        if line == "" or "```" in line:
            continue
        if "Entities:" in line:
            entities_section_started = True
            in_entities_section = True
            in_relationships_section = False
            continue
        elif "Relationships:" in line:
            relationships_section_started = True
            in_relationships_section = True
            in_entities_section = False
            continue

        if in_entities_section:
            if not line.startswith("(") or not line.endswith(")"):
                return False
            parts = line[1:-1].split(", ")
            if len(parts) != 2:
                print(f'{line} 有误')
                return False
        elif in_relationships_section:
            if not line.startswith("(") or not line.endswith(")"):
                print(f'{line} 有误')
                return False
            parts = line[1:-1].split(", ")
            if len(parts) != 3:
                print(f'{line} 有误')
                return False

    return entities_section_started and relationships_section_started

def extract_entities_and_relationships(report_text):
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
        "（1）aka: 多个Attack/Malware/Victim等互为别名或绰号.\n"###
        "（2）use: Attack/Malware-使用/操作/操纵-Malware, Attack/Malware-使用/下载-Tool.\n"
        "（3）work_for: Attack/Malware/Tool-为-Attack/Malware-工作.\n"
        "（4）include: 恶意软件组织/攻击者组织等-包含-恶意软件/攻击者等.\n"
        "（5）create: Attack-创建-Malware.\n"
        "（6）collaborate: 多个Attack/Malware协作.\n"
        "（7）evolve_into: Attack/Malware-演变/进化为-Attack/Malware.\n"
        "（8）similar_to: Attack/Malware-类似于-Attack/Malware\n"
        "（9）associated_with: 多个Attack/Malware/Tool等存在关联或相似（仅当没有其他上述关系匹配时使用）.\n"
        "（10）target: Attack/Malware/Tool-瞄准/攻击/影响/侵害-Victim.\n"###
        "（11）exploit: Attack/Malware/Tool-利用-Vulnerability.\n" ###
        "（12）contain: Victim/File/Domain等-存在-Vulnerability.\n" ###
        "（13）execute: Attack/Malware/Tool-执行-Technique.\n" ###
        "（14）manipulate: Attack/Malware/Tool-创建/下载/修改/执行-File.\n"
        "（15）steal: Attack/Malware/Tool-窃取/渗出-Data Type.\n"
        "（16）encrypt: Attack/Malware/Tool-加密-Data Type/File等.\n"
        "（17）demand: Attack/Malware-索要-Ransom Demand/Payment Method.\n" ####
        "（18）pay: Victim-支付-Ransom Demand/Payment Method.\n" ###
        "（19）hash: Attack/Malware/File等-哈希为-Hash, Attack/Malware-与-Hash-有关.\n"
        "（20）ip: Attack/Malware/Tool-使用-IP.\n" ###
        "（21）url: Attack/Malware/Tool-使用-URL.\n" ###
        "（22）domain: Attack/Malware/Tool-使用-Domain.\n" 
        "（23）encrypt_with: Attack/Malware/tool-使用-Encryption Algorithm-加密.\n"
        "（24）propagate_use: Attack/Malware/tool-使用-Propagation Method-传播.\n"
        "注意：注重每个词语所给的对应含义；上面“:”后表示的是可能存在对应关系的两个实体类别，实际输出的是从攻击描述中提取的存在对应关系的具体实体，不要直接输出实体类别；攻击描述中，只要发现近似上面24种的关系，将其识别出来并保证运用上面所给的对应单词（不要自己创造，或从文中直接提取其他新的单词）。\n"
        "如果没有识别出属于指定类型的实体或关系，请仅输出\"None\"这个单词；反之则严格遵循以下示例的格式输出（！！不要盲目添加Note模块）。\n"
        "Input: \n"
        "An emerging threat actor, identified as \"NyxRaptor,\" has been conducting ransomware attacks against educational institutions in Southeast Asia since February 2024. The group employs a custom-built malware variant, internally named \"Crypter.EduVault,\" which infiltrates networks via vulnerable VPN gateways. The ransomware encrypts academic databases and research archives, demanding $1.2 million in Bitcoin for decryption keys.\n"
        "Output: \n"
        "Entities: \n"
        "(NyxRaptor, attacker)\n"
        "(custom-built malware, malware)\n"
        "(Crypter.EduVault, malware)"
        "Relationships: \n"
        "(NyxRaptor, use, custom-built malware)\n"
        "(custom-built malware, name, Crypter.EduVault)\n"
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

    max_retries = 3
    backoff = 5  # 初始重试等待时间

    for attempt in range(max_retries):
        try:
            response = requests.post(mistral_api_url, headers=headers, json=data, timeout=500)

            if response.status_code == 200:
                result = response.json()["choices"][0]["message"]["content"].strip()
                if check_format(result):
                    print("实体与关系：\n", result, "\n")
                    return result
                else:
                    print(f"第 {attempt + 1} 次尝试: \n未识别出有效结果（得到 '{result}'）")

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
            # 等待再试（指数退避）
            wait_time = backoff * (2 ** attempt)
            print(f"等待 {wait_time} 秒后重试...\n")
            time.sleep(wait_time)


    print(f"经过 {max_retries} 次尝试后，仍未得到有效的识别结果。")
    return None


def parse_entities_and_relationships(text, report_text):
    if text == "None":
        return "None"
    entities = []
    relationships = []
    lines = text.strip().split("\n")
    in_entities_section = False
    in_relationships_section = False

    for line in lines:
        line = line.strip()
        if line != "" or "```" in line:
            if "Entities:" in line:
                in_entities_section = True
                in_relationships_section = False
                continue
            elif "Relationships:" in line:
                in_relationships_section = True
                in_entities_section = False
                continue

            if in_entities_section:
                try:
                    parts = line[1:-1].split(", ")
                    if len(parts) != 2:
                        print(f"跳过格式错误的实体行（字段数不为2）: {line}")
                        continue
                    entity_name = parts[0].strip()
                    entity_type = parts[1].strip()
                except Exception as e:
                    print(f"跳过处理实体行时出错: {line}, 错误: {e}")
                    continue

                # 过滤掉报告中未出现的实体
                if entity_name.lower() not in report_text.lower():
                    print(f"过滤报告中未出现的实体: {entity_name} ({entity_type})")
                    continue

                # 过滤不在 STANDARD_ENTITY_TYPES 中的实体
                # 当 entity_type 和 STANDARD_ENTITY_TYPES 的对应小写表示相同时，type 为 STANDARD_ENTITY_TYPES 中的原表示
                for std_type in STANDARD_ENTITY_TYPES:
                    if std_type.lower() == entity_type.lower():
                        entity_type = std_type
                        break
                if entity_type not in STANDARD_ENTITY_TYPES:
                    print(f"过滤非给定类型的实体: {entity_name} ({entity_type})")
                    continue

                # 过滤条件：安全组织误判为 Malware/Attacker
                is_security_org = False
                for std_name in SECURITY_ORGANISATIONS:
                    if std_name.lower() == entity_name.lower():
                        entity_name = std_name
                        is_security_org = True
                        break
                if is_security_org: #and entity_type not in ["Victim"]: # and entity_type in ["Malware", "Attacker"]:
                    print(f"过滤安全组织实体: {entity_name} ({entity_type})")
                    continue  # 符合过滤条件，跳过添加

                entities.append({"entity": entity_name, "type": entity_type})

            elif in_relationships_section:
                try:
                    parts = line[1:-1].split(", ")
                    if len(parts) != 3:
                        print(f"跳过格式错误的关系行（字段数不为3）: {line}")
                        continue
                    parts = line[1:-1].split(", ")
                    source_name = parts[0].strip()
                    relationship_type = parts[1].strip()
                    target_name = parts[2].strip()

                    # 检查关系是否在所给24个单词之内
                    for std_type in STANDARD_RELATIONSHIP_TYPES:
                        if std_type.lower() in relationship_type.lower():
                            relationship_type = std_type
                            break
                    if relationship_type not in STANDARD_RELATIONSHIP_TYPES:
                        print(f"过滤非给定类型的关系: ({source_name}, {relationship_type}, {target_name})")
                        continue

                    # 检查 source_name 和 target_name 都在实体名称列表中
                    entity_names = [entity["entity"] for entity in entities]
                    for entity_name in entity_names:
                        if entity_name.lower() == source_name.lower():
                            source_name = entity_name
                        if entity_name.lower() == target_name.lower():
                            target_name = entity_name
                    if source_name not in entity_names or target_name not in entity_names:
                        print(f"过滤无效关系: ({source_name}, {relationship_type}, {target_name})")
                        continue

                    relationships.append({"source": source_name, "relation": relationship_type, "target": target_name})

                except Exception as e:
                    print(f"跳过处理关系行时出错: {line}, 错误: {e}")
                    continue

    # 过滤掉在关系中未被引用的实体
    related_entity_names = set()
    for relationship in relationships:
        related_entity_names.add(relationship["source"])
        related_entity_names.add(relationship["target"])
    new_entities = []
    for entity in entities:
        if entity["entity"] in related_entity_names:
            new_entities.append(entity)
        else:
            print(f"过滤无关实体: {entity['entity']} ({entity['type']})")
    entities = new_entities


    # 实体去重
    unique_entities = []
    entity_keys = set()
    for entity in entities:
        key = (entity["entity"], entity["type"])
        if key not in entity_keys:
            unique_entities.append(entity)
            entity_keys.add(key)
    entities = unique_entities

    # 关系去重
    unique_relationships = []
    relationship_keys = set()
    for relationship in relationships:
        key = (relationship["source"], relationship["relation"], relationship["target"])
        if key not in relationship_keys:
            unique_relationships.append(relationship)
            relationship_keys.add(key)
    relationships = unique_relationships

    # 判断 entities 和 relationships 是否均为空
    if not entities or not relationships:
        return "None"
    else:
        return {"entities": entities, "relationships": relationships}


def convert_format(data):
    entities = data["entities"]
    relationships = data["relationships"]

    entity_str = "Named Entities: "
    entity_list = []
    for entity in entities:
        entity_list.append(f"({entity['entity']}, {entity['type']})")
    entity_str += ", ".join(entity_list)

    relationship_str = "\nRelationships: "
    relationship_list = []
    for rel in relationships:
        relationship_list.append(f"({rel['source']}, {rel['relation']}, {rel['target']})")
    relationship_str += ", ".join(relationship_list)

    result = entity_str + relationship_str
    return result


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.normpath(os.path.join(script_dir, "..", "Object", "object_data.json"))
    output_path = os.path.join(script_dir, "er_data_5000.json")

    try:
        # 读取输入文件
        with open(input_path, "r", encoding="utf-8") as f:
            input_data = json.load(f)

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
                print("报告摘要:", input_text[:50].replace("\n", " ") + "...")
                paragraphs = input_text.strip().split('\n')
                buffer = ""
                for paragraph in paragraphs:
                    if not paragraph:
                        continue

                    # 累加短段落
                    if len(paragraph) < 100:
                        buffer += paragraph + " "
                        continue

                    # 如果有缓存的短段落，合并
                    if buffer:
                        paragraph = buffer.strip() + " " + paragraph
                        buffer = ""

                    print(f"正在处理段落：{paragraph}")

                    # 提取对象
                    start_time = time.time()
                    entities_and_relationships_text = extract_entities_and_relationships(paragraph)
                    elapsed = time.time() - start_time
                    if entities_and_relationships_text:
                        entities_and_relationships = parse_entities_and_relationships(
                            entities_and_relationships_text,
                            paragraph
                        )
                        if entities_and_relationships != "None":
                            output_text = convert_format(entities_and_relationships)
                        else:
                            output_text = "None"
                        # 构建输出条目
                        output_entry = {
                            "instruction": "请从给定的攻击描述信息里，识别出与勒索攻击事件有关的实体及其相互关系。",
                            "input": paragraph,
                            "output": output_text
                        }
                        processed.append(output_entry)
                        print(f"处理耗时：{elapsed:.2f}s\n")

                counter += 1
                if counter % 1 == 0:  # 每处理1个保存一次
                    with open(output_path, "w", encoding="utf-8") as f:
                        json.dump(processed, f, ensure_ascii=False, indent=2)
                    print("已保存当前处理结果")

        # 处理完所有报告后，如果还有未保存的数据，进行最后一次保存
        if counter % 1 != 0:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(processed, f, ensure_ascii=False, indent=2)
            print("已保存所有处理结果")


        # 打印所有处理条目的数量
        print(f"总处理条目数量: {len(processed)}")

        # 随机抽取最多5000个条目
        sampled_data = random.sample(processed, min(5000, len(processed)))

        # 写入新的json文件（覆盖原输出路径）
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(sampled_data, f, ensure_ascii=False, indent=2)

        print(f"已随机抽取 {len(sampled_data)} 条数据，并更新写入 {output_path}")

    except Exception as e:
        print(f"严重错误: {str(e)}")
        import traceback

        traceback.print_exc()

