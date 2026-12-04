import json
import os

def transform_json_structure(input_file_path, output_file_path):
    transformed_data = []

    with open(input_file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

        for entry in data:
            # 原始 labels 是列表类型，这里转换成指定格式的字符串
            labels = entry.get("labels", [])
            if isinstance(labels, list):
                if not labels:
                    label_str = ""
                else:
                    label_str = ", ".join(labels)
            else:
                label_str = str(labels)  # 非列表 fallback

            transformed_entry = {
                "description": entry.get("sentence", ""),
                "technique": label_str
            }
            transformed_data.append(transformed_entry)

    with open(output_file_path, 'w', encoding='utf-8') as file:
        json.dump(transformed_data, file, ensure_ascii=False, indent=4)

    print(f"✅ 转换完成，保存至: {output_file_path}，共处理 {len(transformed_data)} 条记录。")

# 示例用法
if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_file_path = os.path.join(script_dir, "tram-main", "data", "tram2-data", "multi_label.json")
    output_file_path = os.path.join(script_dir, "technique_multi.json")
    transform_json_structure(input_file_path, output_file_path)
