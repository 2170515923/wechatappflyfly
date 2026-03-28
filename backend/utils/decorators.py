"""
装饰器工具
"""
from functools import wraps
from flask import request, jsonify, g
import jwt
from datetime import datetime
from bson import ObjectId
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models import get_db

def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None

        # 从Header中获取token
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]  # Bearer <token>
            except IndexError:
                return jsonify({'error': 'Token format invalid'}), 401

        if not token:
            return jsonify({'error': 'Token missing'}), 401

        try:
            # 验证token
            data = jwt.decode(token, 'your-jwt-secret-key', algorithms=['HS256'])
            g.user_id = data['user_id']

            # 获取用户信息
            db = get_db()
            user = db.users.find_one({'_id': ObjectId(g.user_id)})
            if not user:
                return jsonify({'error': 'User not found'}), 401

            g.user = user

        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401

        return f(*args, **kwargs)
    return decorated_function

def teacher_required(f):
    """教师权限验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 先验证登录
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({'error': 'Token format invalid'}), 401

        if not token:
            return jsonify({'error': 'Token missing'}), 401

        try:
            data = jwt.decode(token, 'your-jwt-secret-key', algorithms=['HS256'])
            g.user_id = data['user_id']

            db = get_db()
            user = db.users.find_one({'_id': ObjectId(g.user_id)})
            if not user:
                return jsonify({'error': 'User not found'}), 401

            # 检查是否为教师或管理员
            if user['role'] not in ['teacher', 'admin']:
                return jsonify({'error': 'Permission denied. Teacher role required.'}), 403

            g.user = user

        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401

        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """管理员权限验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 先验证登录
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({'error': 'Token format invalid'}), 401

        if not token:
            return jsonify({'error': 'Token missing'}), 401

        try:
            data = jwt.decode(token, 'your-jwt-secret-key', algorithms=['HS256'])
            g.user_id = data['user_id']

            db = get_db()
            user = db.users.find_one({'_id': ObjectId(g.user_id)})
            if not user:
                return jsonify({'error': 'User not found'}), 401

            # 检查是否为管理员
            if user['role'] != 'admin':
                return jsonify({'error': 'Permission denied. Admin role required.'}), 403

            g.user = user

        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401

        return f(*args, **kwargs)
    return decorated_function
