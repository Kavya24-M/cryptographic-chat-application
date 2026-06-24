from flask import Flask, render_template, request, session, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import base64
import json
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
socketio = SocketIO(app, cors_allowed_origins="*")

# Store connected users
connected_users = {}
user_ciphers = {}

def get_cipher(password):
    password = password.encode()
    salt = b'fixed_salt_16byt'
    kdf = PBKDF2(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password))
    return Fernet(key)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'message': 'Chat server is running'})

@socketio.on('connect')
def handle_connect():
    print(f"[CONNECT] Client {request.sid} connected")
    emit('connection_response', {'status': 'connected', 'message': 'Connected to chat server'})

@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in connected_users:
        username = connected_users[request.sid]
        del connected_users[request.sid]
        if request.sid in user_ciphers:
            del user_ciphers[request.sid]
        
        print(f"[DISCONNECT] {username} disconnected")
        emit('system_message', {
            'message': f'{username} left the chat',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }, broadcast=True)

@socketio.on('authenticate')
def handle_authenticate(data):
    try:
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        
        if not username or not password:
            emit('auth_response', {
                'status': 'error',
                'message': 'Username and password required'
            })
            return
        
        if any(u == username for u in connected_users.values()):
            emit('auth_response', {
                'status': 'error',
                'message': 'Username already taken'
            })
            return
        
        cipher = get_cipher(password)
        
        connected_users[request.sid] = username
        user_ciphers[request.sid] = cipher
        
        print(f"[AUTH] {username} authenticated")
        
        emit('auth_response', {
            'status': 'success',
            'message': f'Welcome {username}!',
            'username': username
        })
        
        emit('system_message', {
            'message': f'{username} joined the chat',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }, broadcast=True, skip_sid=request.sid)
        
        emit('users_online', {
            'users': list(connected_users.values())
        }, broadcast=True)
        
    except Exception as e:
        print(f"[ERROR] Authentication failed: {e}")
        emit('auth_response', {
            'status': 'error',
            'message': 'Authentication failed'
        })

@socketio.on('send_message')
def handle_message(data):
    try:
        if request.sid not in connected_users:
            emit('error', {'message': 'Not authenticated'})
            return
        
        username = connected_users[request.sid]
        cipher = user_ciphers[request.sid]
        
        encrypted_message = data.get('encrypted_message')
        
        if not encrypted_message:
            return
        
        try:
            decrypted_data = cipher.decrypt(encrypted_message.encode()).decode('utf-8')
            message_data = json.loads(decrypted_data)
            message_text = message_data.get('message', '')
        except Exception as e:
            print(f"[ERROR] Decryption failed for {username}: {e}")
            return
        
        print(f"[MESSAGE] {username}: {message_text}")
        
        emit('message', {
            'username': username,
            'message': message_text,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }, broadcast=True)
        
    except Exception as e:
        print(f"[ERROR] Message handling failed: {e}")
        emit('error', {'message': 'Failed to process message'})

@socketio.on('get_online_users')
def handle_get_users():
    emit('users_online', {
        'users': list(connected_users.values())
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    socketio.run(app, host='0.0.0.0', port=port, debug=True)
