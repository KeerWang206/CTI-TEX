import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']  # 微软雅黑
plt.rcParams['axes.unicode_minus'] = False


def plot_combined_f1_curves(json_file):
    with open(json_file, 'r') as f:
        data = json.load(f)['tasks']

    # 任务名称和颜色配置
    task_config = {
        "topic_confirmation": {"name": "主题确认", "color": "#1f77b4", "marker": "o"},
        "object_extraction": {"name": "核心对象提取", "color": "#ff7f0e", "marker": "s"},
        "entity_relation": {"name": "实体与关系识别", "color": "#2ca02c", "marker": "D"},
        "ttp_classification": {"name": "TTP", "color": "#d62728", "marker": "^"}
    }

    plt.figure(figsize=(10, 6))

    # 绘制所有任务的曲线
    for task_key, task_data in data.items():
        epochs = task_data['epochs']
        config = task_config[task_key]

        # 训练F1曲线
        plt.plot(epochs, task_data['train_f1'],
                 linestyle='--', marker=config["marker"],
                 color=config["color"], alpha=0.7,
                 label=f'{config["name"]} (训练)')

        # 验证F1曲线
        plt.plot(epochs, task_data['val_f1'],
                 linestyle='-', marker=config["marker"],
                 color=config["color"], linewidth=2,
                 label=f'{config["name"]} (验证)')

    # 图表装饰
    # plt.title('各任务训练与验证F1分数对比', pad=20, fontsize=14)
    plt.xlabel('训练轮数 (Epoch)', fontsize=15)
    plt.ylabel('F1值', fontsize=15)
    plt.xticks(np.arange(1, 6),fontsize=14)
    plt.yticks(fontsize=14)
    plt.grid(linestyle='--', alpha=0.3)

    # 合并图例并调整位置
    handles, labels = plt.gca().get_legend_handles_labels()
    plt.legend(handles, labels, bbox_to_anchor=(1.05, 1),
               loc='upper left', borderaxespad=0., fontsize=12, labelspacing=1)

    plt.tight_layout()
    # plt.savefig('combined_f1_curves.png', dpi=300, bbox_inches='tight')
    plt.show()


# 调用函数生成图像
plot_combined_f1_curves(Path(__file__).resolve().parents[1] / 'results/metrics_summary/F1_Score/all_tasks_f1_scores.json')
