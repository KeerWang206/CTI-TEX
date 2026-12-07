from threading import Thread
import subprocess
import re
import os
import sys
import time

# 存储每个脚本获取到的新报告数量
new_report_counts = {}
website_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Website")

def run_script(script):
    try:
        # 运行脚本并设置 cwd 为 Website 目录
        result = subprocess.run(
            [sys.executable, script],
            capture_output=True,
            text=True,
            encoding='utf-8',
            cwd=website_dir
        )
        output = result.stdout
        # print(f"\n========== [{script}] 输出开始 ==========")
        # print(output.strip())
        # print(f"========== [{script}] 输出结束 ==========\n")

        # 匹配“本次爬取到的新报告个数为: X” 支持中英文冒号
        match = re.search(r'本次爬取到的新报告个数为[:：]?\s*(\d+)', output)
        if match:
            count = int(match.group(1))
            new_report_counts[script] = count
        else:
            print(f"在脚本 {script} 的输出中未找到新报告数量的信息。")

    except Exception as e:
        print(f"执行脚本 {script} 时出错: {e}\n")

def main():
    scripts = [f for f in os.listdir(website_dir) if f.endswith(".py")]

    # 启动多线程执行所有子脚本
    threads = [Thread(target=run_script, args=(script,)) for script in scripts]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print("\n所有脚本执行完毕。\n")

    # 输出各脚本结果
    total_new_reports = 0
    for script in scripts:
        count = new_report_counts.get(script, 0)
        print(f"脚本 {script} 获取到的新报告数量: {count}")
        total_new_reports += count

    print(f"\n所有爬虫脚本获取到的新报告总数: {total_new_reports}")
    print("当前时间:", time.strftime('%Y-%m-%d %H:%M:%S'))


if __name__ == "__main__":
    main()

# from threading import Thread
# import subprocess
# import re
# import json
# import sys
# import  os
# from datetime import datetime
# import time
# import shutil
#
# # 存储每个脚本获取到的新报告数量和报告信息
# new_report_counts = {}
# new_report_infos = {}
#
# def run_script(script):
#     try:
#
#         # capture_output=True会令子进程无输出
#         result = subprocess.run(["python", script], capture_output=True, text=True, encoding='utf-8')
#         output = result.stdout
#
#         """
#         # 使用 Popen 实时输出子进程
#         process = subprocess.Popen(
#             ["python", script],
#             stdout=subprocess.PIPE,
#             stderr=subprocess.PIPE,
#             text=True,
#             encoding="utf-8"
#         )
#
#         output_lines = []
#         while True:
#             line = process.stdout.readline()
#             if not line:
#                 break
#             sys.stdout.write(line)  # 直接打印子进程输出
#             sys.stdout.flush()
#             output_lines.append(line.strip())
#
#         # 确保进程执行完毕
#         process.wait()
#
#         # 处理输出，提取新报告数量
#         output = "\n".join(output_lines)
#         """
#
#         # 使用正则表达式从输出中提取新报告数量
#         match = re.search(r'本次爬取到的新报告个数为: (\d+)', output)
#         if match:
#             count = int(match.group(1))
#             new_report_counts[script] = count  # 使用脚本名称作为键来存储新报告数量
#         else:
#             print(f"在脚本 {script} 的输出中未找到新报告数量的信息。")
#
#
#     except Exception as e:
#         print(f"执行脚本 {script} 时出错: {e}\n")
#
#
# scripts = [
#     f for f in os.listdir("Website")
# ]
#
# threads = [Thread(target=run_script, args=(script,)) for script in scripts]
#
# for t in threads:
#     t.start()  # 启动所有线程
#
# for t in threads:
#     t.join()  # 等待所有线程完成
#
# print(f"所有脚本执行完毕。\n")
#
# # 输出每个脚本获取到的新报告数量
# for script in scripts:
#     print(f"脚本 {script} 获取到的新报告数量: {new_report_counts.get(script, 0)}")
#
# # 输出所有脚本获取到的新报告总数
# total_new_reports = sum(new_report_counts.values())
# print(f"所有爬虫脚本获取到的新报告总数: {total_new_reports}\n")
# print("当前时间:", time.strftime('%Y-%m-%d %H:%M:%S'))
