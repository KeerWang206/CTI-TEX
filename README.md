# **CTI-TEX**：基于 LLM参数高效微调的威胁情报智能抽取与分析系统

本仓库包含安全报告爬取、四类任务数据集生成、Llama 2 LoRA 微调与评估、报告信息抽取、归因分析和 Neo4j 导入 CSV 生成。以下命令默认在 Linux、Bash 中运行；仓库路径以 `/home/keer_unix/code/CTI-TEX` 为例。需要 NVIDIA GPU 的步骤已单独注明。

## 1. 项目结构与流程

| 目录 | 用途 | 主要产物 |
| --- | --- | --- |
| `System_Construction/Web_Crawler/` | 从安全网站采集报告 | `System_Construction/Database/reports.json` |
| `Dataset_Generation/` | 构造 TTP、主题、核心对象、实体关系数据集 | 各任务的 `*_train.json`、`*_eval.json` |
| `Lora_fine_tuning/` | 训练 LoRA 适配器并评估 | `autodl-tmp/train_result_*/` |
| `System_Construction/KG_Construction/` | 将模型输出写回报告并生成图谱 CSV | `reports.json`、Neo4j `import/*.csv` |
| `System_Construction/Attribution_Analysis/` | 汇总恶意软件信息与归因聚类 | `malware_information.json`、`malware_clusters.json` |
| `Experimental_analysis/` | 实验统计与绘图脚本 | 图表和统计结果 |

推荐顺序：**环境 → 模型 → 爬虫 → 数据集 → 微调与评估 → 信息抽取 → 归因与图谱**。

## 2. 创建环境

先安装 Conda。训练和模型推理需要可用的 NVIDIA 驱动、CUDA 环境与足够的显存、内存和磁盘空间；实际资源需求随量化配置和批量大小变化。`requirements.txt` 汇总本仓库主流程使用的 Python 包，其中训练库固定为与现有 API 相近的一组版本。先按本机 CUDA 环境安装 PyTorch，再安装其余依赖；以下以 CUDA 12.1 为例：

```bash
conda create -n cti-tex python=3.11 -y
conda activate cti-tex
cd /home/keer_unix/code/CTI-TEX
python -m pip install --upgrade pip
python -m pip install torch==2.3.1 --index-url https://download.pytorch.org/whl/cu121
python -m pip install -r requirements.txt
python -m ipykernel install --user --name cti-tex --display-name "Python (CTI-TEX)"
python -m pip check
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
```

其他 CUDA 版本请按 [PyTorch 官方安装说明](https://pytorch.org/get-started/previous-versions/) 选择相应的 PyTorch 2.3.1 wheel；`requirements.txt` 中的版本约束会保留已安装的同版本 CUDA 构建。仓库没有完整的传递依赖锁文件，安装结果仍取决于系统平台和包索引。`pip check` 只检查包依赖关系，不验证 GPU、ChromeDriver 或外部 API。

## 3. 获取 Llama 2 基础模型

在 [模型页面](https://huggingface.co/meta-llama/Llama-2-7b-hf) 用自己的 Hugging Face 账号申请并获得访问权限，再创建有读取权限的 Access Token。使用交互式登录，**不要把 token 写入 README、脚本、命令行参数或提交到 Git**。`hf auth logout` 仅在需要切换账号时使用。

```bash
conda activate cti-tex
hf auth login
hf auth whoami
cd /home/keer_unix/code/CTI-TEX/Lora_fine_tuning
hf download meta-llama/Llama-2-7b-hf \
  --local-dir autodl-tmp/llama_2_7b_hf \
  --exclude "*.bin"
```

此命令下载 `safetensors` 权重并排除旧的 `.bin` 权重。下载后检查 `autodl-tmp/llama_2_7b_hf/` 中是否有模型配置、分词器文件和全部权重分片。CLI 用法见 [Hugging Face 官方文档](https://huggingface.co/docs/huggingface_hub/guides/cli)。该目录已被 `.gitignore` 排除。

**路径注意：**微调 Notebook 的 TTP、Topic、Object 单元当前使用 `meta-llama/Llama-2-7b-hf`，ER 单元使用本地 `autodl-tmp/llama_2_7b_hf`。若希望四个任务都使用本地模型，请在对应单元把 `model_name` 改为 `autodl-tmp/llama_2_7b_hf`；评估和信息抽取脚本里的 `BASE_MODEL` / `base_model_path` 也应指向同一基础模型。

## 4. 运行爬虫

部分站点脚本使用 Selenium 和 Chrome，需先安装 Chrome/Chromium 与匹配的 ChromeDriver。多个脚本的 `Service(executable_path=...)` 目前写死为 Windows 路径 `D:\\keer-D\\chromedriver-win64\\chromedriver.exe`；在 Linux 上运行前，须把这些脚本中的路径改为本机 ChromeDriver 路径。某些中文站点脚本还读取 `MISTRAL_API_KEY` 环境变量；需要翻译功能时，可在当前 shell 中交互输入：`read -rsp 'Mistral API key: ' MISTRAL_API_KEY; echo; export MISTRAL_API_KEY`。

```bash
conda activate cti-tex
cd /home/keer_unix/code/CTI-TEX/System_Construction/Web_Crawler
python web_crawler.py
```

入口会**并发运行 `Website/` 下全部 `.py` 文件**。报告和 URL 哈希记录位于 `../Database/reports.json`、`../Database/reports_urls_hash.json`。请先备份这两个文件再重跑采集。当前入口只从子进程标准输出提取“新报告数量”，没有汇报子进程退出码或标准错误；显示 `0` 不足以证明该站点运行成功。调试单个站点时可在此目录执行，例如 `python 'Website/2. trendmicro.py'`，查看完整错误信息。

## 5. 生成数据集

### 5.1 从采集报告生成 Topic、Object 和 ER 数据

这三类数据有依赖顺序：`reports.json` → Topic `all_data.json` → Object `all_data.json` → ER `all_data_5000.json`。先在当前 shell 设置 `MISTRAL_API_KEY`；脚本会调用外部 Mistral API，可能产生费用。

```bash
conda activate cti-tex
read -rsp 'Mistral API key: ' MISTRAL_API_KEY; echo; export MISTRAL_API_KEY
cd /home/keer_unix/code/CTI-TEX/Dataset_Generation/Topic
python Topic_LLM.py
python Split_Data.py

cd ../Object
python Object_LLM.py
python Split_Data.py

cd ../ER
python ER_LLM.py
python Split_Data.py
```

`Topic_LLM.py` 从 `System_Construction/Database/reports.json` 读取采集结果；`Object_LLM.py` 只处理 Topic 标为 `yes` 的报告；`ER_LLM.py` 从 Object 数据提取实体与关系，当前默认最多抽样 5000 条。每个 `Split_Data.py` 默认按 8:2 随机拆分，输出如下：

| 任务 | 训练数据 | 评估数据 |
| --- | --- | --- |
| Topic | `Dataset_Generation/Topic/topic_data_train.json` | `Dataset_Generation/Topic/topic_data_eval.json` |
| Object | `Dataset_Generation/Object/object_data_train.json` | `Dataset_Generation/Object/object_data_eval.json` |
| ER | `Dataset_Generation/ER/er_data_5000_train.json` | `Dataset_Generation/ER/er_data_5000_eval.json` |

### 5.2 生成 TTP 数据

TTP 数据来自仓库中的 TRAM 和 MITRE ATT&CK 原始 JSON。先提取 TRAM 的四组数据，再从 MITRE ATT&CK 提取技术描述，合并成训练格式，最后拆分：

```bash
cd /home/keer_unix/code/CTI-TEX/Dataset_Generation/TTP/Data_TRAM
python Extract_Data_single.py
python Extract_Data_multi.py
python Extract_Data_attack.py
python Extract_Data_boot.py
python Merge_Data.py

cd '../Data_MITRE_ATT&CK'
python Extract_Technique.py
python Merge_Data.py

cd ..
python Merge_Data_and_Convert_Format.py
python Split_Data.py
```

MITRE 的 `Extract_Technique.py` 当前只读取 `enterprise-attack.json` 并生成 `enterprise_technique.json`；若要重新生成 Mobile 和 ICS 数据，需分别把该脚本中的输入文件与输出文件改为对应的 `mobile-attack.json` / `mobile_technique.json` 和 `ics-attack.json` / `ics_technique.json` 后运行。`Data_MITRE_ATT&CK/Data_Augmentation_Trans_RewriteLLM.py` 可在合并后、总合并前运行，用回译和 Mistral 重写描述；它会原地改写该目录的 `all_data.json`，按需使用。

最终生成 `Dataset_Generation/TTP/ttp_data_train.json` 和 `ttp_data_eval.json`。各目录的合并脚本会读取目录内所有 `.json`，包括上一次生成的 `all_data.json`；再次运行前应先备份并将旧 `all_data.json` 移出相应源目录，以免重复合并。重新生成会改写现有 JSON，请先备份。拆分脚本使用相对路径，必须从对应目录运行，且未固定随机种子。

## 6. LoRA 微调与评估

三个 Notebook 都以 `Lora_fine_tuning/` 为工作目录，且从 `autodl-tmp/` 读取数据。先把训练和评估 JSON 放到该目录：

```bash
cd /home/keer_unix/code/CTI-TEX/Lora_fine_tuning
mkdir -p autodl-tmp
cp ../Dataset_Generation/TTP/ttp_data_{train,eval}.json autodl-tmp/
cp ../Dataset_Generation/Topic/topic_data_{train,eval}.json autodl-tmp/
cp ../Dataset_Generation/Object/object_data_{train,eval}.json autodl-tmp/
cp ../Dataset_Generation/ER/er_data_5000_{train,eval}.json autodl-tmp/
jupyter notebook
```

在 Jupyter 中选择 `Python (CTI-TEX)` 内核，打开 `lora_fine-tuning.ipynb`，按需运行 TTP、Topic、Object、ER 单元。训练输出默认写到 `autodl-tmp/train_result_<任务>/`，最终适配器在其中的 `lora_llama2_final/`。Notebook 当前 ER 单元使用 **5000 样本版本**。

**运行前需修改四个训练单元的 `formatting_prompts_func`：**当前函数按单条样本处理并返回字符串，而固定的 `trl==0.8.6` 在 `Dataset.map(batched=True)` 中传入一批样本，要求返回字符串列表。四个单元均可用下面的函数替换原函数；`SFTTrainer` 会自行分词并按默认的 512 token 上限截断：

```python
def formatting_prompts_func(batch):
    texts = []
    for instruction, input_text, response in zip(
        batch["instruction"], batch["input"], batch["output"]
    ):
        prompt = (
            "Below is an instruction that describes a task, paired with an input "
            "that provides further context. Write a response that appropriately "
            "completes the request.\n\n"
            f"### Instruction:\n{instruction}\n\n"
        )
        if input_text.strip():
            prompt += f"### Input:\n{input_text}\n\n"
        texts.append(prompt + f"### Response:\n{response}\n")
    return texts
```

随后运行 `epochs_evaluation.ipynb` 查看各轮 checkpoint，再运行 `final_model_evaluation.ipynb` 评估最终适配器。**两份评估 Notebook 的 ER 单元当前并不一致**：前者默认读取 `er_data_1800_eval.json` 和 `train_result_er_1800`，后者读取 `train_result_er_5000`。若按上面的 5000 版本训练，请先将 `epochs_evaluation.ipynb` 的 ER 数据和模型路径统一改为 5000 版本。其他任务的评估数据也需要与训练任务对应。

## 7. 抽取报告信息与构建图谱数据

`database_basic_information_extraction.py` 默认从**当前工作目录**读取 `autodl-tmp/reports.json` 和四个适配器。因此先在 `Lora_fine_tuning/` 下复制报告，再从该目录调用脚本；检查脚本顶部主程序里的模型路径，尤其是默认仍指向 `train_result_er_1800` 的 ER 路径，应与实际训练结果统一。

```bash
cd /home/keer_unix/code/CTI-TEX/Lora_fine_tuning
cp ../System_Construction/Database/reports.json autodl-tmp/reports.json
python ../System_Construction/KG_Construction/database_basic_information_extraction.py
```

该脚本会更新 `autodl-tmp/reports.json`。确认结果后，可备份并复制回数据库目录：

```bash
cp ../System_Construction/Database/reports.json ../System_Construction/Database/reports.before-extraction.json
cp autodl-tmp/reports.json ../System_Construction/Database/reports.json
```

后续脚本均从 `System_Construction/Database/reports.json` 读取：

```bash
cd /home/keer_unix/code/CTI-TEX
python System_Construction/KG_Construction/database_other_information_extraction.py
python System_Construction/Attribution_Analysis/malware_information_integration.py
python System_Construction/Attribution_Analysis/Attribution.py
python System_Construction/KG_Construction/generate_neo4j_import_csv.py
```

最后一条命令把实体和关系列表写到 `System_Construction/KG_Construction/neo4j/neo4j-community-2025.03.0/import/`。仓库内附带的 Neo4j 目录包含 Windows 启动脚本；Linux 用户需另行安装 Neo4j，再根据生成的 CSV 表头、节点类型和关系类型编写导入命令。生成 CSV 并不等于已经创建或启动图数据库。

## 8. 常见问题

- **模型返回 401/403：**确认账号已获得模型访问权，并执行 `hf auth whoami` 检查当前登录账号。
- **找不到训练 JSON 或适配器：**确认 Notebook 工作目录是 `Lora_fine_tuning/`，并检查 `autodl-tmp/` 下的文件名与 Notebook 常量一致。
- **爬虫显示 0 篇：**单独运行对应 `Website/` 脚本查看异常；优先检查 ChromeDriver 路径、目标站点结构和网络连接。
- **CUDA 或 `bitsandbytes` 报错：**检查 GPU、驱动、PyTorch CUDA 构建以及量化依赖；CPU 环境无法直接照搬当前 Notebook 的量化训练配置。

## 凭证提示

Hugging Face 和 Mistral 凭证只应通过交互登录或环境变量提供。若凭证曾粘贴到聊天、文档或终端共享记录中，应在对应平台撤销并重新生成。
