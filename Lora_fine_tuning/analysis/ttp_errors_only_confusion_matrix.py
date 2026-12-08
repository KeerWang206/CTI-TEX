import json
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, classification_report
from matplotlib.colors import LinearSegmentedColormap
import matplotlib
from pathlib import Path


matplotlib.rcParams['font.family'] = 'Microsoft YaHei'  # 设置中文字体
matplotlib.rcParams['axes.unicode_minus'] = False  # 正常显示负号


def load_json_file(filepath):
    """安全加载JSON文件，处理编码问题"""
    with open(filepath, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            return None

def analyze_ttp_errors_only(data):
    true_labels = []
    pred_labels = []

    for item in data:
        true_tech = item.get('true_technique', '')
        pred_tech = item.get('predicted_technique', '')
        if true_tech:
            pred_tech = pred_tech.upper().strip() if pred_tech else 'UNKNOWN'
            if true_tech != pred_tech:  # 只保留预测错误的
                true_labels.append(true_tech)
                pred_labels.append(pred_tech)

    if not true_labels:
        print("没有发现预测错误的数据！")
        return

    # 要去除的技术ID
    techniques_to_remove = {'T1562.001','T1105, T1021.001', 'T1566.001', 'T1140', 'T1036.005', 'T1083', 'T1055, T1140'}

    # 去除 true_labels 和 pred_labels 中涉及到的样本
    filtered_true_labels = []
    filtered_pred_labels = []
    for t, p in zip(true_labels, pred_labels):
        if t not in techniques_to_remove and p not in techniques_to_remove:
            filtered_true_labels.append(t)
            filtered_pred_labels.append(p)

    # 更新 labels
    all_techniques = sorted(list(set(filtered_true_labels + filtered_pred_labels)))

    # 生成错误预测的混淆矩阵
    cm = confusion_matrix(filtered_true_labels, filtered_pred_labels, labels=all_techniques)

    # 绘制热力图
    plt.figure(figsize=(8, 6.5))
    cmap = LinearSegmentedColormap.from_list('custom_blue', ['#fff5f0', '#fb6a4a', '#67000d'], N=256)

    ax = sns.heatmap(cm, annot=True, fmt='d',
                     xticklabels=all_techniques,
                     yticklabels=all_techniques,
                     cmap=cmap,
                     cbar_kws={'label': '误分类计数'},  # 设置颜色条标签字体大小
                     linewidths=0.5, linecolor='lightgray')


    plt.xlabel('错误预测', fontsize=12)
    plt.ylabel('真实标签', fontsize=12)

    # 倾斜
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right', fontsize=8)
    ax.set_yticklabels(ax.get_yticklabels(), rotation=45, fontsize=8)

    plt.tight_layout()
    # plt.savefig('ttp_errors_only_confusion_matrix.pdf', dpi=1000, bbox_inches='tight')  # 保存为PDF格式
    plt.show()
    print("成功生成错误预测混淆矩阵。")

    error_cm_df = pd.DataFrame(cm, index=all_techniques, columns=all_techniques)

    return error_cm_df


if __name__ == "__main__":
    json_path = Path(__file__).resolve().parents[1] / 'results/ttp/eval/all_predictions.json'

    data = load_json_file(json_path)
    if data is None:
        print("无法加载JSON文件，请检查文件路径和内容格式")
        exit(1)

    try:
        result_df = analyze_ttp_errors_only(data)
    except Exception as e:
        print(f"分析过程中出错: {e}")
