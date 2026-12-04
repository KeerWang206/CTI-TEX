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
    train_data = data[:split_index]
    eval_data = data[split_index:]

    # 写入 all_data.json
    with open(output_file1, 'w', encoding='utf-8') as file:
        json.dump(train_data, file, ensure_ascii=False, indent=4)

    # 写入 eval_data.json
    with open(output_file2, 'w', encoding='utf-8') as file:
        json.dump(eval_data, file, ensure_ascii=False, indent=4)

split_json_file_randomly('ttp_data.json', 'ttp_data_train.json', 'ttp_data_eval.json')