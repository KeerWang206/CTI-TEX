import json
import os

def transform_json_structure(input_file_path, output_file_path):
    # 初始化一个空列表来存储转换后的数据
    transformed_data = []

    # 读取原始JSON文件
    with open(input_file_path, 'r', encoding='utf-8') as file:
        # 由于原始文件中的JSON对象是列表格式，我们直接加载整个文件
        data = json.load(file)

        # 遍历每个JSON对象
        for entry in data:
            # 检查labels字段是否为空
            # if not entry.get("label"):
            #     continue  # 跳过labels为空的行
            # 创建一个新的字典来存储转换后的条目
            transformed_entry = {
                "description": entry["text"],
                "technique": entry["label"]
            }
            # 将转换后的条目添加到列表中
            transformed_data.append(transformed_entry)

    # 将转换后的数据写入新文件
    with open(output_file_path, 'w', encoding='utf-8') as file:
        # 将整个列表写入文件，确保格式正确
        json.dump(transformed_data, file, ensure_ascii=False, indent=4)

# 示例用法
script_dir = os.path.dirname(os.path.abspath(__file__))  # 获取当前脚本所在目录
input_file_path = os.path.join(script_dir, "tram-main", "data", "tram2-data", "single_label.json")
output_file_path = os.path.join(script_dir, "technique_single.json")  # 保存修改后JSON文件的路径
transform_json_structure(input_file_path, output_file_path)
