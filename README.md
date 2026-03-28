# 微信青少年编程答题程序

一个面向青少年的编程答题微信小程序，支持学生端答题和教师端组卷管理。

## 功能特性

### 学生端
- 微信一键登录
- 多类别答题（Scratch、Python、C++）
- 计时答题系统
- 实时排行榜
- 积分等级系统
- 答题历史记录

### 教师端
- 题目管理（增删改查）
- 试卷组卷
- 答题统计
- 批量导入题目

## 技术架构

- **前端**: 微信小程序原生开发 (WXML + WXSS + JavaScript)
- **后端**: Python Flask + MongoDB
- **认证**: JWT Token + 微信 OpenID

## 目录结构

```
wechat/
├── backend/              # Flask后端
│   ├── app.py           # 应用入口
│   ├── config.py        # 配置文件
│   ├── models.py        # 数据模型
│   ├── routes/          # 路由模块
│   │   ├── auth.py      # 认证路由
│   │   ├── quiz.py      # 答题路由
│   │   └── teacher.py   # 教师端路由
│   ├── utils/           # 工具函数
│   │   └── decorators.py # 装饰器
│   └── requirements.txt # 依赖清单
├── miniprogram/          # 微信小程序前端
│   ├── app.js           # 小程序入口
│   ├── app.json         # 页面配置
│   ├── app.wxss         # 全局样式
│   ├── pages/           # 页面目录
│   │   ├── index/       # 首页
│   │   ├── login/       # 登录页
│   │   ├── quiz/        # 答题页
│   │   ├── result/      # 结果页
│   │   ├── rank/        # 排行榜
│   │   ├── profile/     # 个人中心
│   │   └── teacher/     # 教师端页面
│   └── utils/           # 工具函数
│       └── request.js   # 网络请求封装
└── database/            # 数据库脚本
    └── init_data.py     # 初始化数据
```

## 快速开始

### 1. 启动后端服务

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动服务
python app.py
```

服务默认运行在 `http://127.0.0.1:5000`

### 2. 初始化数据库

```bash
cd database
python init_data.py
```

这将创建示例题目和试卷。

### 3. 运行微信小程序

1. 下载并安装 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 打开项目，选择 `wechat/miniprogram` 目录
3. 填写小程序 AppID（测试可使用测试号）
4. 点击编译运行

### 4. 配置服务器地址

修改 `miniprogram/app.js` 中的 `apiBaseUrl`：

```javascript
globalData: {
  apiBaseUrl: 'http://127.0.0.1:5000'  // 后端服务地址
}
```

## 配置说明

### 后端配置

编辑 `backend/config.py`：

```python
WECHAT_APPID = 'your-appid'      # 微信小程序 AppID
WECHAT_SECRET = 'your-secret'    # 微信小程序 Secret
JWT_SECRET_KEY = 'your-secret'   # JWT 密钥
MONGODB_URI = 'mongodb://localhost:27017/wechat_quiz'
```

### 小程序配置

编辑 `miniprogram/app.json`：

```json
{
  "pages": [...],
  "window": {
    "navigationBarBackgroundColor": "#4CAF50",
    "navigationBarTitleText": "编程小将"
  }
}
```

## API 接口

### 认证接口
- `POST /api/auth/login` - 微信登录
- `GET /api/auth/profile` - 获取用户信息

### 答题接口
- `GET /api/quiz/exams` - 获取试卷列表
- `GET /api/quiz/exams/:id` - 获取试卷详情
- `POST /api/quiz/submit` - 提交答案
- `GET /api/quiz/rankings` - 获取排行榜

### 教师接口
- `GET /api/teacher/questions` - 获取题目列表
- `POST /api/teacher/questions` - 创建题目
- `GET /api/teacher/exams` - 获取试卷列表
- `POST /api/teacher/exams` - 创建试卷

## 题目类型

1. **选择题 (single)** - 单选题
2. **判断题 (judge)** - 判断正误
3. **代码阅读题 (code_read)** - 阅读代码选输出
4. **代码填空题 (fill)** - 补全代码
5. **图形化编程题 (scratch)** - Scratch积木相关

## 开发计划

- [x] 基础架构搭建
- [x] 用户认证系统
- [x] 答题核心功能
- [x] 排行榜系统
- [x] 教师端功能
- [ ] 班级管理
- [ ] 答题分析报表
- [ ] 题目导入导出

## 许可证

MIT License
