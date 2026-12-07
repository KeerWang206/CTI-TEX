import json
import os
from pathlib import Path
import traceback
import re
import torch
from typing import Tuple
from transformers import BitsAndBytesConfig
from transformers import LlamaForCausalLM, LlamaTokenizer
from peft import PeftModel
import nltk

nltk.download('punkt')

# 定义常量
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

# ============ 配置区 ============

INSTRUCTIONS = {
    "topic_confirmation": "请根据输入判断这是否为勒索攻击事件分析报告，仅回答“yes”或 “no”。",
    "core_object_extraction": "请根据输入的勒索攻击事件分析报告，提取并输出其最主要阐述的对象。",
    "entity_relationship_extraction": "请从给定的攻击描述信息里，识别出与勒索攻击事件有关的实体及其相互关系。",
    "ttp_mapping": "将以下语句映射到MITRE ATT&CK矩阵，识别出其所包含的的技术或子技术ID。如果没有匹配的ID，则输出\"\"，反之，请输出T开头的ID（若有多个，用“, ”间隔）。"
}


# ============ 核心函数 ============

def load_model(model_path: str, base_model_path: str) -> Tuple[LlamaForCausalLM, LlamaTokenizer]:
    tokenizer = LlamaTokenizer.from_pretrained(model_path)
    tokenizer.pad_token = tokenizer.eos_token

    quantization_config = BitsAndBytesConfig(
        load_in_8bit=True,
        llm_int8_threshold=6.0
    )

    model = LlamaForCausalLM.from_pretrained(
        base_model_path,
        quantization_config=quantization_config,
        device_map="auto",
        torch_dtype=torch.float16
    )

    model = PeftModel.from_pretrained(model, model_path)
    model.eval()

    return model, tokenizer


def generate_response(text: str, instruction: str, model, tokenizer) -> str:
    model.eval()

    if text.strip():
        full_prompt = f'''Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Input:
{text}

### Response:
'''
    else:
        full_prompt = f'''Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Response:
'''

    inputs = tokenizer(
        full_prompt,
        return_tensors="pt",
        max_length=512,
        truncation=True,
        padding="max_length"
    )
    inputs = {k: v.to(model.device) for k, v in inputs.items()}

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=64,
            do_sample=True,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )

    input_length = inputs["input_ids"].shape[1]
    generated_ids = output[0][input_length:]
    return tokenizer.decode(generated_ids, skip_special_tokens=True)


# 子任务函数

def confirm_report_type(text, model, tokenizer):
    raw_result = generate_response(text, INSTRUCTIONS["topic_confirmation"], model, tokenizer)
    prefix = raw_result.strip().lower()[:2]
    if prefix == "ye":
        return "yes"
    elif prefix == "no":
        return "no"
    return "UNKNOWN"


def extract_malware_objects(text, model, tokenizer):
    raw_result = generate_response(text, INSTRUCTIONS["core_object_extraction"], model, tokenizer)
    parts = raw_result.split(" ", 1)
    return parts[0] if parts else ""


def extract_entities_and_relationships(text, model, tokenizer):
    paragraphs = text.split("\n")
    buffer = ""
    all_entities = []
    all_relationships = []

    def merge_unique(existing_list, new_item, key_fields):
        """避免重复的合并函数"""
        if not any(all(item[k] == new_item[k] for k in key_fields) for item in existing_list):
            existing_list.append(new_item)

    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        # 累加短段落
        if len(paragraph) < 100:
            buffer += paragraph + " "
            continue

        # 如果有缓存的短段落，合并进当前段
        if buffer:
            paragraph = buffer.strip() + " " + paragraph
            buffer = ""

        # 调用模型提取
        raw_result = generate_response(
            paragraph,
            INSTRUCTIONS["entity_relationship_extraction"],
            model,
            tokenizer
        )

        # 提取实体
        entity_pattern = re.compile(r"\(([^,]+),\s*([^)]+)\)")
        entity_matches = entity_pattern.finditer(raw_result)
        for match in entity_matches:
            entity_name = match.group(1).strip()
            entity_type = match.group(2).strip()
            merge_unique(all_entities, {"entity": entity_name, "type": entity_type}, ["entity", "type"])

        # 提取关系
        relationship_pattern = re.compile(r"\(([^,]+),\s*([^,]+),\s*([^)]+)\)")
        relationship_matches = relationship_pattern.finditer(raw_result)
        for match in relationship_matches:
            source = match.group(1).strip()
            relation = match.group(2).strip()
            target = match.group(3).strip()
            merge_unique(all_relationships, {
                "source": source,
                "relation": relation,
                "target": target
            }, ["source", "relation", "target"])

    # 如果最后 buffer 还有内容，也处理一次
    if buffer.strip():
        raw_result = generate_response(
            buffer.strip(),
            INSTRUCTIONS["entity_relationship_extraction"],
            model,
            tokenizer
        )

        entity_pattern = re.compile(r"\(([^,]+),\s*([^)]+)\)")
        entity_matches = entity_pattern.finditer(raw_result)
        for match in entity_matches:
            entity_name = match.group(1).strip()
            entity_type = match.group(2).strip()
            merge_unique(all_entities, {"entity": entity_name, "type": entity_type}, ["entity", "type"])

        relationship_pattern = re.compile(r"\(([^,]+),\s*([^,]+),\s*([^)]+)\)")
        relationship_matches = relationship_pattern.finditer(raw_result)
        for match in relationship_matches:
            source = match.group(1).strip()
            relation = match.group(2).strip()
            target = match.group(3).strip()
            merge_unique(all_relationships, {
                "source": source,
                "relation": relation,
                "target": target
            }, ["source", "relation", "target"])

    return {
        "entities": all_entities,
        "relationships": all_relationships
    }


def extract_ttp(text, model, tokenizer):
    # 逐句识别出文本中的ttp，建立ttp与核心对象之间的关系
    ttp_text = generate_response(text, INSTRUCTIONS["ttp_mapping"], model, tokenizer)
    ttp_sentences = nltk.sent_tokenize(ttp_text)
    ttp_results = []
    for sentence in ttp_sentences:
        sentence = sentence.strip()
        if sentence:
            ttp_id = re.search(r'T\d+(?:\.\d+)?', sentence)
            if ttp_id:
                ttp_results.append(ttp_id.group())
    return ttp_results  # 返回列表格式


# 实体与关系处理函数
def process_entities_and_relationships(entities_and_relationships_initial, report_text):
    entities = entities_and_relationships_initial["entities"]
    relationships = entities_and_relationships_initial["relationships"]

    # 过滤实体
    valid_entities = []
    for entity in entities:
        entity_name = entity["entity"]
        entity_type = entity["type"]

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
        if is_security_org:
            print(f"过滤安全组织实体: {entity_name} ({entity_type})")
            continue  # 符合过滤条件，跳过添加

        valid_entities.append({"entity": entity_name, "type": entity_type})

    # 过滤关系
    valid_relationships = []
    for relationship in relationships:
        source_name = relationship["source"]
        relationship_type = relationship["relation"]
        target_name = relationship["target"]

        # 检查关系是否在所给24个单词之内
        for std_type in STANDARD_RELATIONSHIP_TYPES:
            if std_type.lower() in relationship_type.lower():
                relationship_type = std_type
                break
        if relationship_type not in STANDARD_RELATIONSHIP_TYPES:
            print(f"过滤非给定类型的关系: ({source_name}, {relationship_type}, {target_name})")
            continue

        # 检查 source_name 和 target_name 都在实体名称列表中
        entity_names = [entity["entity"] for entity in valid_entities]
        for entity_name in entity_names:
            if entity_name.lower() == source_name.lower():
                source_name = entity_name
            if entity_name.lower() == target_name.lower():
                target_name = entity_name
        if source_name not in entity_names or target_name not in entity_names:
            print(f"过滤无效关系: ({source_name}, {relationship_type}, {target_name})")
            continue

        valid_relationships.append({"source": source_name, "relation": relationship_type, "target": target_name})

    # 过滤掉在关系中未被引用的实体
    related_entity_names = set()
    for relationship in valid_relationships:
        related_entity_names.add(relationship["source"])
        related_entity_names.add(relationship["target"])
    new_entities = []
    for entity in valid_entities:
        if entity["entity"] in related_entity_names:
            new_entities.append(entity)
        else:
            print(f"过滤无关实体: {entity['entity']} ({entity['type']})")
    valid_entities = new_entities

    # 实体去重
    unique_entities = []
    entity_keys = set()
    for entity in valid_entities:
        key = (entity["entity"], entity["type"])
        if key not in entity_keys:
            unique_entities.append(entity)
            entity_keys.add(key)
    valid_entities = unique_entities

    # 关系去重
    unique_relationships = []
    relationship_keys = set()
    for relationship in valid_relationships:
        key = (relationship["source"], relationship["relation"], relationship["target"])
        if key not in relationship_keys:
            unique_relationships.append(relationship)
            relationship_keys.add(key)
    valid_relationships = unique_relationships

    return {
        "entities": valid_entities,
        "relationships": valid_relationships
    }


def process(core_object, entities_and_relationships, ttp):
    entities = entities_and_relationships["entities"]
    relationships = entities_and_relationships["relationships"]

    # 找出所有 Technique 类型的实体名称
    technique_entities = {e["entity"] for e in entities if e["type"] == "Technique"}

    """
    # 清除已有的 execute 类型关系（source 为 core_object，target 是 Technique）
    relationships = [
        r for r in relationships
        if not (
            r["source"] == core_object and
            r["relation"] == "execute" and
            r["target"] in technique_entities
        )
    ]    
    """

    # 输出并清除已有的 execute 类型关系（source 为 core_object，target 是 Technique）
    filtered_out = []
    for r in relationships:
        if (
                r["source"] == core_object and
                r["relation"] == "execute" and
                r["target"] in technique_entities
        ):
            filtered_out.append(r)

    for rel in filtered_out:
        print(f"过滤已有的主要对象执行技术的关系: ({rel['source']}, {rel['relation']}, {rel['target']})")

    # 实际进行过滤
    relationships = [
        r for r in relationships
        if r not in filtered_out
    ]

    for ttp_item in ttp:
        relation = {"source": core_object, "relation": "execute", "target": ttp_item}
        print(f"添加新的主要对象执行技术的关系: ({relation['source']}, {relation['relation']}, {relation['target']})")
        relationships.append(relation)
        # 检查并添加 TTP 实体
        ttp_entry = {"entity": ttp_item, "type": "Technique"}
        if not any(e["entity"].lower() == ttp_item.lower() for e in entities):
            entities.append(ttp_entry)

    # 再次过滤掉在关系中未被引用的实体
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

    return {"entities": entities, "relationships": relationships}


# ============ 主程序 ============

if __name__ == "__main__":
    try:
        default_work_dir = Path(__file__).resolve().parents[1] / "Lora_fine_tuning"
        work_dir = Path(os.environ.get("CTI_TEX_WORK_DIR", default_work_dir)).expanduser().resolve()
        json_file_path = work_dir / "data" / "reports.json"

        # Paths match the 5000-sample ER training flow in the README.
        base_model_path = os.environ.get("CTI_TEX_BASE_MODEL", str(work_dir / "base_models" / "llama-2-7b-hf"))
        topic_model_path = str(work_dir / "results" / "topic" / "train" / "final_adapter")
        object_model_path = str(work_dir / "results" / "object" / "train" / "final_adapter")
        er_model_path = str(work_dir / "results" / "er" / "5000" / "train" / "final_adapter")
        ttp_model_path = str(work_dir / "results" / "ttp" / "train" / "final_adapter")

        # 加载模型
        print("加载模型中...")
        topic_model, topic_tokenizer = load_model(topic_model_path, base_model_path)
        object_model, object_tokenizer = load_model(object_model_path, base_model_path)
        er_model, er_tokenizer = load_model(er_model_path, base_model_path)
        ttp_model, ttp_tokenizer = load_model(ttp_model_path, base_model_path)
        print("所有模型加载完成。")

        # 加载 JSON 文件
        with open(json_file_path, 'r', encoding='utf-8') as f:
            reports = json.load(f)

        counter = 0
        start_index = 1  # 可修改开始处理的编号

        for index, report in enumerate(reports, start=1):
            if index < start_index:
                continue  # 跳过前 n-1 个报告

            topic_retries = 0
            core_object_retries = 0
            entities_relationships_retries = 0

            while True:
                if 'topic' not in report:
                    title = report.get('title', '')
                    content = report.get('content', '').strip()  # 去除字符串两端的空白字符（包括换行符 \n 等）
                    report_text = f"Title:\n{title}\n\nContent:\n{content}"

                    print(f'\n\n正在处理第{index}个报告: {title}\n')

                    # 主题确认
                    if content == "":
                        topic = "no"
                    else:
                        topic = confirm_report_type(report_text, topic_model, topic_tokenizer)
                        if topic not in ["yes", "no"]:
                            topic_retries += 1
                            if topic_retries > 3:
                                print(f"主题确认重试超过3次，跳过第 {index} 个报告，继续处理下一个。\n")
                                break
                            continue
                    report['topic'] = topic

                    if topic == "yes":
                        # 主要对象提取
                        core_object = extract_malware_objects(report_text, object_model, object_tokenizer)
                        if core_object not in report_text:
                            core_object_retries += 1
                            if core_object_retries > 3:
                                print(f"核心对象提取重试超过3次，跳过第 {index} 个报告，继续处理下一个。\n")
                                break
                            continue

                        # 实体与关系识别
                        entities_and_relationships_initial = extract_entities_and_relationships(report_text, er_model,
                                                                                                er_tokenizer)
                        entities_and_relationships = process_entities_and_relationships(
                            entities_and_relationships_initial, report_text)

                        # 检查 core_object 是否在 entities 中并替换名称
                        entities = entities_and_relationships.get('entities', [])
                        core_object_in_entities = False
                        for entity in entities:
                            if entity['entity'].lower() == core_object.lower():
                                core_object = entity['entity']
                                if entity['type'] == "Malware" or entity['type'] == "Attacker":
                                    core_object_in_entities = True

                        # TTP
                        if core_object_in_entities:
                            ttp = extract_ttp(report_text, ttp_model, ttp_tokenizer)
                            if ttp == []:
                                entities_and_relationships_new = entities_and_relationships
                            else:
                                entities_and_relationships_new = process(core_object, entities_and_relationships, ttp)
                            report['topic'] = topic
                            report['core_object'] = core_object
                            report['entities_and_relationships'] = entities_and_relationships
                            report['ttp'] = ttp  # 保存为列表格式
                            report['entities_and_relationships_new'] = entities_and_relationships_new
                        else:
                            report['topic'] = topic
                            report['core_object'] = core_object
                            report['entities_and_relationships'] = entities_and_relationships

                    else:
                        report['topic'] = topic

                counter += 1

                # 每处理1条自动保存
                with open(json_file_path, 'w', encoding='utf-8') as f:
                    json.dump(reports, f, indent=4, ensure_ascii=False)

                break

        print(f"\n处理完成！共处理 {counter} 个新报告。")

    except Exception as e:
        print(f"发生严重错误: {str(e)}")
        traceback.print_exc()