"""
答题相关路由
"""
from flask import Blueprint, request, jsonify, g
from bson import ObjectId
from datetime import datetime
import random
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models import get_db, to_dict, Exam, QuizRecord, User
from utils.decorators import login_required

quiz_bp = Blueprint('quiz', __name__)

@quiz_bp.route('/exams', methods=['GET'])
@login_required
def get_available_exams():
    """获取可答题的试卷列表"""
    db = get_db()

    category = request.args.get('category')
    difficulty = request.args.get('difficulty')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    query = {'is_published': True}
    if category:
        query['category'] = category
    if difficulty:
        query['difficulty'] = difficulty

    skip = (page - 1) * per_page
    total = db.exams.count_documents(query)
    exams = list(db.exams.find(query).skip(skip).limit(per_page))

    # 检查用户是否已完成这些试卷
    exam_ids = [str(e['_id']) for e in exams]
    completed = db.quiz_records.find({
        'user_id': g.user_id,
        'exam_id': {'$in': exam_ids}
    })
    completed_ids = {r['exam_id'] for r in completed}

    # 添加完成状态
    for exam in exams:
        exam['is_completed'] = str(exam['_id']) in completed_ids

    return jsonify({
        'success': True,
        'data': {
            'exams': [to_dict(e) for e in exams],
            'total': total,
            'page': page,
            'per_page': per_page
        }
    })

@quiz_bp.route('/exams/<exam_id>', methods=['GET'])
@login_required
def get_exam_detail(exam_id):
    """获取试卷详情（答题用，不包含正确答案）"""
    db = get_db()
    exam = db.exams.find_one({'_id': ObjectId(exam_id), 'is_published': True})

    if not exam:
        return jsonify({'error': 'Exam not found or not published'}), 404

    # 获取题目信息（移除正确答案）
    question_ids = [ObjectId(qid) for qid in exam['questions']]
    questions = list(db.questions.find({'_id': {'$in': question_ids}}))

    # 随机打乱选项顺序（防作弊）
    processed_questions = []
    for q in questions:
        q_dict = to_dict(q)
        # 移除正确答案信息
        q_dict.pop('answer', None)
        for opt in q_dict.get('options', []):
            opt.pop('is_correct', None)

        # 打乱选项顺序
        if q_dict.get('options'):
            random.shuffle(q_dict['options'])

        processed_questions.append(q_dict)

    # 按原顺序排列
    question_map = {str(q['_id']): q for q in processed_questions}
    ordered_questions = [question_map.get(qid) for qid in exam['questions'] if qid in question_map]

    exam_dict = to_dict(exam)
    exam_dict['questions'] = ordered_questions

    return jsonify({
        'success': True,
        'data': exam_dict
    })

@quiz_bp.route('/start', methods=['POST'])
@login_required
def start_quiz():
    """开始答题"""
    data = request.get_json()
    exam_id = data.get('exam_id')

    if not exam_id:
        return jsonify({'error': 'exam_id is required'}), 400

    db = get_db()

    # 检查试卷是否存在且已发布
    exam = db.exams.find_one({'_id': ObjectId(exam_id), 'is_published': True})
    if not exam:
        return jsonify({'error': 'Exam not found or not published'}), 404

    # 检查是否已完成
    existing = db.quiz_records.find_one({
        'user_id': g.user_id,
        'exam_id': exam_id
    })

    if existing:
        return jsonify({
            'error': 'You have already completed this exam',
            'record_id': str(existing['_id'])
        }), 400

    return jsonify({
        'success': True,
        'data': {
            'exam_id': exam_id,
            'title': exam['title'],
            'time_limit': exam['time_limit'],
            'total_points': exam['total_points'],
            'question_count': len(exam['questions']),
            'started_at': datetime.now().isoformat()
        }
    })

@quiz_bp.route('/submit', methods=['POST'])
@login_required
def submit_quiz():
    """提交答案"""
    data = request.get_json()
    exam_id = data.get('exam_id')
    answers = data.get('answers', {})
    start_time = data.get('start_time')

    if not exam_id or not answers:
        return jsonify({'error': 'exam_id and answers are required'}), 400

    db = get_db()

    exam = db.exams.find_one({'_id': ObjectId(exam_id), 'is_published': True})
    if not exam:
        return jsonify({'error': 'Exam not found'}), 404

    # 获取题目信息
    question_ids = [ObjectId(qid) for qid in answers.keys()]
    questions = list(db.questions.find({'_id': {'$in': question_ids}}))

    # 计算得分
    total_score = 0
    processed_answers = []

    for q in questions:
        qid = str(q['_id'])
        user_answer = answers.get(qid, '')
        correct_answer = q['answer']
        is_correct = str(user_answer).strip().upper() == str(correct_answer).strip().upper()

        points = q.get('points', 10) if is_correct else 0
        total_score += points

        processed_answers.append({
            'question_id': qid,
            'user_answer': user_answer,
            'correct_answer': correct_answer,
            'is_correct': is_correct,
            'points': points,
            'explanation': q.get('explanation', '')
        })

    # 计算用时
    total_time = 0
    if start_time:
        try:
            start = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            total_time = int((datetime.now() - start).total_seconds())
        except:
            pass

    # 保存答题记录
    record = QuizRecord.create(
        user_id=g.user_id,
        exam_id=exam_id,
        answers=processed_answers,
        score=total_score,
        total_time=total_time
    )

    # 计算排名
    higher_scores = db.quiz_records.count_documents({
        'exam_id': exam_id,
        'score': {'$gt': total_score}
    })
    rank = higher_scores + 1

    return jsonify({
        'success': True,
        'data': {
            'record_id': str(record['_id']),
            'score': total_score,
            'total_points': exam['total_points'],
            'total_time': total_time,
            'rank': rank,
            'correct_count': sum(1 for a in processed_answers if a['is_correct']),
            'total_questions': len(processed_answers),
            'answers': processed_answers
        }
    })

@quiz_bp.route('/result/<record_id>', methods=['GET'])
@login_required
def get_result(record_id):
    """获取答题结果"""
    db = get_db()

    record = db.quiz_records.find_one({
        '_id': ObjectId(record_id),
        'user_id': g.user_id
    })

    if not record:
        return jsonify({'error': 'Record not found'}), 404

    exam = db.exams.find_one({'_id': ObjectId(record['exam_id'])})

    return jsonify({
        'success': True,
        'data': {
            'record': to_dict(record),
            'exam_title': exam['title'] if exam else 'Unknown'
        }
    })

@quiz_bp.route('/history', methods=['GET'])
@login_required
def get_history():
    """获取答题历史"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    records = QuizRecord.find_by_user(g.user_id, page=page, per_page=per_page)

    db = get_db()
    exam_ids = list(set([r['exam_id'] for r in records]))
    exams = {str(e['_id']): e for e in db.exams.find({'_id': {'$in': [ObjectId(eid) for eid in exam_ids]}})}

    for record in records:
        exam = exams.get(record['exam_id'])
        record['exam_title'] = exam['title'] if exam else 'Unknown'

    return jsonify({
        'success': True,
        'data': [to_dict(r) for r in records]
    })

@quiz_bp.route('/rankings', methods=['GET'])
@login_required
def get_rankings():
    """获取排行榜"""
    db = get_db()
    rank_type = request.args.get('type', 'total')
    limit = request.args.get('limit', 100, type=int)

    if rank_type == 'total':
        pipeline = [
            {'$sort': {'total_score': -1}},
            {'$limit': limit}
        ]

        rankings = list(db.users.aggregate(pipeline))

        result = []
        for idx, r in enumerate(rankings):
            result.append({
                'rank': idx + 1,
                'user_id': str(r['_id']),
                'nickname': r.get('nickname', 'Anonymous'),
                'avatar': r.get('avatar', ''),
                'level': r.get('level', 1),
                'score': r.get('total_score', 0),
                'quiz_count': r.get('quiz_count', 0)
            })
    else:
        from datetime import datetime
        month = datetime.now().strftime('%Y-%m')

        pipeline = [
            {'$match': {'month': month}},
            {'$sort': {'total_score': -1}},
            {'$limit': limit}
        ]

        rankings = list(db.rankings.aggregate(pipeline))

        result = []
        for idx, r in enumerate(rankings):
            user = db.users.find_one({'_id': ObjectId(r['user_id'])})
            result.append({
                'rank': idx + 1,
                'user_id': str(r['user_id']),
                'nickname': user.get('nickname', 'Anonymous') if user else 'Anonymous',
                'avatar': user.get('avatar', '') if user else '',
                'level': user.get('level', 1) if user else 1,
                'score': r['total_score'],
                'quiz_count': r.get('quiz_count', 0)
            })

    # 获取用户自己的排名
    my_rank = None
    for r in result:
        if r['user_id'] == g.user_id:
            my_rank = r
            break

    return jsonify({
        'success': True,
        'data': {
            'rankings': result,
            'my_rank': my_rank
        }
    })

@quiz_bp.route('/levels', methods=['GET'])
@login_required
def get_level_info():
    """获取等级信息"""
    db = get_db()
    user = db.users.find_one({'_id': ObjectId(g.user_id)})

    levels = [
        {'level': 1, 'title': '编程小白', 'min_score': 0},
        {'level': 2, 'title': '代码学徒', 'min_score': 100},
        {'level': 3, 'title': '算法新手', 'min_score': 300},
        {'level': 4, 'title': '编程达人', 'min_score': 600},
        {'level': 5, 'title': '代码大师', 'min_score': 1000},
        {'level': 6, 'title': '算法专家', 'min_score': 1500},
        {'level': 7, 'title': '编程王者', 'min_score': 2500}
    ]

    current_level = user.get('level', 1)
    current_score = user.get('total_score', 0)

    next_level = None
    for level in levels:
        if level['level'] == current_level + 1:
            next_level = level
            break

    return jsonify({
        'success': True,
        'data': {
            'current_level': current_level,
            'current_title': levels[current_level - 1]['title'] if current_level <= len(levels) else '未知',
            'current_score': current_score,
            'next_level': next_level,
            'progress_percent': min(100, int(current_score / next_level['min_score'] * 100)) if next_level else 100,
            'all_levels': levels
        }
    })
