# TTPDrill 

https://github.com/KaiLiu-Leo/TTPDrill-0.5



https://github.com/allenai/allennlp-models

https://docs.allennlp.org/models/main/



【开启了一个服务器，不知道怎么关】

这是一个名为 TTPDrill 的项目，主要用于从网络威胁情报(CTI)中自动提取和分析攻击模式(TTPs)。其运行方式：

主要功能：

- 这是一个自动化分析网络威胁情报的工具

- 使用自然语言处理(NLP)和信息检索(IR)技术

- 基于语义关系而非语法关系来提取威胁行为

核心组件：

- srl_model/ 和 coref_model/：包含语义角色标注和共指消解模型

- stanford-corenlp-4.5.9.jar：Stanford CoreNLP 工具包

- AllenNLP.py：主要的 NLP 处理模块

- ontology/：包含领域本体

- server_main.py：主服务器程序

运行流程：

- 首先需要启动 Stanford CoreNLP 服务器（通过 StanfordServer.py）

- 主程序通过 server_main.py 运行

- 使用 AllenNLP 进行文本处理

- 通过本体分析（ontology_reader.py）进行语义理解

- 使用关系挖掘（relation_miner.py）提取威胁行为

依赖要求：

- Python 3

- Stanford CoreNLP

- BERT-base SRL 模型

- 共指消解模型

1. 数据处理流程：

- 文本预处理（preProcessTool.py）

- 语义角色标注（SRL）

- 共指消解

- 本体映射（mapModule.py）

- 威胁行为提取（ttp_sense_making.py）

要运行这个系统，您需要：

1. 确保安装了所有依赖

1. 解压 srl_model.tar.gz 和 coref_model.tar.gz

1. 启动 Stanford CoreNLP 服务器

1. 运行 server_main.py

这个系统的主要目的是从文本中自动识别和提取网络攻击的模式和行为，这对于网络安全分析和威胁情报处理非常有价值。



**查找这两个模型文件（`srl_model.tar.gz` 和 `coref_model.tar.gz`）在代码中的使用位置**。


根据代码分析，这两个模型文件的使用情况如下：

1. **模型文件位置**：

   - `srl_model.tar.gz` 对应 `bert-base-srl-2019.06.17.tar.gz`
   - `coref_model.tar.gz` 对应 `coref-model-2018.02.05.tar.gz`

2. **模型加载位置**：
   在 `configuration.py` 文件中：

   ```python
   AllenNLP_PATH = 'resources/bert-base-srl-2019.06.17.tar.gz'
   model_AllenNLP_SRL = Predictor.from_path(AllenNLP_PATH)
   
   AllenNLP_COREF_PATH = 'resources/coref-model-2018.02.05.tar.gz'
   model_AllenNLP_Coref = Predictor.from_path(AllenNLP_COREF_PATH)
   ```

3. **模型用途**：

   - SRL模型（`bert-base-srl-2019.06.17.tar.gz`）：
     - 用于语义角色标注（Semantic Role Labeling）
     - 在 `AllenNLP.py` 中被用于分析句子中的动词和其相关参数
     - 主要用于提取句子中的动作和对象关系

   - 共指消解模型（`coref-model-2018.02.05.tar.gz`）：
     - 用于处理文本中的指代关系
     - 在 `coreference.py` 中被使用
     - 主要用于解决文本中的代词指代问题

4. **模型使用流程**：

   1. 首先在 `configuration.py` 中加载这两个模型
   2. 模型被传递给 `preProcessTool.py` 进行预处理
   3. 在 `AllenNLP.py` 中使用 SRL 模型进行语义分析
   4. 在 `coreference.py` 中使用共指消解模型处理指代关系

5. **注意事项**：

   - 这两个模型文件需要解压到 `resources` 目录下
   - 模型文件路径在 `configuration.py` 中配置
   - 系统启动时会自动加载这些模型

这些模型是整个系统的核心组件，用于处理文本的语义分析和指代关系，是提取网络威胁行为模式的重要工具。

