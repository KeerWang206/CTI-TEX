import os
import json
import numpy as np
from sklearn.cluster import DBSCAN, AgglomerativeClustering
import ipaddress

# 文件路径
script_dir = os.path.dirname(os.path.abspath(__file__))
malware_information_file = os.path.join(script_dir, "..", "Database", "malware_information.json")
cluster_output_file = os.path.join(script_dir, "..", "Database", "malware_clusters.json")


# 加载JSON数据
def load_malware_data(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"加载数据时出错: {e}")
        return None


# 计算Jaccard相似性
def jaccard_similarity(list1, list2):
    set1, set2 = set(list1), set(list2)
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    return intersection / union if union > 0 else 0


# 检查IP是否在同一子网（/24）
def ip_subnet_similarity(ip_list1, ip_list2):
    if not ip_list1 or not ip_list2:
        return 0
    score = 0
    count = 0
    for ip1 in ip_list1:
        for ip2 in ip_list2:
            try:
                net1 = ipaddress.ip_network(f"{ip1}/24", strict=False)
                net2 = ipaddress.ip_network(f"{ip2}/24", strict=False)
                if net1 == net2:
                    score += 1
                count += 1
            except ValueError:
                continue
    return score / count if count > 0 else 0


# 动态调整权重，忽略稀疏特征
def adjust_weights(data):
    weights = {
        # 'ttp': 0.5,
        # 'attacker': 0.3,
        'ttp': 0.5,
        'attacker': 0.3,
        'tool': 0.1,
        'encryption': 0.05,
        'domain': 0.025,
        'hash': 0.025,
        'file': 0.025,
        'ip': 0.025
    }
    total_samples = len(data)

    for feature in ['ip', 'hash', 'domain', 'file']:
        non_empty_count = sum(1 for malware in data.values() if malware.get(feature, []))
        if non_empty_count / total_samples < 0.1:
            weights[feature] = 0
            print(f"特征 {feature} 过于稀疏，权重设为0")

    total_weight = sum(weights.values())
    if total_weight == 0:
        weights['ttp'] = 0.6
        weights['attacker'] = 0.4
    else:
        weights = {k: v / total_weight for k, v in weights.items()}

    return weights


# 计算特征相似性矩阵
def compute_similarity_matrix(data, weights):
    malware_names = list(data.keys())
    n = len(malware_names)
    similarity_matrix = np.zeros((n, n))

    for i in range(n):
        for j in range(i + 1, n):
            name1, name2 = malware_names[i], malware_names[j]
            malware1, malware2 = data[name1], data[name2]

            ttp_sim = jaccard_similarity(malware1.get('ttp', []), malware2.get('ttp', []))
            attacker_sim = jaccard_similarity(malware1.get('Related Attacker', []),
                                              malware2.get('Related Attacker', []))
            tool_sim = jaccard_similarity(malware1.get('Tool', []), malware2.get('Tool', []))
            enc_sim = jaccard_similarity(malware1.get('Encryption Algorithm', []),
                                         malware2.get('Encryption Algorithm', []))
            domain_sim = jaccard_similarity(malware1.get('Domain', []), malware2.get('Domain', []))
            hash_sim = jaccard_similarity(malware1.get('Hash', []), malware2.get('Hash', []))
            file_sim = jaccard_similarity(malware1.get('File', []), malware2.get('File', []))
            ip_sim = ip_subnet_similarity(malware1.get('IP', []), malware2.get('IP', []))

            total_sim = (weights['ttp'] * ttp_sim +
                         weights['attacker'] * attacker_sim +
                         weights['tool'] * tool_sim +
                         weights['encryption'] * enc_sim +
                         weights['domain'] * domain_sim +
                         weights['hash'] * hash_sim +
                         weights['file'] * file_sim +
                         weights['ip'] * ip_sim)

            similarity_matrix[i, j] = total_sim
            similarity_matrix[j, i] = total_sim

    distance_matrix = 1 - similarity_matrix
    distance_matrix = (distance_matrix - distance_matrix.min()) / (
            distance_matrix.max() - distance_matrix.min() + 1e-10)
    np.fill_diagonal(distance_matrix, 0)

    print(f"距离矩阵统计：均值={distance_matrix.mean():.4f}, 标准差={distance_matrix.std():.4f}, "
          f"最小值={distance_matrix.min():.4f}, 最大值={distance_matrix.max():.4f}")

    return distance_matrix, malware_names


# 动态选择eps
def select_eps(distance_matrix):
    distances = distance_matrix[np.triu_indices_from(distance_matrix, k=1)]
    if len(distances) == 0:
        return 1.0
    return np.percentile(distances, 75)


# 执行聚类
def cluster_malware(distance_matrix, malware_names, method='dbscan', eps=None, min_samples=1):
    if method == 'dbscan':
        if eps is None:
            eps = select_eps(distance_matrix)
            print(f"动态选择的eps: {eps:.4f}")
        clustering = DBSCAN(eps=eps, min_samples=min_samples, metric='precomputed')
    else:
        clustering = AgglomerativeClustering(n_clusters=None, distance_threshold=0.7,
                                             metric='precomputed', linkage='average')

    labels = clustering.fit_predict(distance_matrix)

    clusters = {}
    for i, label in enumerate(labels):
        if label not in clusters:
            clusters[label] = []
        clusters[label].append(malware_names[i])

    return clusters


# 输出归因结果并保存到文件（按簇大小从多到少排序）
def print_attribution_results(clusters, data, output_file=None):
    output = {}

    # 按簇中恶意软件数量从多到少排序
    sorted_cluster_items = sorted(clusters.items(), key=lambda item: len(item[1]), reverse=True)

    for cluster_id, malware_list in sorted_cluster_items:
        if cluster_id == -1:
            cluster_name = "Noise"
        else:
            cluster_name = f"Cluster {cluster_id}"

        output[cluster_name] = []

        for malware in malware_list:
            output[cluster_name].append({
                "malware_name": malware
            })

    print(f"\n聚类结果已保存到 {output_file}")


# 主函数
def main():
    data = load_malware_data(malware_information_file)
    if not data:
        return

    weights = adjust_weights(data)
    print(f"调整后的权重: {weights}")

    distance_matrix, malware_names = compute_similarity_matrix(data, weights)

    print("\n=== 使用层次聚类 ===")
    clusters = cluster_malware(distance_matrix, malware_names, method='hierarchical')

    print_attribution_results(clusters, data, output_file=cluster_output_file)


if __name__ == "__main__":
    main()
