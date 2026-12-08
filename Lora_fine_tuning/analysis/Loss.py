import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from google.protobuf.duration import from_timedelta
from matplotlib import rcParams

# 设置中文字体（确保系统支持中文显示）
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']  # 微软雅黑
plt.rcParams['axes.unicode_minus'] = False


def plot_all_tasks_loss(json_file):
    with open(json_file, 'r') as f:
        data = json.load(f)['tasks']

    # 任务名称中英文映射
    task_name_map = {
        "topic_confirmation": "（1）主题确认",
        "object_extraction": "（2）核心对象提取",
        "entity_relation": "（3）实体与关系识别",
        "ttp_classification": "（4）TTP"
        # "topic_confirmation": "（1）主题确认任务损失曲线",
        # "object_extraction": "（2）核心对象提取任务损失曲线",
        # "entity_relation": "（3）实体与关系识别任务损失曲线",
        # "ttp_classification": "（4）TTP分类任务损失曲线"
    }

    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()

    for idx, (task_key, task_data) in enumerate(data.items()):
        ax = axes[idx]
        epochs = task_data['epochs']
        task_name = task_name_map[task_key]

        # 绘制训练和验证损失曲线
        ax.plot(epochs, task_data['train_loss'],
                linestyle='-', marker='o', color='#4393C3FF', markersize=8,
                label='训练损失')
        ax.plot(epochs, task_data['val_loss'],
                linestyle='-', marker='^', color='#D6604DFF', markersize=8,
                label='验证损失')
        # ax.plot(epochs, task_data['val_loss'],
        #         linestyle='--', marker='x', color='#D6604DFF', markersize=8,
        #         label='验证损失')

        # 标注关键点（最低验证损失）
        min_val_loss = min(task_data['val_loss'])
        min_epoch = epochs[task_data['val_loss'].index(min_val_loss)]
        ax.scatter(min_epoch, min_val_loss, marker='s', color='#119949FF', zorder=5,
                   s=80,  # 增加大小（默认约为 36）
                   label=f'最低验证损失: {min_val_loss:.2f}')
        # 中文标题和标签
        # ax.set_title(f'{task_name}', pad=10, fontweight='bold', fontsize=18)
        ax.set_title(f'{task_name}', pad=10, fontsize=18)
        ax.set_xlabel('训练轮数 (Epoch)', fontsize=15)
        ax.set_ylabel('损失值 (Loss)',fontsize=15)
        # ax.set_title(f'{task_name}', pad=25)  # 增加 pad 值将标题下移
        # ax.set_xlabel('训练轮数 (Epoch)', labelpad=10)  # 增加 labelpad 值将 x 轴标签右移
        # ax.set_ylabel('损失值 (Loss)', labelpad=10)  # 增加 labelpad 值将 y 轴标签上移
        ax.set_xticks(np.arange(1, 6))
        ax.grid(linestyle='--', alpha=0.5)

        # 设置图例大小
        ax.legend(loc='upper right', fontsize=13, markerscale=1.5, labelspacing=0.7)

        # 设置横纵坐标轴刻度标签的字体大小
        ax.tick_params(axis='both', which='major', labelsize=15)



    plt.tight_layout()
    plt.subplots_adjust(hspace=0.35) # 增加上下子图的间距
    plt.subplots_adjust(wspace=0.25) # 增加左右子图的间距
    plt.savefig(Path(__file__).resolve().parents[1] / 'results/metrics_summary/Loss/all_tasks_loss_comparison.png', dpi=700, bbox_inches='tight')
    plt.show()


# 调用函数生成中文图像
plot_all_tasks_loss(Path(__file__).resolve().parents[1] / 'results/metrics_summary/Loss/all_tasks_loss.json')