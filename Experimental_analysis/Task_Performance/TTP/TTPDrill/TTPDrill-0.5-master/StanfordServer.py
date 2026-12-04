# from nltk.parse.corenlp import CoreNLPServer
# from pycorenlp import StanfordCoreNLP
# import requests, os
#
# class StanfordServer():
#     def __init__(self, JAVA_HOME, DOWNLOAD_HOME, STANFORD_HOME, STANFORD_SERVER):
#         self.JAVA_HOME = JAVA_HOME
#         self.DOWNLOAD_HOME = DOWNLOAD_HOME
#         self.STANFORD_HOME = STANFORD_HOME
#         self.STANFORD_SERVER = STANFORD_SERVER
#
#     def start_core_nlp_server(self):
#         os.environ['JAVAHOME'] = self.JAVA_HOME
#         # HOMEDIR = os.path.expanduser("~")
#         HOMEDIR = 'E:\\GD\\Experimental_analysis\\任务性能\\TTP'
#         DOWNLOAD_HOME = os.path.join(HOMEDIR, self.DOWNLOAD_HOME)
#         STANFORD_HOME = os.path.join(DOWNLOAD_HOME, self.STANFORD_HOME)
#
#         # print('Stanford_Directory: ', STANFORD_HOME)
#
#         # # The server needs to know the location of the following files:
#         # #   - stanford-corenlp-X.X.X.jar
#         # #   - stanford-corenlp-X.X.X-models.jar
#         # # Create the server
#         server = CoreNLPServer(
#             # os.path.join(STANFORD_HOME, "stanford-corenlp-3.9.2-models.jar"),
#             # os.path.join(STANFORD_HOME, "stanford-corenlp-3.9.2.jar"),
#             # os.path.join(STANFORD_HOME, "stanford-english-corenlp-2018-10-05-models.jar"),
#             os.path.join(STANFORD_HOME, "stanford-corenlp-4.5.9-models.jar"),
#             os.path.join(STANFORD_HOME, "stanford-corenlp-4.5.9.jar"),
#             # os.path.join(STANFORD_HOME, "stanford-corenlp-4.5.9-javadoc.jar"),
#             # os.path.join(STANFORD_HOME, "stanford-corenlp-4.5.9-sources.jar.jar"),
#         )
#         # # Start the server in the background
#         server.start()
#         print("Server Started")
#
#     def startServer(self):
#         try:
#             response = requests.get(self.STANFORD_SERVER)
#         except requests.exceptions.ConnectionError:
#             print('ConnectionError')
#             self.start_core_nlp_server()
#         return StanfordCoreNLP(self.STANFORD_SERVER)
#
#
# if __name__=='__main__':
#     if os.name == 'nt':
#         # JAVA_HOME = 'C:\\Program Files\\Java\\jdk1.8.0_201\\bin\\java.exe'
#         JAVA_HOME = 'E:\\keer\\Java\\jdk-17.0.1\\bin\\java.exe'
#         # DOWNLOAD_HOME = 'Downloads'
#         DOWNLOAD_HOME = 'TTPDrill'
#         STANFORD_HOME = "stanford-corenlp-4.5.9"
#     else:
#         JAVA_HOME = '/usr/lib/jvm/java-8-oracle/'
#         DOWNLOAD_HOME = 'ttp_sense_python'
#         STANFORD_HOME = 'lib'
#     STANFORD_SERVER = 'http://localhost:9000'
#     model_STANFORD = StanfordServer(JAVA_HOME, DOWNLOAD_HOME, STANFORD_HOME, STANFORD_SERVER).startServer()



from nltk.parse.corenlp import CoreNLPServer
from pycorenlp import StanfordCoreNLP
import requests, os
import time

class StanfordServer:
    def __init__(self, JAVA_HOME, DOWNLOAD_HOME, STANFORD_HOME, STANFORD_SERVER):
        self.JAVA_HOME = JAVA_HOME
        self.DOWNLOAD_HOME = DOWNLOAD_HOME
        self.STANFORD_HOME = STANFORD_HOME
        self.STANFORD_SERVER = STANFORD_SERVER
        self.server = None  # 保存 CoreNLPServer 实例
        self.is_new_server = False  # 标记是否启动了新服务器

    def start_core_nlp_server(self):
        try:
            os.environ['JAVAHOME'] = self.JAVA_HOME
            print(f"JAVAHOME: {self.JAVA_HOME}")
            HOMEDIR = r'E:\毕设\实验分析与评估\任务性能\TTP分类'
            DOWNLOAD_HOME = os.path.join(HOMEDIR, self.DOWNLOAD_HOME)
            STANFORD_HOME = os.path.join(DOWNLOAD_HOME, self.STANFORD_HOME)
            print(f"Stanford 目录: {STANFORD_HOME}")

            jar_files = [
                os.path.join(STANFORD_HOME, "stanford-corenlp-4.5.9-models.jar"),
                os.path.join(STANFORD_HOME, "stanford-corenlp-4.5.9.jar")
            ]
            for jar in jar_files:
                if not os.path.exists(jar):
                    raise FileNotFoundError(f"JAR 文件缺失: {jar}")

            self.server = CoreNLPServer(*jar_files)
            print("正在启动 CoreNLP 服务器...")
            self.server.start()
            time.sleep(5)  # 等待服务器启动
            self.is_new_server = True
            print("服务器启动成功")
        except Exception as e:
            print(f"启动服务器失败: {e}")
            raise

    def stop_core_nlp_server(self):
        if self.is_new_server and self.server:
            try:
                self.server.stop()
                print("服务器已停止")
            except Exception as e:
                print(f"停止服务器失败: {e}")
            finally:
                self.server = None
                self.is_new_server = False
        else:
            print("未启动新服务器，无法关闭")

    def shutdown_existing_server(self):
        """尝试关闭现有服务器（通过 HTTP 请求）"""
        try:
            response = requests.post(f"{self.STANFORD_SERVER}/shutdown?key=SHUTDOWN")
            print(f"现有服务器已关闭: {response.text}")
        except requests.exceptions.ConnectionError:
            print("无法连接到服务器，可能已关闭")
        except Exception as e:
            print(f"关闭现有服务器失败: {e}")

    def startServer(self):
        try:
            print(f"检查服务器: {self.STANFORD_SERVER}")
            response = requests.get(self.STANFORD_SERVER, timeout=5)
            print(f"服务器已在运行，状态码: {response.status_code}")
            return StanfordCoreNLP(self.STANFORD_SERVER)
        except requests.exceptions.ConnectionError:
            print("连接失败，启动新服务器")
            self.start_core_nlp_server()
            return StanfordCoreNLP(self.STANFORD_SERVER)
        except Exception as e:
            print(f"检查服务器失败: {e}")
            raise


if __name__ == '__main__':
    try:
        if os.name == 'nt':
            JAVA_HOME = r'E:\keer\Java\jdk-17.0.1\bin\java.exe'
            DOWNLOAD_HOME = 'TTPDrill'
            STANFORD_HOME = "stanford-corenlp-4.5.9"
        else:
            JAVA_HOME = '/usr/lib/jvm/java-8-oracle/'
            DOWNLOAD_HOME = 'ttp_sense_python'
            STANFORD_HOME = 'lib'
        STANFORD_SERVER = 'http://localhost:9000'

        print("初始化 StanfordServer...")
        stanford_server = StanfordServer(JAVA_HOME, DOWNLOAD_HOME, STANFORD_HOME, STANFORD_SERVER)
        model_STANFORD = stanford_server.startServer()
        print("StanfordCoreNLP 实例创建成功")

        # 测试服务器
        result = model_STANFORD.annotate("Hello, world!", properties={'annotators': 'tokenize,ssplit,pos', 'outputFormat': 'json'})
        print("服务器响应:", result)

        # 尝试关闭服务器
        if not stanford_server.is_new_server:
            print("连接到现有服务器，尝试通过 HTTP 关闭")
            stanford_server.shutdown_existing_server()
        stanford_server.stop_core_nlp_server()

    except Exception as e:
        print(f"程序错误: {e}")
        stanford_server.stop_core_nlp_server()