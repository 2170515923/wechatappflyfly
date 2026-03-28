"""
配置文件
"""
import os
from datetime import timedelta

class Config:
    # Flask配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'

    # MongoDB配置
    MONGODB_URI = os.environ.get('MONGODB_URI') or 'mongodb://localhost:27017/wechat_quiz'

    # JWT配置
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'your-jwt-secret-key'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)

    # 微信小程序配置
    WECHAT_APPID = os.environ.get('WECHAT_APPID') or 'your-appid'
    WECHAT_SECRET = os.environ.get('WECHAT_SECRET') or 'your-secret'

    # 分页配置
    ITEMS_PER_PAGE = 20

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
