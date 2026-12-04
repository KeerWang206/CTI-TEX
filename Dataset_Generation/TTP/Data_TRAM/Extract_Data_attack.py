import json
import os
import re



script_dir = os.path.dirname(os.path.abspath(__file__))  # 获取当前脚本所在目录
file = os.path.join(script_dir, "tram-main", "data", "training", "attack_may_2023_merged_bootstrap_data2.json")
# 读取 JSON 文件
with open(file, "r", encoding="utf-8") as file:
    data = json.load(file)

# 存储提取的数据
attack_patterns = []

# 遍历 objects 列表
for sen in data.get("sentences", []):
    if not sen.get("mappings"):
        continue

    description = sen.get("text")
    for s in sen.get("mappings", []):
        technique = s.get("attack_id")
        name = s.get("technique_name")
        break  # 找到后即可退出

    # 添加到列表
    attack_patterns.append({
        "description": f"{name}: \n{description}",
        "technique": technique
    })

# 输出结果
for pattern in attack_patterns:
    print(pattern)

# 将结果保存到 JSON 文件
output_file_path = os.path.join(script_dir, "technique_attack.json")
with open(output_file_path, "w", encoding="utf-8") as output_file:
    json.dump(attack_patterns, output_file, ensure_ascii=False, indent=4)

print(f"结果已保存到 {output_file_path}")
