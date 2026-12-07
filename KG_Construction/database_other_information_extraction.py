import json
import os

#--------------------------------------------------进一步提取信息----------------------------------------------------------------
def extract_info(entities_and_relationships, core_object):
    entities = entities_and_relationships.get('entities', [])

    related_attackers = []
    ransom_demands = []
    payment_methods = []
    victims = []
    leaked_data = []
    propagation_methods = []
    encryption_algorithms = []
    tools = []
    vulnerabilities = []
    hashes = []
    files = []
    urls = []
    domains = []
    ips = []


    for entity in entities:
        if entity['entity'] != core_object:
            if entity['type'] in ['Malware', 'Attacker']:
                related_attackers.append(entity['entity'])
            elif entity['type'] == 'Ransom Demand':
                ransom_demands.append(entity['entity'])
            elif entity['type'] == 'Payment Method':
                payment_methods.append(entity['entity'])
            elif entity['type'] == 'Victim':
                victims.append(entity['entity'])
            elif entity['type'] == 'Data Type':
                leaked_data.append(entity['entity'])
            elif entity['type'] == 'Propagation Method':
                propagation_methods.append(entity['entity'])
            elif entity['type'] == 'Encryption Algorithm':
                encryption_algorithms.append(entity['entity'])
            elif entity['type'] == 'Tool':
                tools.append(entity['entity'])
            elif entity['type'] == 'Vulnerability':
                vulnerabilities.append(entity['entity'])
            elif entity['type'] == 'Hash':
                hashes.append(entity['entity'])
            elif entity['type'] == 'File':
                files.append(entity['entity'])
            elif entity['type'] == 'URL':
                urls.append(entity['entity'])
            elif entity['type'] == 'Domain':
                domains.append(entity['entity'])
            elif entity['type'] == 'IP':
                ips.append(entity['entity'])


    return {
        #相关恶意软件/攻击者
        "Related Attacker": related_attackers,
        "Propagation Method": propagation_methods,
        "Data Type": leaked_data,
        "Encryption Algorithm": encryption_algorithms,
        "Victim": victims,
        "Ransom Demand": ransom_demands,
        "Payment Method": payment_methods,
        "Tool": tools,
        "Vulnerability": vulnerabilities,
        "Hash": hashes,
        "File": files,
        "URL": urls,
        "Domain": domains,
        "IP": ips
    }

if __name__ == "__main__":
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        json_file_path = os.path.join(
            os.environ.get("CTI_TEX_DATA_DIR", os.path.join(script_dir, "..", "Database")),
            "reports.json",
        )

        # 读取 JSON 文件
        with open(json_file_path, 'r', encoding='utf-8') as file:
            reports = json.load(file)
        counter = 0
        for index, report in enumerate(reports, start=1):
            if 'entities_and_relationships_new' not in report: # or 'Related Attacker' in report:
                continue
            else:
                core_object = report['core_object']
                entities_and_relationships_new = report['entities_and_relationships_new']
                # 获取其他信息
                result = extract_info(entities_and_relationships_new, core_object)
                report.update(result)
                counter += 1

        # 将更新后的报告写回 JSON 文件
        with open(json_file_path, 'w', encoding='utf-8') as file:
            json.dump(reports, file, indent=4, ensure_ascii=False)
        print(f"共处理了{counter}个报告")

    except Exception as e:
        print(f"发生错误: {str(e)}")
        import traceback
        traceback.print_exc()  # 输出详细的异常信息
