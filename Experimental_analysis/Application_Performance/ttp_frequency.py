import json
import os
from collections import Counter
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter
import numpy as np

# 设置中文字体和解决负号显示问题
mpl.rcParams['font.sans-serif'] = ['SimHei']
mpl.rcParams['axes.unicode_minus'] = False

def load_json_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data_list = json.load(f)
            return data_list
    except json.JSONDecodeError as e:
        print(f"JSON解析错误: {str(e)}")
        return None
    except Exception as e:
        print(f"文件读取错误: {str(e)}")
        return None

def output_json_file(output_file_path, data):
    with open(output_file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print(f"结果已成功导出到 {output_file_path}")

def count_ttp_frequency(data_list):
    ttp_frequency = Counter()
    for data in data_list:
        if 'ttp' not in data:
            continue
        ttp_list = data.get('ttp', [])
        for ttp in ttp_list:
            # 提取小数点前的值
            ttp = ttp.split('.')[0]
            ttp_frequency[ttp] += 1
    sorted_ttp = dict(ttp_frequency.most_common())
    return sorted_ttp

def generate_ttp_frequency(data, title, output_file_path):
    # 按频次排序并取前 10 个 TTP
    sorted_data = sorted(data.items(), key=lambda item: item[1], reverse=True)
    top_10_data = sorted_data[:15]

    x_labels = [item[0] for item in top_10_data]
    values = [item[1] for item in top_10_data]

    # 计算累积百分比
    total = sum(data.values())
    cumulative_percent = np.cumsum(values) / total * 100

    # 创建画布
    fig, ax1 = plt.subplots(figsize=(10, 6))
    plt.subplots_adjust(left=0.1, right=0.85, bottom=0.3, top=0.85)

    # 绘制条形图（主坐标轴）
    bars = ax1.bar(x_labels, values, color='#1f77b4', alpha=0.7)
    ax1.set_ylabel("出现频次", fontsize=15)

    ax1.tick_params(axis='y', labelsize=13)

    # 设置 X 轴标签
    ax1.tick_params(axis='x', rotation=45, labelsize=14)
    ax1.set_xticks(range(len(x_labels)))
    ax1.set_xticklabels(x_labels, ha='right')

    # 创建次坐标轴（累积百分比）
    ax2 = ax1.twinx()
    ax2.plot(range(len(x_labels)), cumulative_percent,
             color='#ff7f0e', marker='o', linewidth=2)
    ax2.set_ylim(0, 110)
    ax2.set_ylabel("累积百分比 (%)", fontsize=15)

    ax2.tick_params(axis='y', labelsize=13)

    # 添加累积百分比标签
    for i, percent in enumerate(cumulative_percent):
        ax2.text(i, percent + 2, f'{percent:.1f}%',
                 ha='center', va='bottom',
                 fontsize=12, color='#ff7f0e')

    # 添加辅助线
    ax2.axhline(80, color='red', linestyle='--', linewidth=1)
    ax2.text(len(x_labels) - 1, 82, '80% 基准线',
             color='red', ha='right', fontsize=13)

    # 优化布局
    plt.grid(axis='y', alpha=0.3)
    fig.tight_layout()

    # 保存图片
    plt.show()
    # plt.savefig(output_file_path, dpi=700, bbox_inches='tight')
    print(f"帕累托图已生成：{output_file_path}")

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    reports_file = os.path.join(script_dir, "..", "..", "System_Construction", "Database", "reports.json")
    output_dir = script_dir

    try:
        data_list = load_json_file(reports_file)
        if data_list is None:
            print("无法加载数据文件")
            return

        # 勒索软件常用ttp技战术
        ttp_frequency = count_ttp_frequency(data_list)
        generate_ttp_frequency(ttp_frequency, "勒索软件常用TTP技战术帕累托图", os.path.join(output_dir, "ttp_frequency.png"))

    except Exception as e:
        print(f"发生错误: {str(e)}")

if __name__ == "__main__":
    main()