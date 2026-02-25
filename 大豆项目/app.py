from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS
import os
import json
from werkzeug.security import generate_password_hash, check_password_hash
import pyodbc
import hashlib
import re
import joblib
import numpy as np
import pandas as pd
from joblib import load

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)
app.secret_key = 'your_secret_key'  # 用于session加密

# 模拟用户数据库，实际应用中应使用真实数据库
USERS_FILE = 'users.json'

# 加载模型'models/svm_产地.joblib' 'models/svm_scaler.joblib'
MODEL_PATH = 'models/random_forest_产地.joblib' # 替换为您的模型路径

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f)

# 1. 修改哈希函数
def hash_password(password):
    """不再进行哈希处理，直接返回原始密码"""
    return password  # 直接返回原始密码，不做哈希处理

# 2. 修改数据库连接函数
def get_db_connection():
    conn = pyodbc.connect(
        'DRIVER={SQL Server};'
        #本机ip
        'SERVER=127.0.0.1,1414;'  # 可能需要修改为您的SQL Server地址
        'DATABASE=XiangMu;'
        'UID=sa;'
        'PWD=123456;'
    )
    return conn

# 加载模型函数
def load_model():
    """加载训练好的模型"""
    try:
        if os.path.exists(MODEL_PATH):
            model = joblib.load(MODEL_PATH)
            print(f"模型已成功加载: {MODEL_PATH}")
            return model
        else:
            print(f"模型文件不存在: {MODEL_PATH}")
            return None
    except Exception as e:
        print(f"加载模型出错: {e}")
        return None

# 全局变量存储模型
model = load_model()

# 路由：主页
@app.route('/')
def index():
    return app.send_static_file('index.html')

# 路由：登录页面
@app.route('/login')
def login_page():
    return app.send_static_file('login.html')

# 路由：注册页面
@app.route('/register')
def register_page():
    return app.send_static_file('register.html')

# 路由：通知页面
@app.route('/notice')
def notice():
    return app.send_static_file('notice.html')

# 路由管理页面
@app.route('/admin')
def admin():
    if 'username' in session:
        return app.send_static_file('admin.html')
    else:
        return redirect(url_for('login_page'))

# 3. 修改注册函数
@app.route('/api/register', methods=['POST'])
def register():
    try:
        # 获取表单数据
        username = request.form.get('username')
        password = request.form.get('password')  # 直接获取原始密码
        realname = request.form.get('realname')
        organization = request.form.get('organization')
        gender = request.form.get('gender')
        
        # 基本验证
        if not username or not password or not realname or not gender:
            return jsonify({'success': False, 'message': '请填写所有必填字段'}), 400
        
        # 连接数据库
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 检查用户名是否已存在
        cursor.execute("SELECT COUNT(*) FROM users WHERE 用户名 = ?", (username,))
        if cursor.fetchone()[0] > 0:
            conn.close()
            return jsonify({'success': False, 'message': '用户名已存在'}), 400
        
        # 直接使用原始密码 - 无需哈希处理
        print(f"DEBUG - 注册用户: {username}")
        print(f"DEBUG - 注册密码(原始): {password}")
        
        # 插入新用户 - 直接存储原始密码
        cursor.execute("""
            INSERT INTO users (用户密码, 用户名, 用户真实姓名, 机构, 性别) 
            VALUES (?, ?, ?, ?, ?)
        """, (password, username, realname, organization or '', gender))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': '注册成功'}), 201
        
    except Exception as e:
        print(f"注册失败: {str(e)}")
        return jsonify({'success': False, 'message': f'注册失败: {str(e)}'}), 500

# 4. 修改登录函数
@app.route('/api/login', methods=['POST'])
def login():
    try:
        username = request.form.get('username')
        password = request.form.get('password')  # 直接获取原始密码
        
        if not username or not password:
            return jsonify({'success': False, 'message': '请填写用户名和密码'}), 400
        
        print(f"DEBUG - 登录用户: {username}")
        print(f"DEBUG - 登录密码(原始): {password}")
        
        # 连接数据库验证用户
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 直接使用原始密码进行查询
        cursor.execute("""
            SELECT 用户名, 用户真实姓名, 用户密码 
            FROM users 
            WHERE 用户名 = ?
        """, (username,))
        
        user_data = cursor.fetchone()
        
        if user_data:
            stored_username = user_data[0]
            stored_realname = user_data[1]
            stored_password = user_data[2]
            
            print(f"DEBUG - 数据库中的密码: {stored_password}")
            print(f"DEBUG - 密码匹配: {stored_password == password}")
            
            # 直接比较原始密码
            if stored_password == password:
                # 设置session
                session['username'] = stored_username
                session['realname'] = stored_realname
                
                return jsonify({
                    'success': True, 
                    'message': '登录成功',
                    'user': {
                        'username': stored_username,
                        'realname': stored_realname
                    }
                }), 200
            else:
                conn.close()
                return jsonify({'success': False, 'message': '密码错误'}), 401
        else:
            conn.close()
            return jsonify({'success': False, 'message': '用户不存在'}), 401
            
    except Exception as e:
        print(f"登录失败: {str(e)}")
        return jsonify({'success': False, 'message': f'登录失败: {str(e)}'}), 500

# API：检查登录状态
@app.route('/api/check-auth', methods=['GET'])
def check_auth():
    if 'user_id' in session:
        return jsonify({'authenticated': True, 'username': session.get('username')}), 200
    else:
        return jsonify({'authenticated': False}), 401

# API：退出登录
@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': '已退出登录'}), 200

@app.route('/bean')
def bean_page():
    """返回大豆产地预测页面"""
    return app.send_static_file('bean.html')

@app.route('/predict', methods=['POST'])
def predict():
    """处理预测请求"""
    if model is None:
        return jsonify({"error": "模型未加载，请先训练模型"}), 500
    
    try:
        # 获取JSON数据
        data = request.json
        
        # 验证输入数据
        required_fields = ['水分', '蛋白质', '脂肪']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"缺少必要参数: {field}"}), 400
        
        # 准备输入特征
        #在这里修改，增加元素
        features = pd.DataFrame({
            '水分': [float(data['水分'])],
            '蛋白质': [float(data['蛋白质'])],
            '脂肪': [float(data['脂肪'])]
        })
        
        # 打印输入特征用于调试
        print(f"输入特征: {features.to_dict('records')[0]}")
        
        # 进行预测
        # # 在预测路由中加载scaler
        # scaler = joblib.load('models/svm_scaler.joblib')
        # model = joblib.load('models/svm_产地.joblib')
        prediction = model.predict(features)[0]
        # # 预测前进行标准化
        # scaled_data = scaler.transform([[...]])
        # prediction = model.predict(scaled_data)
        
        # 获取各类别的概率
        probabilities = model.predict_proba(features)[0]
        
        # 获取类别名称
        class_names = model.classes_
        
        # 构建概率字典
        probability_dict = {class_name: float(prob) for class_name, prob in zip(class_names, probabilities)}
        
        # 返回结果
        result = {
            "prediction": prediction,
            "probabilities": probability_dict
        }
        
        return jsonify(result)
    
    except Exception as e:
        print(f"预测过程出错: {e}")
        return jsonify({"error": f"预测失败: {str(e)}"}), 500


@app.route('/api/new_admin/', methods=['GET'])
def get_new_admin():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT 新闻名称, 新闻编号, 新闻内容 FROM news")
    news = [{'title': row[0], 'newid': row[1], 'content': row[2]
    } for row in cursor.fetchall()]
    
    conn.close()
    return jsonify(news)

@app.route('/api/new_admin/news/<newid>', methods=['DELETE'])
def delete_new_admin(newid):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM news where 新闻编号=?", newid)
        conn.commit()
        conn.close()
        return jsonify({"message": "删除成功"}), 200
    except Exception as e:
        return jsonify({"message": f"删除失败: {str(e)}"}), 500


@app.route('/api/admin', methods=['GET'])
def admin_get_users():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取所有用户
    cursor.execute("SELECT 用户名, 用户密码, 机构 FROM users")
    users = [{
        'username': row[0],
        'password': row[1],
        'organization': row[2] or '未填写'
    } for row in cursor.fetchall()]
    
    conn.close()
    return jsonify(users)


# 产地管理路由


@app.route('/api/admin')
def user_stats():
    # 获取总用户数
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    
    # 获取机构分布
    cursor.execute("""
        SELECT 机构 AS organization, COUNT(*) AS count 
        FROM users 
        GROUP BY 机构
        ORDER BY count DESC
    """)
    org_distribution = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    return jsonify({
        'total_users': total_users,
        'org_distribution': org_distribution
    })

@app.route('/api/admin/users/<username>', methods=['DELETE'])
def delete_user(username):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE 用户名 = ?", username)
        conn.commit()
        conn.close()
        return jsonify({"message": "用户删除成功"}), 200
    except Exception as e:
        return jsonify({"message": f"删除失败: {str(e)}"}), 500

if __name__ == '__main__':
    # 检查模型是否加载成功
    if model is None:
        print("警告: 模型未加载，预测功能将不可用")
        print(f"请确保模型文件存在: {os.path.abspath(MODEL_PATH)}")
    else:
        print(f"模型已加载，类别: {model.classes_}")
    
    # 启动Flask应用
    app.run(debug=True, host='0.0.0.0', port=5000)