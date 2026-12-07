import json
import csv
import os
import re

# 当前脚本路径
script_dir = os.path.dirname(os.path.abspath(__file__))

# JSON文件路径
json_file_path = os.path.join(
    os.environ.get("CTI_TEX_DATA_DIR", os.path.join(script_dir, "..", "Database")),
    "reports.json",
)

# 输出目录路径
output_dir = os.environ.get(
    "CTI_TEX_CSV_DIR",
    os.path.join(script_dir, "output", "neo4j_import"),
)

# 如果输出目录不存在，创建它
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# 读取JSON数据
with open(json_file_path, 'r', encoding='utf-8') as file:
    data = json.load(file)

# 用于存储实体的字典
entity_categories = {}
# 用于存储实体名字到ID和类型的映射
entity_lookup = {}

# 处理所有实体
for item in data:
    if "entities_and_relationships_new" in item:
        for entity_info in item["entities_and_relationships_new"]["entities"]:
            entity_type = re.sub(r"[^A-Za-z0-9_]+", "_", entity_info["type"]).strip("_")
            if not entity_type:
                continue
            entity_name = entity_info["entity"]

            if entity_type not in entity_categories:
                entity_categories[entity_type] = {"entities": [], "seen": set()}

            entity_name_lower = entity_name.lower()
            if entity_name_lower not in entity_categories[entity_type]["seen"]:
                entity_id = len(entity_categories[entity_type]["entities"]) + 1
                entity_categories[entity_type]["entities"].append({"id": entity_id, "name": entity_name})
                entity_categories[entity_type]["seen"].add(entity_name_lower)
                entity_lookup[entity_name] = (entity_type, entity_id)

# 保存实体到CSV
for entity_type, content in entity_categories.items():
    csv_filename = os.path.join(output_dir, f"{entity_type}.csv")
    with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["id", "entity_name"])
        for entity in content["entities"]:
            writer.writerow([entity["id"], entity["name"]])

# 处理关系
relationship_categories = {}

for item in data:
    if "entities_and_relationships_new" in item:
        if "relationships" in item["entities_and_relationships_new"]:
            for rel in item["entities_and_relationships_new"]["relationships"]:
                source_name = rel["source"]
                target_name = rel["target"]
                relation_type = rel["relation"]

                if source_name not in entity_lookup or target_name not in entity_lookup:
                    # 可能存在遗漏实体，跳过
                    continue

                source_type, source_id = entity_lookup[source_name]
                target_type, target_id = entity_lookup[target_name]

                rel_key = f"{source_type}_TO_{target_type}"
                if rel_key not in relationship_categories:
                    relationship_categories[rel_key] = []

                relationship_categories[rel_key].append({
                    "source_id": source_id,
                    "target_id": target_id,
                    "relation": relation_type
                })

# 保存关系到CSV
for rel_key, relationships in relationship_categories.items():
    csv_filename = os.path.join(output_dir, f"{rel_key}.csv")
    with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["source_id", "target_id", "relation"])
        for rel in relationships:
            writer.writerow([rel["source_id"], rel["target_id"], rel["relation"]])

print("处理完成！")
