"""
认证相关路由
"""
from flask import Blueprint, request, jsonify, g
import requests
import jwt
from datetime import datetime, timedelta
from bson import ObjectId
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models import get_db, to_dict
from utils.decorators import login_required

auth_bp = Blueprint('auth', __name__)

# 微信小程序配置
WECHAT_APPID = 'your-appid'  # 实际使用时从环境变量获取
WECHAT_SECRET = 'your-secret'
JWT_SECRET_KEY = 'your-jwt-secret-key'

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    微信小程序登录
    接收code，换取openid，返回JWT token
    """
    data = request.get_json()
    code = data.get('code')

    if not code:
        return jsonify({'error': 'Code is required'}), 400

    try:
        # 请求微信接口获取openid和session_key
        wx_url = 'https://api.weixin.qq.com/sns/jscode2session'
        params = {
            'appid': WECHAT_APPID,
            'secret': WECHAT_SECRET,
            'js_code': code,
            'grant_type': 'authorization_code'
        }

        response = requests.get(wx_url, params=params, timeout=10)
        wx_data = response.json()

        if 'errcode' in wx_data:
            return jsonify({
                'error': 'WeChat API error',
                'message': wx_data.get('errmsg', 'Unknown error')
            }), 400

        openid = wx_data.get('openid')
        session_key = wx_data.get('session_key')

        if not openid:
            return jsonify({'error': 'Failed to get openid'}), 400

        db = get_db()

        # 查找或创建用户
        user = db.users.find_one({'openid': openid})

        if not user:
            # 新用户，创建账户
            user_data = {
                'openid': openid,
                'session_key': session_key,
                'nickname': data.get('nickname', ''),
                'avatar': data.get('avatar', ''),
                'role': 'student',  # 默认学生角色
                'grade': data.get('grade', ''),
                'school': data.get('school', ''),
                'total_score': 0,
                'level': 1,
                'quiz_count': 0,
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            }
            result = db.users.insert_one(user_data)
            user = db.users.find_one({'_id': result.inserted_id})
        else:
            # 更新session_key
            db.users.update_one(
                {'_id': user['_id']},
                {'$set': {'session_key': session_key, 'updated_at': datetime.now()}}
            )

        # 生成JWT token
        token_payload = {
            'user_id': str(user['_id']),
            'openid': openid,
            'role': user['role'],
            'exp': datetime.utcnow() + timedelta(days=7)
        }
        token = jwt.encode(token_payload, JWT_SECRET_KEY, algorithm='HS256')

        # 返回用户信息和token
        user_dict = to_dict(user)
        user_dict.pop('openid', None)  # 不返回openid
        user_dict.pop('session_key', None)  # 不返回session_key

        return jsonify({
            'success': True,
            'token': token,
            'user': user_dict
        })

    except Exception as e:
        return jsonify({'error': 'Login failed', 'message': str(e)}), 500

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    完善用户信息（首次登录后）
    """
    data = request.get_json()

    # 这里需要通过token验证用户
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    if not token:
        return jsonify({'error': 'Token required'}), 401

    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=['HS256'])
        user_id = payload['user_id']

        db = get_db()

        update_data = {
            'updated_at': datetime.now()
        }

        if 'nickname' in data:
            update_data['nickname'] = data['nickname']
        if 'avatar' in data:
            update_data['avatar'] = data['avatar']
        if 'grade' in data:
            update_data['grade'] = data['grade']
        if 'school' in data:
            update_data['school'] = data['school']

        db.users.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': update_data}
        )

        # 返回更新后的用户信息
        user = db.users.find_one({'_id': ObjectId(user_id)})
        user_dict = to_dict(user)
        user_dict.pop('openid', None)
        user_dict.pop('session_key', None)

        return jsonify({
            'success': True,
            'user': user_dict
        })

    except jwt.ExpiredSignatureError:
        return jsonify({'error': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'error': 'Invalid token'}), 401

@auth_bp.route('/profile', methods=['GET'])
@login_required
def get_profile():
    """
    获取当前用户信息
    """
    user = g.user
    user_dict = to_dict(user)
    user_dict.pop('openid', None)
    user_dict.pop('session_key', None)

    return jsonify({
        'success': True,
        'user': user_dict
    })

@auth_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    """
    更新用户信息
    """
    data = request.get_json()
    db = get_db()

    update_data = {
        'updated_at': datetime.now()
    }

    # 只允许更新特定字段
    allowed_fields = ['nickname', 'avatar', 'grade', 'school']
    for field in allowed_fields:
        if field in data:
            update_data[field] = data[field]

    db.users.update_one(
        {'_id': ObjectId(g.user_id)},
        {'$set': update_data}
    )

    # 返回更新后的用户信息
    user = db.users.find_one({'_id': ObjectId(g.user_id)})
    user_dict = to_dict(user)
    user_dict.pop('openid', None)
    user_dict.pop('session_key', None)

    return jsonify({
        'success': True,
        'user': user_dict
    })

@auth_bp.route('/change-role', methods=['POST'])
@login_required
def change_role():
    """
    切换用户角色（学生/教师）
    注意：实际生产环境应该需要审核
    """
    data = request.get_json()
    new_role = data.get('role')

    if new_role not in ['student', 'teacher']:
        return jsonify({'error': 'Invalid role'}), 400

    db = get_db()
    db.users.update_one(
        {'_id': ObjectId(g.user_id)},
        {'$set': {'role': new_role, 'updated_at': datetime.now()}}
    )

    return jsonify({
        'success': True,
        'message': f'Role changed to {new_role}'
    })
