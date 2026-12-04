import json
import os
from collections import Counter
from datetime import datetime, timedelta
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


def count_malware_frequency(data_list):
    # 用于存储不同年份勒索软件出现次数的字典
    malware_frequency_by_year = {
        2024: Counter(), 2023: Counter(), 2022: Counter(), 2021: Counter()
    }
    # 用于存储近半年勒索软件出现次数的计数器
    malware_frequency_half_year = Counter()

    # 获取当前日期
    current_date = datetime.now()
    # 计算半年前的日期
    half_year_ago = current_date - timedelta(days=182)

    skip_list = ["medusa actors", "backconnect", "medusa developers", "medusa iabs"]  # 定义要跳过的列表

    for data in data_list:
        # 过滤出包含 entities_and_relationships_new 的条目
        if 'entities_and_relationships_new' not in data:
            continue
        # 提取报告日期并转换为datetime格式
        date_str = data.get('date', '')
        if date_str:
            try:
                report_date = datetime.strptime(date_str, '%B %d, %Y')
                malware = data.get('core_object', '')
                if malware:
                    malware = malware.lower()  # 转换为小写
                    if malware in skip_list:  # 判断是否在跳过列表中
                        continue
                    if report_date >= half_year_ago:
                        malware_frequency_half_year[malware] += 1
                    if report_date.year in malware_frequency_by_year:
                        malware_frequency_by_year[report_date.year][malware] += 1

                entities = data.get('entities_and_relationships_new', {}).get('entities', [])
                relationships = data.get('entities_and_relationships_new', {}).get('relationships', [])
                for entity in entities:
                    entity_type = entity.get('type')
                    entity_name = entity.get('entity')
                    if entity_type in ['Malware', 'Attacker']:
                        entity_name = entity_name.lower()  # 转换为小写
                        if entity_name in skip_list:  # 判断是否在跳过列表中
                            continue
                        # 统计在关系中涉及的次数
                        relationship_count = 0
                        for relationship in relationships:
                            source = relationship.get('source', '').lower()
                            target = relationship.get('target', '').lower()
                            if entity_name in [source, target]:
                                relationship_count += 1

                        if report_date >= half_year_ago:
                            malware_frequency_half_year[entity_name] += (1 + relationship_count)
                        if report_date.year in malware_frequency_by_year:
                            malware_frequency_by_year[report_date.year][entity_name] += (1 + relationship_count)

            except ValueError:
                continue

    # 对近半年的Counter结果进行排序
    sorted_half_year = dict(malware_frequency_half_year.most_common())
    # 对各年份的Counter结果进行排序
    sorted_by_year = {
        str(year): dict(counter.most_common())
        for year, counter in malware_frequency_by_year.items()
    }

    result = {
        "recent_half_year": sorted_half_year,
        **sorted_by_year
    }
    return result


def filter_top_20_and_others(data):
    sorted_data = sorted(data.items(), key=lambda item: item[1], reverse=True)
    top_20 = sorted_data[:7]
    others_sum = min(sum([count for _, count in sorted_data[-7:]]), sum([count for _, count in sorted_data[7:]]))
    new_data = dict(top_20)
    if others_sum > 0:
        new_data['其他'] = others_sum
    sorted_final = sorted(new_data.items(), key=lambda item: item[1], reverse=True)
    return dict(sorted_final)


def generate_rose_chart(data, title, output_file_path):
    data = filter_top_20_and_others(data)
    labels = list(data.keys())
    frequencies = list(data.values())
    num_categories = len(labels)

    # 处理标签，去掉后缀 "ransomware"
    new_labels = []
    for label in labels:
        if label.endswith("ransomware"):
            new_labels.append(label[:-len("ransomware")].strip())
        else:
            new_labels.append(label)
    labels = new_labels

    # 归一化：将频率除以总和，转换为百分比
    total = sum(frequencies)
    frequencies = [f / total * 100 for f in frequencies]  # 转换为百分比值

    # 每个扇形的角度
    angles = np.linspace(0, 2 * np.pi, num_categories, endpoint=False).tolist()
    angles += angles[:1]  # 闭合图形

    # 自定义颜色
    colors = ['#2166ACFF', '#4393C3FF', '#92C5DEFF', '#D1E5F0FF',
              '#FDDBC7FF', '#F4A582FF', '#D6604DFF', '#B2182BFF']
    colors = [colors[i % len(colors)] for i in range(num_categories)]

    # 创建极坐标图
    fig, ax = plt.subplots(figsize=(8.5, 8), subplot_kw={'projection': 'polar'})

    # 绘制扇形
    for i in range(num_categories):
        ax.bar(angles[i], frequencies[i], width=(2 * np.pi / num_categories), bottom=0,
               color=colors[i], edgecolor='k')

    # 设置角度偏移和方向
    ax.set_theta_offset(np.pi / 2)  # 调整起始角度
    ax.set_theta_direction(-1)  # 逆时针

    # 设置 x 轴刻度和标签
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels)

    # 调整布局
    fig.subplots_adjust(top=0.85)

    # 设置 x 轴标签字体
    font = {'family': 'Microsoft YaHei', 'size': 18}
    ax.set_xticklabels(labels, **font)

    # 调整标签位置
    ax.set_rlabel_position(0)  # 设置径向标签位置
    ax.tick_params(axis='x', pad=27)  # rotation=30
    ax.tick_params(axis='y', colors='white', labelsize=14)  # 径向轴数值设为白色

    # 格式化纵轴为百分比
    def percentage_formatter(x, pos):
        return f'{x:.0f}%'  # 直接显示百分比值，无需额外乘100
    ax.yaxis.set_major_formatter(FuncFormatter(percentage_formatter))

    # 保存图像
    # plt.savefig(output_file_path, dpi=300)
    plt.show()


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    reports_file = os.path.join(script_dir, "..", "..", "System_Construction", "Database", "reports.json")
    output_dir = os.path.join(script_dir, "..", "..", "System_vue_electron", "gd", "vite-project", "public")

    try:
        data_list = load_json_file(reports_file)
        if data_list is None:
            print("无法加载数据文件")
            return

        # 各时间段内影响力最大的勒索软件
        frequency = count_malware_frequency(data_list)
        generate_rose_chart(frequency["recent_half_year"], "近半年勒索软件影响力分布玫瑰图", os.path.join(script_dir, "rose_chart", "rose_chart_hy.png"))
        years = ["2024", "2023", "2022", "2021"]
        for year in years:
            generate_rose_chart(frequency[year], f"{year}年度勒索软件影响力分布玫瑰图", os.path.join(script_dir, "rose_chart", f"rose_chart_{year}.png"))

        print("所有图表已成功生成并保存")

    except Exception as e:
        print(f"发生错误: {str(e)}")


if __name__ == "__main__":
    main()