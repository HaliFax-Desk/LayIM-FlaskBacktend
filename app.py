from flask import Flask, jsonify, render_template, send_from_directory, request
from flask_socketio import SocketIO, emit
import json
import random
import time
import os
from werkzeug.utils import secure_filename
import uuid

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'chat_data.json')

def load_chat_data():
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_user_by_id(user_id):
    data = load_chat_data()
    for user in data['users']:
        if user['id'] == user_id:
            return user
    return None

def get_user_friends(user_id):
    data = load_chat_data()
    friends = []
    for group in data['friend_groups']:
        group_friends = []
        for friend_id in group['list']:
            if friend_id != user_id:
                friend = get_user_by_id(friend_id)
                if friend:
                    group_friends.append(friend)
        friends.append({
            'groupname': group['groupname'],
            'id': group['id'],
            'online': len(group_friends),
            'list': group_friends
        })
    return friends

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

socketio = SocketIO(app, cors_allowed_origins="*")

clients = {}

@app.route('/build/<path:path>')
def serve_build(path):
    return send_from_directory('build', path)

@app.route('/demo/<path:path>')
def serve_demo(path):
    return send_from_directory('demo', path)

@app.route('/uploads/<path:path>')
def serve_uploads(path):
    return send_from_directory('uploads', path)

@app.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/assistance')
def assistance():
    return render_template('assistance.html')

@app.route('/api/getList', methods=['GET'])
def get_list():
    user_param = request.args.get('user', '')
    
    if user_param == 'assistance':
        user_id = "200000"
    else:
        user_id = "100000"
    
    mine = get_user_by_id(user_id)
    friends = get_user_friends(user_id)
    chat_data = load_chat_data()
    
    data = {
        "code": 0,
        "msg": "",
        "data": {
            "mine": mine,
            "friend": friends,
            "group": chat_data['groups']
        }
    }
    return jsonify(data)

@app.route('/api/getMembers', methods=['GET'])
def get_members():
    mine = get_user_by_id("100000")
    data = {
        "code": 0,
        "msg": "",
        "data": {
            "owner": mine,
            "list": []
        }
    }
    return jsonify(data)

@app.route('/api/uploadImage', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({
            "code": 1,
            "msg": "没有文件"
        })
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({
            "code": 1,
            "msg": "没有选择文件"
        })
    
    if file:
        filename = secure_filename(file.filename)
        ext = os.path.splitext(filename)[1]
        new_filename = str(uuid.uuid4()) + ext
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], new_filename))
        
        file_url = f'/uploads/{new_filename}'
        
        return jsonify({
            "code": 0,
            "msg": "上传成功",
            "data": {
                "src": file_url
            }
        })

@app.route('/api/uploadFile', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({
            "code": 1,
            "msg": "没有文件"
        })
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({
            "code": 1,
            "msg": "没有选择文件"
        })
    
    if file:
        filename = secure_filename(file.filename)
        ext = os.path.splitext(filename)[1]
        new_filename = str(uuid.uuid4()) + ext
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], new_filename))
        
        file_url = f'/uploads/{new_filename}'
        
        return jsonify({
            "code": 0,
            "msg": "上传成功",
            "data": {
                "src": file_url,
                "name": filename
            }
        })

@socketio.on('connect')
def handle_connect():
    print('Client connected')

@socketio.on('register')
def handle_register(data):
    user_id = data.get('user_id')
    if user_id:
        clients[user_id] = request.sid
        print(f'User {user_id} registered with sid {request.sid}')

@socketio.on('disconnect')
def handle_disconnect():
    for user_id, sid in list(clients.items()):
        if sid == request.sid:
            del clients[user_id]
            print(f'User {user_id} disconnected')
            break

@socketio.on('chatMessage')
def handle_chat_message(data):
    print('Received message:', data)
    
    mine = data.get('mine', {})
    to_user = data.get('to', {})
    msg_type = to_user.get('type')
    
    if msg_type == 'friend':
        message = {
            'username': mine.get('username'),
            'avatar': mine.get('avatar'),
            'id': mine.get('id'),
            'type': 'friend',
            'content': mine.get('content'),
            'timestamp': int(time.time() * 1000)
        }
        
        target_id = to_user.get('id')
        if target_id in clients:
            emit('chatMessage', message, room=clients[target_id])
            print(f'Message sent to user {target_id}')

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5006)
