# Cryptographic Chat Application

A secure, web-based chat application with end-to-end encryption using Python Flask and WebSockets.

## Features

- End-to-End Encryption with AES
- Real-time WebSocket Communication
- User Authentication
- Online Users List
- Modern Responsive UI
- Multi-user Support
- System Notifications

## Installation

1. Clone repository:
```bash
git clone <your-repo-url>
cd cryptographic-chat-application
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Open browser: `http://localhost:5000`

## Usage

1. Enter username and password
2. Click "Join Chat"
3. Send encrypted messages in real-time
4. View online users
5. Click Logout to disconnect

## Technology Stack

- Backend: Flask, Flask-SocketIO, Cryptography
- Frontend: HTML5, CSS3, JavaScript, CryptoJS
- Encryption: AES, PBKDF2
- Communication: WebSockets

## Deployment

### Heroku
```bash
heroku create your-app-name
git push heroku main
```

### Docker
```bash
docker build -t crypto-chat .
docker run -p 5000:5000 crypto-chat
```
