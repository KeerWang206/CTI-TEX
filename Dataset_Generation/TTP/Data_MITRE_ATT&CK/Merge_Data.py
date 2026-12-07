import json
import os

def merge_json_files(input_dir, output_file):
    """
    合并多个 JSON 文件的内容到一个文件中。
    """
    merged_data = []

    # 遍历输入目录中的所有 JSON 文件
    for filename in os.listdir(input_dir):
        if filename.endswith(".json"):
            file_path = os.path.join(input_dir, filename)

            # 读取 JSON 文件
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

                # 确保数据是列表格式
                if isinstance(data, list):
                    merged_data.extend(data)
                else:
                    print(f"文件 {filename} 不是有效的 JSON 列表格式，将被忽略。")

    # 将合并后的数据保存到输出文件
    with open(output_file, "w", encoding="utf-8") as output:
        json.dump(merged_data, output, ensure_ascii=False, indent=4)

    print(f"合并后的数据已保存到 {output_file}")

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))  # 获取当前脚本所在目录
    # 输入目录，包含多个 JSON 文件
    input_directory = script_dir

    # 输出文件路径
    output_file_path = os.path.join(script_dir, "mitre_attack_data.json")

    # 合并 JSON 文件
    merge_json_files(input_directory, output_file_path)
