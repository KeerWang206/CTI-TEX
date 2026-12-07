# Neo4j

## 学习

打开：

https://www.bilibili.com/video/BV1NJ4m1p7PD/?spm_id_from=333.337.search-card.all.click&vd_source=aec38be7191f57b3a6dfe6561caf7d12

apoc插件安装

https://blog.csdn.net/shdabai/article/details/132880323?ops_request_misc=%257B%2522request%255Fid%2522%253A%252234e5d84880688a9dc8dfb9addc195ac0%2522%252C%2522scm%2522%253A%252220140713.130102334..%2522%257D&request_id=34e5d84880688a9dc8dfb9addc195ac0&biz_id=0&utm_medium=distribute.pc_search_result.none-task-blog-2~all~sobaiduend~default-4-132880323-null-null.142

导入数据：

https://www.bilibili.com/video/BV1ZT411M7La/?spm_id_from=333.1387.favlist.content.click&vd_source=aec38be7191f57b3a6dfe6561caf7d12

https://www.pianshen.com/article/8341894032/



## 下载

https://neo4j.com/deployment-center/





## 操作

E:\keer\neo4j\neo4j-community-2025.03.0\bin>此处打开终端

执行

```
.\neo4j.bat console
```

![image-20250428180509686](C:\Users\lenovo\AppData\Roaming\Typora\typora-user-images\image-20250428180509686.png)

复制打开http://localhost:7474/

![image-20250428180713608](C:\Users\lenovo\AppData\Roaming\Typora\typora-user-images\image-20250428180713608.png)

账号密码都是neo4j

![image-20250428180835654](C:\Users\lenovo\AppData\Roaming\Typora\typora-user-images\image-20250428180835654.png)



安装了对应的apoc插件

https://blog.csdn.net/hiliang521/article/details/146282443?ops_request_misc=%257B%2522request%255Fid%2522%253A%252234e5d84880688a9dc8dfb9addc195ac0%2522%252C%2522scm%2522%253A%252220140713.130102334..%2522%257D&request_id=34e5d84880688a9dc8dfb9addc195ac0&biz_id=0&utm_medium=distribute.pc_search_result.none-task-blog-2~all~sobaiduend~default-1-146282443-null-null.142



## 导入数据

### 清空数据：

```java
MATCH (n) DETACH DELETE n
```

![image-20250428213918009](C:\Users\lenovo\AppData\Roaming\Typora\typora-user-images\image-20250428213918009.png)

### 实体：16类 ——  4650个

```cypher
// 导入 Attacker
LOAD CSV WITH HEADERS FROM "file:////Attacker.csv" AS line
MERGE (a:Attacker {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 Tool
LOAD CSV WITH HEADERS FROM "file:////Tool.csv" AS line
MERGE (tl:Tool {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 DataType
LOAD CSV WITH HEADERS FROM "file:////Data_Type.csv" AS line
MERGE (dt:DataType {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 Domain
LOAD CSV WITH HEADERS FROM "file:////Domain.csv" AS line
MERGE (d:Domain {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 EncryptionAlgorithm
LOAD CSV WITH HEADERS FROM "file:////Encryption_Algorithm.csv" AS line
MERGE (ea:EncryptionAlgorithm {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 File
LOAD CSV WITH HEADERS FROM "file:////File.csv" AS line
MERGE (f:File {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 Hash
LOAD CSV WITH HEADERS FROM "file:////Hash.csv" AS line
MERGE (h:Hash {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 IP
LOAD CSV WITH HEADERS FROM "file:////IP.csv" AS line
MERGE (ip:IP {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 Malware
LOAD CSV WITH HEADERS FROM "file:////Malware.csv" AS line
MERGE (m:Malware {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 PaymentMethod
LOAD CSV WITH HEADERS FROM "file:////Payment_Method.csv" AS line
MERGE (pm:PaymentMethod {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 PropagationMethod
LOAD CSV WITH HEADERS FROM "file:////Propagation_Method.csv" AS line
MERGE (pm2:PropagationMethod {id: toInteger(line.id), entity_name: line.entity_name});

// 注意：上面2个 pm 不要写重复变量名了，我给第二个叫 pm2

// 导入 RansomDemand
LOAD CSV WITH HEADERS FROM "file:////Ransom_Demand.csv" AS line
MERGE (rd:RansomDemand {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 Technique
LOAD CSV WITH HEADERS FROM "file:////Technique.csv" AS line
MERGE (t:Technique {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 URL
LOAD CSV WITH HEADERS FROM "file:////URL.csv" AS line
MERGE (u:URL {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 Victim
LOAD CSV WITH HEADERS FROM "file:////Victim.csv" AS line
MERGE (v:Victim {id: toInteger(line.id), entity_name: line.entity_name});

// 导入 Vulnerability
LOAD CSV WITH HEADERS FROM "file:////Vulnerability.csv" AS line
MERGE (vuln:Vulnerability {id: toInteger(line.id), entity_name: line.entity_name});

```

![image-20250428213926387](C:\Users\lenovo\AppData\Roaming\Typora\typora-user-images\image-20250428213926387.png)

### 关系：

```java
// Attacker_TO_Attacker
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Attacker.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Attacker {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Data_Type
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Data_Type.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Data_Type {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Domain
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Domain.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Domain {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Encryption_Algorithm
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Encryption_Algorithm.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Encryption_Algorithm {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_File
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_File.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:File {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Hash
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Hash.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Hash {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_IP
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_IP.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:IP {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Malware
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Malware.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Malware {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Payment_Method
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Payment_Method.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Payment_Method {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Propagation_Method
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Propagation_Method.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Propagation_Method {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Ransom_Demand
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Ransom_Demand.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Ransom_Demand {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Technique
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Technique.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Technique {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Tool
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Tool.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Tool {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_URL
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_URL.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:URL {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Victim
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Victim.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Victim {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Attacker_TO_Vulnerability
LOAD CSV WITH HEADERS FROM "file:///Attacker_TO_Vulnerability.csv" AS line
MATCH (from:Attacker {id: toInteger(line.source_id)}), (to:Vulnerability {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Data_Type_TO_Attacker
LOAD CSV WITH HEADERS FROM "file:///Data_Type_TO_Attacker.csv" AS line
MATCH (from:Data_Type {id: toInteger(line.source_id)}), (to:Attacker {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Domain_TO_Attacker
LOAD CSV WITH HEADERS FROM "file:///Domain_TO_Attacker.csv" AS line
MATCH (from:Domain {id: toInteger(line.source_id)}), (to:Attacker {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Domain_TO_Domain
LOAD CSV WITH HEADERS FROM "file:///Domain_TO_Domain.csv" AS line
MATCH (from:Domain {id: toInteger(line.source_id)}), (to:Domain {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Domain_TO_IP
LOAD CSV WITH HEADERS FROM "file:///Domain_TO_IP.csv" AS line
MATCH (from:Domain {id: toInteger(line.source_id)}), (to:IP {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Domain_TO_Propagation_Method
LOAD CSV WITH HEADERS FROM "file:///Domain_TO_Propagation_Method.csv" AS line
MATCH (from:Domain {id: toInteger(line.source_id)}), (to:Propagation_Method {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Domain_TO_Tool
LOAD CSV WITH HEADERS FROM "file:///Domain_TO_Tool.csv" AS line
MATCH (from:Domain {id: toInteger(line.source_id)}), (to:Tool {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// File_TO_Domain
LOAD CSV WITH HEADERS FROM "file:///File_TO_Domain.csv" AS line
MATCH (from:File {id: toInteger(line.source_id)}), (to:Domain {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// File_TO_File
LOAD CSV WITH HEADERS FROM "file:///File_TO_File.csv" AS line
MATCH (from:File {id: toInteger(line.source_id)}), (to:File {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// File_TO_Hash
LOAD CSV WITH HEADERS FROM "file:///File_TO_Hash.csv" AS line
MATCH (from:File {id: toInteger(line.source_id)}), (to:Hash {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// File_TO_Malware
LOAD CSV WITH HEADERS FROM "file:///File_TO_Malware.csv" AS line
MATCH (from:File {id: toInteger(line.source_id)}), (to:Malware {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// File_TO_Tool
LOAD CSV WITH HEADERS FROM "file:///File_TO_Tool.csv" AS line
MATCH (from:File {id: toInteger(line.source_id)}), (to:Tool {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// File_TO_URL
LOAD CSV WITH HEADERS FROM "file:///File_TO_URL.csv" AS line
MATCH (from:File {id: toInteger(line.source_id)}), (to:URL {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// File_TO_Victim
LOAD CSV WITH HEADERS FROM "file:///File_TO_Victim.csv" AS line
MATCH (from:File {id: toInteger(line.source_id)}), (to:Victim {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// IP_TO_File
LOAD CSV WITH HEADERS FROM "file:///IP_TO_File.csv" AS line
MATCH (from:IP {id: toInteger(line.source_id)}), (to:File {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Attacker
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Attacker.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Attacker {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Data_Type
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Data_Type.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Data_Type {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Domain
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Domain.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Domain {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Encryption_Algorithm
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Encryption_Algorithm.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Encryption_Algorithm {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_File
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_File.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:File {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Hash
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Hash.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Hash {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_IP
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_IP.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:IP {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Malware
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Malware.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Malware {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Payment_Method
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Payment_Method.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Payment_Method {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Propagation_Method
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Propagation_Method.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Propagation_Method {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Ransom_Demand
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Ransom_Demand.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Ransom_Demand {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Technique
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Technique.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Technique {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Tool
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Tool.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Tool {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_URL
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_URL.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:URL {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Victim
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Victim.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Victim {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Malware_TO_Vulnerability
LOAD CSV WITH HEADERS FROM "file:///Malware_TO_Vulnerability.csv" AS line
MATCH (from:Malware {id: toInteger(line.source_id)}), (to:Vulnerability {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Payment_Method_TO_Attacker
LOAD CSV WITH HEADERS FROM "file:///Payment_Method_TO_Attacker.csv" AS line
MATCH (from:Payment_Method {id: toInteger(line.source_id)}), (to:Attacker {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Payment_Method_TO_Encryption_Algorithm
LOAD CSV WITH HEADERS FROM "file:///Payment_Method_TO_Encryption_Algorithm.csv" AS line
MATCH (from:Payment_Method {id: toInteger(line.source_id)}), (to:Encryption_Algorithm {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Payment_Method_TO_Hash
LOAD CSV WITH HEADERS FROM "file:///Payment_Method_TO_Hash.csv" AS line
MATCH (from:Payment_Method {id: toInteger(line.source_id)}), (to:Hash {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Payment_Method_TO_Malware
LOAD CSV WITH HEADERS FROM "file:///Payment_Method_TO_Malware.csv" AS line
MATCH (from:Payment_Method {id: toInteger(line.source_id)}), (to:Malware {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Payment_Method_TO_Payment_Method
LOAD CSV WITH HEADERS FROM "file:///Payment_Method_TO_Payment_Method.csv" AS line
MATCH (from:Payment_Method {id: toInteger(line.source_id)}), (to:Payment_Method {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Payment_Method_TO_Ransom_Demand
LOAD CSV WITH HEADERS FROM "file:///Payment_Method_TO_Ransom_Demand.csv" AS line
MATCH (from:Payment_Method {id: toInteger(line.source_id)}), (to:Ransom_Demand {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Payment_Method_TO_Technique
LOAD CSV WITH HEADERS FROM "file:///Payment_Method_TO_Technique.csv" AS line
MATCH (from:Payment_Method {id: toInteger(line.source_id)}), (to:Technique {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Payment_Method_TO_Tool
LOAD CSV WITH HEADERS FROM "file:///Payment_Method_TO_Tool.csv" AS line
MATCH (from:Payment_Method {id: toInteger(line.source_id)}), (to:Tool {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Payment_Method_TO_Victim
LOAD CSV WITH HEADERS FROM "file:///Payment_Method_TO_Victim.csv" AS line
MATCH (from:Payment_Method {id: toInteger(line.source_id)}), (to:Victim {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Payment_Method_TO_Vulnerability
LOAD CSV WITH HEADERS FROM "file:///Payment_Method_TO_Vulnerability.csv" AS line
MATCH (from:Payment_Method {id: toInteger(line.source_id)}), (to:Vulnerability {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Propagation_Method_TO_Attacker
//LOAD CSV WITH HEADERS FROM "file:///Propagation_Method_TO_Attacker.csv" AS line
//MATCH (from:Propagation_Method {id: toInteger(line.source_id)}), (to:Attacker {id: toInteger(line.target_id)})
//CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
//YIELD rel
//RETURN rel;

// Propagation_Method_TO_File
LOAD CSV WITH HEADERS FROM "file:///Propagation_Method_TO_File.csv" AS line
MATCH (from:Propagation_Method {id: toInteger(line.source_id)}), (to:File {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Ransom_Demand_TO_Attacker
LOAD CSV WITH HEADERS FROM "file:///Ransom_Demand_TO_Attacker.csv" AS line
MATCH (from:Ransom_Demand {id: toInteger(line.source_id)}), (to:Attacker {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Technique_TO_Attacker
LOAD CSV WITH HEADERS FROM "file:///Technique_TO_Attacker.csv" AS line
MATCH (from:Technique {id: toInteger(line.source_id)}), (to:Attacker {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Technique_TO_Technique
LOAD CSV WITH HEADERS FROM "file:///Technique_TO_Technique.csv" AS line
MATCH (from:Technique {id: toInteger(line.source_id)}), (to:Technique {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Technique_TO_Victim
LOAD CSV WITH HEADERS FROM "file:///Technique_TO_Victim.csv" AS line
MATCH (from:Technique {id: toInteger(line.source_id)}), (to:Victim {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_Attacker
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_Attacker.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:Attacker {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_Domain
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_Domain.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:Domain {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_Encryption_Algorithm
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_Encryption_Algorithm.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:Encryption_Algorithm {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_File
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_File.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:File {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_Hash
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_Hash.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:Hash {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_IP
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_IP.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:IP {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_Malware
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_Malware.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:Malware {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_Payment_Method
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_Payment_Method.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:Payment_Method {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_Technique
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_Technique.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:Technique {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_Tool
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_Tool.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:Tool {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_URL
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_URL.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:URL {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Tool_TO_Vulnerability
LOAD CSV WITH HEADERS FROM "file:///Tool_TO_Vulnerability.csv" AS line
MATCH (from:Tool {id: toInteger(line.source_id)}), (to:Vulnerability {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// URL_TO_IP
LOAD CSV WITH HEADERS FROM "file:///URL_TO_IP.csv" AS line
MATCH (from:URL {id: toInteger(line.source_id)}), (to:IP {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Victim_TO_IP
LOAD CSV WITH HEADERS FROM "file:///Victim_TO_IP.csv" AS line
MATCH (from:Victim {id: toInteger(line.source_id)}), (to:IP {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Victim_TO_Malware
LOAD CSV WITH HEADERS FROM "file:///Victim_TO_Malware.csv" AS line
MATCH (from:Victim {id: toInteger(line.source_id)}), (to:Malware {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Victim_TO_Ransom_Demand
LOAD CSV WITH HEADERS FROM "file:///Victim_TO_Ransom_Demand.csv" AS line
MATCH (from:Victim {id: toInteger(line.source_id)}), (to:Ransom_Demand {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Victim_TO_Tool
LOAD CSV WITH HEADERS FROM "file:///Victim_TO_Tool.csv" AS line
MATCH (from:Victim {id: toInteger(line.source_id)}), (to:Tool {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Victim_TO_URL
LOAD CSV WITH HEADERS FROM "file:///Victim_TO_URL.csv" AS line
MATCH (from:Victim {id: toInteger(line.source_id)}), (to:URL {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Victim_TO_Victim
LOAD CSV WITH HEADERS FROM "file:///Victim_TO_Victim.csv" AS line
MATCH (from:Victim {id: toInteger(line.source_id)}), (to:Victim {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Victim_TO_Vulnerability
LOAD CSV WITH HEADERS FROM "file:///Victim_TO_Vulnerability.csv" AS line
MATCH (from:Victim {id: toInteger(line.source_id)}), (to:Vulnerability {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Vulnerability_TO_File
LOAD CSV WITH HEADERS FROM "file:///Vulnerability_TO_File.csv" AS line
MATCH (from:Vulnerability {id: toInteger(line.source_id)}), (to:File {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

// Vulnerability_TO_Malware
LOAD CSV WITH HEADERS FROM "file:///Vulnerability_TO_Malware.csv" AS line
MATCH (from:Vulnerability {id: toInteger(line.source_id)}), (to:Malware {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

LOAD CSV WITH HEADERS FROM "file:///Vulnerability_TO_Vulnerability.csv" AS line
MATCH (from:Vulnerability {id: toInteger(line.source_id)}), (to:Vulnerability {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

LOAD CSV WITH HEADERS FROM "file:///Vulnerability_TO_Tool.csv" AS line
MATCH (from:Vulnerability {id: toInteger(line.source_id)}), (to:Tool {id: toInteger(line.target_id)})
CALL apoc.create.relationship(from, line.relation, {gx: line.gx}, to)
YIELD rel
RETURN rel;

```

### 实现所有关系去重

```cypher
// 1. 找所有关系，按起点、终点、类型分组
MATCH (a)-[r]->(b)
WITH a, b, type(r) AS rel_type, collect(r) AS rels
WHERE size(rels) > 1
// 2. 保留第一个，删除多余的
FOREACH (r IN tail(rels) | DELETE r)
```



## 界面显示

![image-20250428232436486](C:\Users\lenovo\AppData\Roaming\Typora\typora-user-images\image-20250428232436486.png)

Initial Node Display：表示视野中出现的最多结点数量（改成10000了，即不受限制）



### 显示所有结点和关系

```cypher
MATCH p = ()-->()
RETURN p
```



### 仅显示所给类型的结点（及其之间关系）

```cypher
MATCH p=(a:Attacker|Malware|Victim|Technique)-->(b:Attacker|Malware|Victim|Technique)
RETURN p                                                        
```



### 仅显示所给类型的关系（及其涉及的结点）

```cypher
MATCH p=()-[r:aka]->() RETURN p LIMIT 25
```



## 显示与ghost相关的实体与关系

```cypher
MATCH (n)-[r]-(m)
WHERE toLower(n.entity_name) = 'ghost'
RETURN n, r, m

MATCH (n)-[r]-(m)
WHERE toLower(n.entity_name) = 'ryuk'
RETURN n, r, m
```



## 删除 ghost → ghost 的 USE 关系

```cypher
MATCH (a)-[r:use]->(b)
WHERE toLower(a.entity_name) = 'ghost' AND toLower(b.entity_name) = 'ghost'
DELETE r

MATCH (a)-[r:evolve_into]->(b)
WHERE toLower(a.entity_name) = 'trickbot' AND toLower(b.entity_name) = 'trickbot'
DELETE r

MATCH (a)-[r:exploit]->(b)
WHERE toLower(a.entity_name) = 'cring' AND toLower(b.entity_name) = 'cve-2009-3960'
DELETE r
```



## 把ghost和cring之间的use关系改成aka关系

```cypher
MATCH (a)-[r:use]->(b)
WHERE toLower(a.entity_name) = 'ghost' AND toLower(b.entity_name) = 'cring'
DELETE r
CREATE (a)-[:aka]->(b)
```





## 把elysiumo的标签由Malware改成File

```cypher
MATCH (n:Malware)
WHERE toLower(n.entity_name) = 'elysiumo'
REMOVE n:Malware
SET n:File
RETURN n

MATCH (n:Malware)
WHERE toLower(n.entity_name) = 'locker'
REMOVE n:Malware
SET n:File
RETURN n

MATCH (n:Malware)
WHERE toLower(n.entity_name) = 'mimikatz'
REMOVE n:Malware
SET n:Tool
RETURN n
```

