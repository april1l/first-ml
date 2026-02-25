# 大豆产地溯源系统

基于机器学习和大豆营养成分数据的产地溯源分析系统，提供基础溯源和高级分析功能，帮助用户快速准确地识别大豆样品的可能产地。

## 功能特性

- **双模式分析**
  - 基础溯源：快速预测大豆产地
  - 高级分析：提供详细概率分布和特征重要性分析
- **核心功能**
  - 营养成分数据收集（水分、蛋白质、脂肪）
  - 机器学习模型预测（支持Random Forest和SVM算法）
  - 可视化概率分布展示
  - 特征重要性分析
- **系统特性**
  - 响应式网页设计
  - 数据库连接管理
  - 用户认证与权限管理
  - 实时错误反馈
  - 交互式数据可视化
  - 新闻资讯与政策法规展示

## 技术栈

**前端**
- HTML5/CSS3
- JavaScript (ES6)
- Font Awesome 图标
- 自适应布局

**后端**
- Python 3.8+
- Flask 2.0
- Flask-CORS
- pyodbc (数据库连接)
- scikit-learn (机器学习)
- Joblib (模型持久化)
- Werkzeug (安全工具)

**数据库**
- Microsoft SQL Server
- 支持Windows/Linux ODBC连接

## 安装步骤

1. **克隆仓库**
```bash
git clone [仓库地址]
cd 大豆项目-trae
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **数据库准备**
- 安装SQL Server ODBC驱动（下载地址：https://go.microsoft.com/fwlink/?linkid=2222453）
- 创建数据库`XiangMu`
- 导入数据表结构

4. **模型准备**
系统已包含预训练模型，存放在`models`目录中：
- random_forest_产地.joblib
- svm_产地.joblib
- svm_scaler.joblib

## 配置说明

修改配置文件中的数据库连接参数：

```python
# app.py 和 trace.py 中的数据库配置
SERVER = 'localhost,1414'
DATABASE = 'XiangMu'
USERNAME = 'sa'
PASSWORD = '123456'

# app.py 中的模型路径配置
MODEL_PATH = 'models/random_forest_产地.joblib'
```

## 项目结构
├── README.md              # 项目说明文档
├── app.py                 # Flask主程序
├── trace.py               # 数据库连接和模型逻辑
├── requirements.txt       # 依赖列表
├── run.py                 # 运行脚本
├── models/                # 机器学习模型
│   ├── __init__.py
│   ├── random_forest_产地.joblib
│   ├── svm_scaler.joblib
│   └── svm_产地.joblib
├── static/                # 静态资源
│   └── css/
├── css/                   # 样式文件
│   └── style.css
├── js/                    # JavaScript脚本
│   ├── auth.js
│   ├── login.js
│   ├── particles.js
│   ├── policy.js
│   ├── register.js
│   └── slider.js
├── images/                # 图片资源
└── 网页模板文件
    ├── index.html         # 首页
    ├── trace.html         # 基础溯源页面
    ├── bean.html          # 高级分析页面
    ├── login.html         # 登录页面
    ├── register.html      # 注册页面
    ├── news.html          # 新闻资讯页面
    ├── policy.html        # 政策法规页面
    ├── notice.html        # 通知公告页面
    ├── admin.html         # 管理页面
    └── industry.html      # 行业信息页面

## 使用指南

1. **启动服务**
```bash
python app.py
```

2. **访问页面**
- 首页：http://localhost:5000/
- 登录：http://localhost:5000/login
- 注册：http://localhost:5000/register
- 基础溯源：http://localhost:5000/trace
- 高级分析：http://localhost:5000/bean

3. **使用示例**

**基础溯源流程：**
- 在首页或导航栏点击"产地溯源"
- 输入大豆样品的三个关键指标：
  - 蛋白质含量 (0-100%)
  - 脂肪含量 (0-100%)
  - 水分含量 (0-100%)
- 点击"开始溯源"按钮
- 系统将显示预测的大豆产地结果

**高级分析流程：**
- 在溯源页面点击"高级分析"按钮
- 输入大豆样品的三个关键指标
- 系统将显示：
  - 各可能产地的概率分布
  - 特征重要性分析结果
  - 可视化图表展示

## 常见问题解决

1. **数据库连接失败**
   - 确保SQL Server服务正在运行
   - 检查ODBC驱动是否正确安装
   - 确认连接参数（服务器地址、端口、用户名、密码）是否正确

2. **模型加载错误**
   - 检查models目录下是否存在模型文件
   - 确保scikit-learn和joblib版本与训练模型时使用的版本兼容

3. **网页访问问题**
   - 确认Flask服务正在运行（默认端口5000）
   - 检查防火墙设置是否阻止了相应端口

## 许可证

本项目采用MIT许可证 - 详情请参见LICENSE文件

## 免责声明

本系统的预测结果仅供参考，实际产地判断还需结合其他检测方法和专业判断。

## 项目简介

大豆产地溯源系统是一款基于机器学习技术的智能化分析平台，通过大豆营养成分数据（水分、蛋白质、脂肪含量）实现产地精准预测。系统集成Random Forest和SVM双算法模型，提供基础溯源与高级分析两种模式，支持数据可视化与特征重要性评估。采用Flask框架开发，结合SQL Server数据库存储，具备用户认证、数据管理和政策资讯展示等功能，为大豆产业提供科学的产地溯源解决方案。
