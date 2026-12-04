import json
import random

def split_json_file_randomly(input_file, output_file1, output_file2, split_ratio=0.8):
    # 读取原始 JSON 文件
    with open(input_file, 'r', encoding='utf-8') as file:
        data = json.load(file)

    # 打乱数据顺序
    random.shuffle(data)

    # 计算分割点
    split_index = int(len(data) * split_ratio)

    # 分割数据
    all_data = data[:split_index]
    eval_data = data[split_index:]

    # 写入 all_data.json
    with open(output_file1, 'w', encoding='utf-8') as file:
        json.dump(all_data, file, ensure_ascii=False, indent=4)

    # 写入 eval_data.json
    with open(output_file2, 'w', encoding='utf-8') as file:
        json.dump(eval_data, file, ensure_ascii=False, indent=4)

# 使用示例
# split_json_file_randomly('all_data_1800.json', 'er_data_1800_train.json', 'er_data_1800_eval.json')
split_json_file_randomly('all_data_5000.json', 'er_data_5000_train.json', 'er_data_5000_eval.json')