"""
微信青少年编程答题程序 - Flask后端
"""
from flask import Flask, jsonify
from flask_cors import CORS
from datetime import datetime
import os
import sys

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import config
from models import Database

# 创建Flask应用
def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # 启用CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": "*",
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })

    # 初始化数据库
    db = Database(app.config['MONGODB_URI'])
    db.connect()

    # 注册蓝图
    from routes.auth import auth_bp
    from routes.quiz import quiz_bp
    from routes.teacher import teacher_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(quiz_bp, url_prefix='/api/quiz')
    app.register_blueprint(teacher_bp, url_prefix='/api/teacher')

    # 错误处理
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500

    # 健康检查
    @app.route('/health')
    def health_check():
        return jsonify({
            'status': 'ok',
            'timestamp': datetime.now().isoformat()
        })

    # API根路径
    @app.route('/')
    def index():
        return jsonify({
            'name': '微信青少年编程答题程序 API',
            'version': '1.0.0',
            'endpoints': {
                'auth': '/api/auth',
                'quiz': '/api/quiz',
                'teacher': '/api/teacher',
                'health': '/health'
            }
        })

    return app

# 创建应用实例
app = create_app(os.getenv('FLASK_ENV', 'default'))

if __name__ == '__main__':
    print("=" * 50)
    print("微信青少年编程答题程序 - 后端服务")
    print("=" * 50)
    print(f"API地址: http://192.168.56.1:5000")
    print(f"健康检查: http://192.168.56.1:5000/health")
    print("=" * 50)

    app.run(host='0.0.0.0', port=5000, debug=True)
