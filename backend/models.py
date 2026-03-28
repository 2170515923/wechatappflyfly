"""
MongoDB 数据模型
"""
from pymongo import MongoClient, ASCENDING, DESCENDING
from datetime import datetime
from bson import ObjectId
import os

class Database:
    def __init__(self, uri=None):
        self.uri = uri or os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/wechat_quiz')
        self.client = None
        self.db = None

    def connect(self):
        """连接数据库"""
        self.client = MongoClient(self.uri)
        self.db = self.client.get_default_database()
        self._create_indexes()
        return self.db

    def _create_indexes(self):
        """创建索引"""
        # 用户表索引
        self.db.users.create_index('openid', unique=True)
        self.db.users.create_index([('total_score', DESCENDING)])

        # 题目表索引
        self.db.questions.create_index('category')
        self.db.questions.create_index('difficulty')
        self.db.questions.create_index('type')
        self.db.questions.create_index([('created_at', DESCENDING)])

        # 试卷表索引
        self.db.exams.create_index('category')
        self.db.exams.create_index([('created_at', DESCENDING)])

        # 答题记录索引
        self.db.quiz_records.create_index('user_id')
        self.db.quiz_records.create_index('exam_id')
        self.db.quiz_records.create_index([('score', DESCENDING)])
        self.db.quiz_records.create_index([('completed_at', DESCENDING)])

        # 排行榜索引
        self.db.rankings.create_index([('total_score', DESCENDING)])
        self.db.rankings.create_index('month')

    def get_db(self):
        """获取数据库实例"""
        if self.db is None:
            self.connect()
        return self.db

# 单例模式
db_instance = Database()

def get_db():
    return db_instance.get_db()

# 模型辅助函数

def to_dict(obj):
    """将MongoDB对象转换为字典"""
    if isinstance(obj, ObjectId):
        return str(obj)
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, dict):
        return {k: to_dict(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [to_dict(i) for i in obj]
    return obj

class User:
    """用户模型"""
    @staticmethod
    def create(openid, nickname='', avatar='', role='student', **kwargs):
        db = get_db()
        user = {
            'openid': openid,
            'nickname': nickname,
            'avatar': avatar,
            'role': role,
            'grade': kwargs.get('grade', ''),
            'school': kwargs.get('school', ''),
            'total_score': 0,
            'level': 1,
            'quiz_count': 0,
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        result = db.users.insert_one(user)
        user['_id'] = result.inserted_id
        return user

    @staticmethod
    def find_by_openid(openid):
        db = get_db()
        return db.users.find_one({'openid': openid})

    @staticmethod
    def find_by_id(user_id):
        db = get_db()
        return db.users.find_one({'_id': ObjectId(user_id)})

    @staticmethod
    def update_score(user_id, score):
        db = get_db()
        db.users.update_one(
            {'_id': ObjectId(user_id)},
            {
                '$inc': {'total_score': score, 'quiz_count': 1},
                '$set': {'updated_at': datetime.now()}
            }
        )

class Question:
    """题目模型"""
    @staticmethod
    def create(**kwargs):
        db = get_db()
        question = {
            'title': kwargs['title'],
            'type': kwargs['type'],  # single, judge, fill, code_read, scratch
            'category': kwargs['category'],  # scratch, python, cpp
            'difficulty': kwargs.get('difficulty', 1),
            'options': kwargs.get('options', []),
            'answer': kwargs['answer'],
            'explanation': kwargs.get('explanation', ''),
            'code_snippet': kwargs.get('code_snippet', ''),
            'language': kwargs.get('language', ''),
            'scratch_image': kwargs.get('scratch_image', ''),
            'points': kwargs.get('points', 10),
            'time_limit': kwargs.get('time_limit', 60),
            'created_by': kwargs.get('created_by'),
            'created_at': datetime.now()
        }
        result = db.questions.insert_one(question)
        question['_id'] = result.inserted_id
        return question

    @staticmethod
    def find_by_id(question_id):
        db = get_db()
        return db.questions.find_one({'_id': ObjectId(question_id)})

    @staticmethod
    def find_all(category=None, difficulty=None, page=1, per_page=20):
        db = get_db()
        query = {}
        if category:
            query['category'] = category
        if difficulty:
            query['difficulty'] = difficulty

        skip = (page - 1) * per_page
        return list(db.questions.find(query).skip(skip).limit(per_page))

    @staticmethod
    def update(question_id, **kwargs):
        db = get_db()
        kwargs['updated_at'] = datetime.now()
        db.questions.update_one(
            {'_id': ObjectId(question_id)},
            {'$set': kwargs}
        )

    @staticmethod
    def delete(question_id):
        db = get_db()
        db.questions.delete_one({'_id': ObjectId(question_id)})

class Exam:
    """试卷模型"""
    @staticmethod
    def create(**kwargs):
        db = get_db()
        exam = {
            'title': kwargs['title'],
            'description': kwargs.get('description', ''),
            'questions': kwargs.get('questions', []),
            'total_points': kwargs.get('total_points', 100),
            'time_limit': kwargs.get('time_limit', 1800),
            'difficulty': kwargs.get('difficulty', 'easy'),
            'category': kwargs.get('category', 'mixed'),
            'created_by': kwargs['created_by'],
            'is_published': kwargs.get('is_published', False),
            'created_at': datetime.now()
        }
        result = db.exams.insert_one(exam)
        exam['_id'] = result.inserted_id
        return exam

    @staticmethod
    def find_by_id(exam_id):
        db = get_db()
        return db.exams.find_one({'_id': ObjectId(exam_id)})

    @staticmethod
    def find_all(category=None, is_published=True, page=1, per_page=20):
        db = get_db()
        query = {'is_published': is_published}
        if category:
            query['category'] = category

        skip = (page - 1) * per_page
        return list(db.exams.find(query).skip(skip).limit(per_page))

    @staticmethod
    def update(exam_id, **kwargs):
        db = get_db()
        db.exams.update_one(
            {'_id': ObjectId(exam_id)},
            {'$set': kwargs}
        )

    @staticmethod
    def delete(exam_id):
        db = get_db()
        db.exams.delete_one({'_id': ObjectId(exam_id)})

class QuizRecord:
    """答题记录模型"""
    @staticmethod
    def create(user_id, exam_id, answers, score, total_time):
        db = get_db()
        record = {
            'user_id': user_id,
            'exam_id': exam_id,
            'answers': answers,
            'score': score,
            'total_time': total_time,
            'started_at': datetime.now(),
            'completed_at': datetime.now()
        }
        result = db.quiz_records.insert_one(record)
        record['_id'] = result.inserted_id

        # 更新用户总分
        User.update_score(user_id, score)

        return record

    @staticmethod
    def find_by_user(user_id, page=1, per_page=20):
        db = get_db()
        skip = (page - 1) * per_page
        return list(db.quiz_records.find({'user_id': user_id})
                   .sort('completed_at', DESCENDING)
                   .skip(skip).limit(per_page))

    @staticmethod
    def find_by_exam(exam_id, page=1, per_page=20):
        db = get_db()
        skip = (page - 1) * per_page
        return list(db.quiz_records.find({'exam_id': exam_id})
                   .sort('score', DESCENDING)
                   .skip(skip).limit(per_page))

class Ranking:
    """排行榜模型"""
    @staticmethod
    def get_top(limit=100):
        db = get_db()
        pipeline = [
            {'$sort': {'total_score': -1}},
            {'$limit': limit},
            {'$lookup': {
                'from': 'users',
                'localField': 'user_id',
                'foreignField': '_id',
                'as': 'user_info'
            }}
        ]
        return list(db.rankings.aggregate(pipeline))

    @staticmethod
    def update_ranking(user_id, score):
        db = get_db()
        month = datetime.now().strftime('%Y-%m')

        db.rankings.update_one(
            {'user_id': user_id, 'month': month},
            {
                '$inc': {'total_score': score, 'quiz_count': 1},
                '$set': {'updated_at': datetime.now()}
            },
            upsert=True
        )
