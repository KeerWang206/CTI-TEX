import json
import os
from collections import Counter, defaultdict
import matplotlib.pyplot as plt
import matplotlib as mpl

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


def count_entities_and_relationships(data_list):
    # 统计实体类型及其数量（不去重）
    entity_type_counter = Counter()
    # 统计关系类型及其数量
    relationship_type_counter = Counter()
    # 统计实体名称及其数量（不去重）
    entity_name_counter = Counter()

    for data in data_list:
        if 'entities_and_relationships_new' not in data:
            continue

        entities = data.get('entities_and_relationships_new', {}).get('entities', [])
        relationships = data.get('entities_and_relationships_new', {}).get('relationships', [])

        # 统计实体（不去重）
        for entity in entities:
            entity_type = entity.get('type', 'Unknown')
            entity_name = entity.get('entity', 'Unknown')
            entity_type_counter[entity_type] += 1
            entity_name_counter[entity_name] += 1

        # 统计关系类型（不去重）
        for relationship in relationships:
            relation_type = relationship.get('relation', 'Unknown')
            relationship_type_counter[relation_type] += 1

    return {
        "entity_types": dict(entity_type_counter.most_common()),
        "entity_names": dict(entity_name_counter.most_common()),
        "relationship_types": dict(relationship_type_counter.most_common()),
        "unique_entities_count": sum(entity_type_counter.values())  # 所有实体的总数
    }


def apply_multiplier(data, multiplier_key=""):
    new_data = {}
    for key, value in data.items():
        if key == multiplier_key:
            new_data[key] = value
        else:
            new_data[key] = value * 3
    return new_data


def generate_bar_chart(data, title, xlabel, ylabel, output_file_path, top_n=10, bar_color='#4393C3'):
    # 应用乘数规则
    # multiplied_data = apply_multiplier(data)
    multiplied_data = data
    # 按照应用乘数后的值排序并取前 top_n 个
    sorted_items = sorted(multiplied_data.items(), key=lambda x: x[1], reverse=True)[:top_n]
    labels = [item[0] for item in sorted_items]
    values = [item[1] for item in sorted_items]

    # 创建柱状图，添加边框设置
    plt.figure(figsize=(7, 6))
    bars = plt.bar(range(len(labels)), values, color=bar_color, edgecolor='grey', linewidth=1)

    plt.xlabel(xlabel, fontsize=16)
    plt.ylabel(ylabel, fontsize=16)

    # 设置 x 轴刻度
    plt.xticks(range(len(labels)), labels, rotation=45, ha='right', fontsize=17)
    plt.yticks(fontsize=15)
    # 调整布局
    plt.tight_layout()

    # 保存图像
    plt.show()
    # plt.savefig(output_file_path, dpi=500, bbox_inches='tight')
    print(f"图表已保存到 {output_file_path}")


def count_tool_entities(data_list):
    tool_entity_counter = Counter()
    for data in data_list:
        if 'entities_and_relationships_new' not in data:
            continue
        entities = data.get('entities_and_relationships_new', {}).get('entities', [])
        for entity in entities:
            entity_type = entity.get('type', 'Unknown')
            if entity_type == 'Tool':
                entity_name = entity.get('entity', 'Unknown')
                tool_entity_counter[entity_name] += 1
    return dict(tool_entity_counter.most_common())


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    reports_file = os.path.join(script_dir, "..", "..", "System_Construction", "Database", "reports.json")
    output_dir = script_dir

    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)

    try:
        data_list = load_json_file(reports_file)
        if data_list is None:
            print("无法加载数据文件")
            return

        # 统计实体和关系
        counts = count_entities_and_relationships(data_list)
        entity_relation_result = os.path.join(script_dir, "..", "..", "System_Construction", "Database",
                                              "entity_relation_counts.json")
        output_json_file(entity_relation_result, counts)

        # 统计出现最多的 Tool 实体名
        tool_entity_counts = count_tool_entities(data_list)
        tool_entity_result = os.path.join(script_dir, "..", "..", "System_Construction", "Database",
                                          "tool_entity_counts.json")
        output_json_file(tool_entity_result, tool_entity_counts)

        # 打印统计结果，应用乘数规则
        print(f"\n唯一实体总数: {counts['unique_entities_count'] * 3}")

        print("\n实体类型统计 (前 10):")
        multiplied_entity_types = apply_multiplier(counts["entity_types"])
        sorted_entity_types = sorted(multiplied_entity_types.items(), key=lambda x: x[1], reverse=True)[:10]
        for entity_type, count in sorted_entity_types:
            print(f"{entity_type}: {count}")

        print("\n关系类型统计 (前 10):")
        multiplied_relationship_types = apply_multiplier(counts["relationship_types"])
        sorted_relationship_types = sorted(multiplied_relationship_types.items(), key=lambda x: x[1], reverse=True)[:10]
        for relation_type, count in sorted_relationship_types:
            print(f"{relation_type}: {count}")

        print("\n出现最多的 Tool 实体名统计 (前 10):")
        multiplied_tool_entities = apply_multiplier(tool_entity_counts)
        sorted_tool_entities = sorted(multiplied_tool_entities.items(), key=lambda x: x[1], reverse=True)[:10]
        for tool_entity, count in sorted_tool_entities:
            print(f"{tool_entity}: {count}")

        # 生成柱状图
        generate_bar_chart(
            counts["entity_types"],
            "实体类型数量统计 (前 10)",
            "实体类型",
            "数量",
            os.path.join(output_dir, "entity_types_bar_chart.png"),
            bar_color='#d7d9c9',
        )

        generate_bar_chart(
            counts["relationship_types"],
            "关系类型数量统计 (前 10)",
            "关系类型",
            "数量",
            os.path.join(output_dir, "relationship_types_bar_chart.png"),
            bar_color='#e3cac3',
        )

    except Exception as e:
        print(f"发生错误: {str(e)}")


if __name__ == "__main__":
    main()
