import json
import os
import re


# 清理 description 字段，移除 HTML 标签、超链接和引用，仅保留正文内容。
def clean_description(description):
    # 保留 <code> 标签内的内容，而不是直接删除
    description = re.sub(r'<code>(.*?)</code>', r'\1', description)
    # 去除 Markdown 链接 [文本](URL)
    description = re.sub(r'\[([^\]]+)\]\(https?://[^\)]+\)', r'\1', description)
    # 去除 `(Citation: ...)` 引用
    description = re.sub(r'\(Citation:.*?\)', '', description)
    # 移除多余的换行符，避免删除内容后出现空白区域
    description = re.sub(r'\n\s*\n', '\n\n', description).strip()
    return description


script_dir = os.path.dirname(os.path.abspath(__file__))  # 获取当前脚本所在目录
file = os.path.join(script_dir, "attack-stix-data-master", "enterprise-attack.json")
# 读取 JSON 文件
with open(file, "r", encoding="utf-8") as file:
    data = json.load(file)

# 存储提取的数据
attack_patterns = []

# 遍历 objects 列表
for obj in data.get("objects", []):
    if obj.get("type") == "attack-pattern":
        # 获取 external_id
        external_id = None
        for ref in obj.get("external_references", []):
            if ref.get("source_name") == "mitre-attack":
                external_id = ref.get("external_id")
                break  # 找到后即可退出

        # 获取 name 和 description
        name = obj.get("name")
        description = obj.get("description")
        if not external_id or not description:  # 如果 external_id 或 description 为空，则跳过当前行
            continue
        cleaned_description = clean_description(description)

        # 添加到列表
        attack_patterns.append({
            "description": f"{name}: \n{cleaned_description}",
            "technique": external_id
        })

# 输出结果
for pattern in attack_patterns:
    print(pattern)

# 将结果保存到 JSON 文件
output_file_path = os.path.join(script_dir, "enterprise_technique.json")
with open(output_file_path, "w", encoding="utf-8") as output_file:
    json.dump(attack_patterns, output_file, ensure_ascii=False, indent=4)

print(f"结果已保存到 {output_file_path}")
