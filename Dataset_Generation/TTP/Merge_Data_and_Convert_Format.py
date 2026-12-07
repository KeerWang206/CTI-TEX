import json
import os

def merge_json_files(input_dir, output_file):
    """
    合并多个 JSON 文件的内容到一个文件中，并去重。
    """
    merged_data = []
    seen_pairs = set()  # 用于去重，存储已见过的 (input, output)

    for filename in os.listdir(input_dir):

        path = os.path.join(input_dir, filename)
        if os.path.isdir(path):
            for filename2 in os.listdir(path):
                if filename2 in {"tram_data.json", "mitre_attack_data.json"}:
                    file_path = os.path.join(path, filename2)

                    with open(file_path, "r", encoding="utf-8") as file:
                        data = json.load(file)

                        if isinstance(data, list):
                            for item in data:
                                input_value = item.get("description")
                                output_value = item.get("technique")

                                # 用于去重的键
                                pair_key = (input_value, output_value)

                                if pair_key in seen_pairs:
                                    continue  # 已存在，跳过

                                seen_pairs.add(pair_key)  # 加入已处理集合

                                sample = {
                                    "instruction": "将以下语句映射到MITRE ATT&CK矩阵，识别出其所包含的的技术或子技术ID。如果没有匹配的ID，则输出\"\"，反之，请输出T开头的ID（若有多个，用“, ”间隔）。",
                                    "input": input_value,
                                    "output": output_value
                                }
                                merged_data.append(sample)
                        else:
                            print(f"文件 {filename2} 不是有效的 JSON 列表格式，将被忽略。")

    with open(output_file, "w", encoding="utf-8") as output:
        json.dump(merged_data, output, ensure_ascii=False, indent=4)

    print(f"合并后的数据已保存到 {output_file}，共计样本数：{len(merged_data)}")

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_directory = script_dir
    output_file_path = os.path.join(script_dir, "ttp_data.json")
    merge_json_files(input_directory, output_file_path)

