import pandas as pd
import numpy as np
import pyodbc
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, GridSearchCV  # 新增GridSearchCV导入
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

# SQL Server连接参数
SERVER = 'localhost,1414'
DATABASE = 'XiangMu'
USERNAME = 'sa'
PASSWORD = '123456'

def connect_to_database():
    """建立与SQL Server数据库的连接"""
    try:
        available_drivers = pyodbc.drivers()
        print("可用的ODBC驱动程序:", available_drivers)
        
        driver = next((d for d in available_drivers if 'SQL' in d), None)
        
        if not driver:
            print("警告: 未找到SQL Server驱动程序，请安装ODBC Driver for SQL Server")
            print("下载地址: https://go.microsoft.com/fwlink/?linkid=2222453")
            return None
        
        conn_str = (
            f"DRIVER={{{driver}}};"
            f"SERVER={SERVER};"
            f"DATABASE={DATABASE};"
            f"UID={USERNAME};"
            f"PWD={PASSWORD};"
        )
        
        conn = pyodbc.connect(conn_str)
        print("数据库连接成功")
        return conn
    except pyodbc.Error as e:
        print(f"连接失败: {str(e)}")
        print("请确保已安装SQL Server ODBC驱动程序")
        print("下载地址: https://go.microsoft.com/fwlink/?linkid=2222453")
        return None

def load_training_data():
    """从SQL Server加载训练数据"""
    conn = connect_to_database()
    if conn is None:
        return None
    
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 水分, 蛋白质, 脂肪, 产地 FROM shiyan")
            columns = [column[0] for column in cursor.description]
            data = cursor.fetchall()
            df = pd.DataFrame.from_records(data, columns=columns)
            print(f"从数据库加载了{len(df)}条记录")
            return df
    except pyodbc.Error as e:
        print(f"加载数据出错: {e}")
        return None
    finally:
        conn.close()

def train_random_forest_model(data):
    """训练随机森林分类模型（加入网格搜索参数调优）"""
    if data is None or len(data) == 0:
        print("No data available for training")
        return None
    
    # 特征/标签分离
    X = data[['水分', '蛋白质', '脂肪']]
    y = data['产地']
    
    # 数据分割（80%训练集，20%测试集）
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 1. 定义要搜索的参数网格
    param_grid = {
        'n_estimators': [100, 200, 300],  # 决策树数量
        'max_depth': [None, 10, 20, 30],  # 树的最大深度
        'min_samples_split': [2, 5, 10],  # 分裂节点所需最小样本数
        'min_samples_leaf': [1, 2, 4],    # 叶节点最小样本数
        'max_features': ['sqrt', 'log2'], # 每棵树使用的特征比例
        'bootstrap': [True, False]        # 是否使用bootstrap抽样
    }
    
    # 2. 初始化基础模型
    base_model = RandomForestClassifier(random_state=42)
    
    # 3. 初始化网格搜索：5折交叉验证
    grid_search = GridSearchCV(
        estimator=base_model,
        param_grid=param_grid,
        cv=5,               # 5折交叉验证
        n_jobs=-1,          # 使用所有可用CPU核心加速
        scoring='accuracy', # 评估指标（数据不平衡时可改为'f1_macro'）
        verbose=1           # 显示搜索过程信息
    )
    
    # 4. 执行网格搜索（在训练集上）
    print("开始参数调优，这可能需要几分钟时间...")
    grid_search.fit(X_train, y_train)
    
    # 5. 获取最优模型和参数
    best_model = grid_search.best_estimator_
    print(f"\n最优参数组合: {grid_search.best_params_}")
    print(f"最优交叉验证分数: {grid_search.best_score_:.4f}")
    
    # 6. 用最优模型在测试集上评估性能
    y_pred = best_model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n模型训练完成")
    print(f"测试集准确率: {accuracy:.4f}")
    print("\n分类报告:")
    print(classification_report(y_test, y_pred))
    
    # 特征重要性分析（基于最优模型）
    feature_importance = pd.DataFrame({
        'Feature': ['水分', '蛋白质', '脂肪'],
        'Importance': best_model.feature_importances_
    }).sort_values('Importance', ascending=False)
    
    print("\n特征重要性:")
    print(feature_importance)
    
    return best_model  # 返回调优后的最优模型

def save_model(model, filename='random_forest_model.joblib'):
    """保存训练好的模型到磁盘"""
    if model is None:
        print("No model to save")
        return False
    
    try:
        joblib.dump(model, filename)
        print(f"模型已保存为 {filename}")
        return True
    except Exception as e:
        print(f"保存模型出错: {e}")
        return False

def main():
    """主函数：训练并保存分类模型"""
    data = load_training_data()
    if data is None:
        return
    
    # 打印数据摘要
    print("\n数据摘要:")
    print(data.describe())
    
    # 打印产地类别分布
    print("\n产地类别分布:")
    print(data['产地'].value_counts())
    
    # 创建模型保存目录
    if not os.path.exists('models'):
        os.makedirs('models')
    
    # 训练并保存模型
    print("\n开始训练产地预测模型...")
    model = train_random_forest_model(data)
    if model:
        save_model(model, 'models/random_forest_产地.joblib')

if __name__ == "__main__":
    main()
