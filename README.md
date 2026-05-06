# LayIM Flask Backend

基于 Flask 和 Flask-SocketIO 的 LayIM 即时通讯后端服务。

## 功能特性

- 用户好友列表获取
- 群组成员管理
- 图片上传
- 文件上传
- 实时聊天消息推送（WebSocket）

## 技术栈

- Flask 3.0.0
- Flask-SocketIO 5.3.6
- python-socketio 5.11.0
- eventlet 0.33.3

## 安装

1. 克隆项目到本地
2. 安装依赖：

```bash
pip install -r requirements.txt
```

## 运行项目

```bash
python app.py
```

服务将在 `http://localhost:5006` 启动。

## 项目结构

```
LayIM_FlaskBacktend/
├── app.py                 # 主应用文件
├── requirements.txt       # Python依赖
├── package.json           # package.json
├── data/
│   └── chat_data.json     # 聊天数据
├── build/                 # 构建文件
├── src/                   # 源代码
├── demo/                  # 演示文件
├── static/                # 静态资源
├── templates/             # 模板文件
└── uploads/               # 上传文件目录（自动创建）
```

## API接口

### 获取好友列表
```
GET /api/getList?user=<user_id>
```

### 获取群组成员
```
GET /api/getMembers
```

### 上传图片
```
POST /api/uploadImage
```

### 上传文件
```
POST /api/uploadFile
```

## WebSocket事件

- `connect`: 客户端连接
- `register`: 用户注册
- `disconnect`: 客户端断开
- `chatMessage`: 聊天消息
