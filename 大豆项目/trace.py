import pandas as pd
import numpy as np
import pyodbc
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

# SQL Server connection parameters
SERVER = 'localhost,1414'
DATABASE = 'XiangMu'
USERNAME = 'sa'
PASSWORD = '123456'

def connect_to_database():
    """建立与SQL Server数据库的连接
    步骤：
    1. 检测系统可用的ODBC驱动程序
    2. 自动选择包含'SQL'关键字的驱动程序
    3. 构建连接字符串并尝试建立连接
    4. 错误处理：驱动缺失提示安装方案
    """
    try:
        # 获取系统已安装的ODBC驱动列表
        available_drivers = pyodbc.drivers()
        print("可用的ODBC驱动程序:", available_drivers)
        
        # 自动选择适用的SQL Server驱动
        driver = next((d for d in available_drivers if 'SQL' in d), None)
        
        if not driver:
            # 无可用SQL驱动时的友好提示
            print("警告: 未找到SQL Server驱动程序，请安装ODBC Driver for SQL Server")
            print("下载地址: https://go.microsoft.com/fwlink/?linkid=2222453")
            return None
        
        # 构建ODBC连接字符串
        conn_str = (
            f"DRIVER={{{driver}}};"
            f"SERVER={SERVER};"
            f"DATABASE={DATABASE};"
            f"UID={USERNAME};"
            f"PWD={PASSWORD};"
        )
        
        # 建立数据库连接
        conn = pyodbc.connect(conn_str)
        print("数据库连接成功")
        return conn
    except pyodbc.Error as e:
        print(f"连接失败: {str(e)}")
        print("请确保已安装SQL Server ODBC驱动程序")
        print("下载地址: https://go.microsoft.com/fwlink/?linkid=2222453")
        return None

def load_training_data():
    """从SQL Server加载训练数据（使用pyodbc）"""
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
    """训练随机森林分类模型
    参数：
    data - 包含特征和标签的DataFrame
    
    流程：
    1. 特征/标签分离
    2. 数据分割（80%训练集，20%测试集）
    3. 模型初始化与训练
    4. 模型性能评估
    5. 特征重要性分析
    """
    if data is None or len(data) == 0:
        print("No data available for training")
        return None
    
    # 特征选择：水分、蛋白质、脂肪
    X = data[['水分', '蛋白质', '脂肪']]
    y = data['产地']
    
    # 数据分割：80%训练集，20%测试集
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 模型初始化：100棵决策树，固定随机种子
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    # 模型训练
    # 模型评估
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Model trained successfully")
    print(f"Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # 分析特征重要性
    feature_importance = pd.DataFrame({
        'Feature': ['水分', '蛋白质', '脂肪'],
        'Importance': model.feature_importances_
    }).sort_values('Importance', ascending=False)
    
    print("\nFeature Importance:")
    print(feature_importance)
    
    return model
# 模型持久化
def save_model(model, filename='random_forest_model.joblib'):
    """Save the trained model to disk"""
    if model is None:
        print("No model to save")
        return False
  # 使用joblib保存模型   
    try:
        joblib.dump(model, filename)
        print(f"Model saved as {filename}")
        return True
    except Exception as e:
        print(f"Error saving model: {e}")
        return False

def main():
    """Main function to train and save the classification model"""
   # 数据加载 -> 数据统计 -> 目录创建 -> 模型训练 -> 模型保存
    data = load_training_data()
    if data is None:
        return
    
    # Print data summary
    print("\nData summary:")
    print(data.describe())
    
    # Print unique 产地 values
    print("\nUnique 产地 values:")
    print(data['产地'].value_counts())
    
    # Create models directory if it doesn't exist
    if not os.path.exists('models'):
        os.makedirs('models')
    
    # Train and save the model for predicting 产地
    print("\nTraining model for predicting 产地...")
    model = train_random_forest_model(data)
    if model:
        save_model(model, 'models/random_forest_产地.joblib')

if __name__ == "__main__":
    main()