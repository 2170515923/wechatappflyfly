"""
教师端路由 - 题目和试卷管理
"""
from flask import Blueprint, request, jsonify, g
from bson import ObjectId
from datetime import datetime
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models import get_db, to_dict, Question, Exam
from utils.decorators import login_required, teacher_required

teacher_bp = Blueprint('teacher', __name__)

# ========== 题目管理 ==========

@teacher_bp.route('/questions', methods=['GET'])
@teacher_required
def get_questions():
    """
    获取题目列表（支持分页和筛选）
    """
    db = get_db()

    # 获取查询参数
    category = request.args.get('category')
    difficulty = request.args.get('difficulty', type=int)
    question_type = request.args.get('type')
    keyword = request.args.get('keyword', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    # 构建查询条件
    query = {}
    if category:
        query['category'] = category
    if difficulty:
        query['difficulty'] = difficulty
    if question_type:
        query['type'] = question_type
    if keyword:
        query['$or'] = [
            {'title': {'$regex': keyword, '$options': 'i'}},
            {'explanation': {'$regex': keyword, '$options': 'i'}}
        ]

    # 只查看自己创建或公开题目
    query['$or'] = [
        {'created_by': g.user_id},
        {'is_public': True}
    ]

    # 查询数据
    skip = (page - 1) * per_page
    total = db.questions.count_documents(query)
    questions = list(db.questions.find(query).skip(skip).limit(per_page))

    return jsonify({
        'success': True,
        'data': {
            'questions': [to_dict(q) for q in questions],
            'total': total,
            'page': page,
            'per_page': per_page,
            'total_pages': (total + per_page - 1) // per_page
        }
    })

@teacher_bp.route('/questions', methods=['POST'])
@teacher_required
def create_question():
    """
    创建新题目
    """
    data = request.get_json()

    # 验证必填字段
    required_fields = ['title', 'type', 'category', 'answer']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400

    try:
        question_data = {
            'title': data['title'],
            'type': data['type'],
            'category': data['category'],
            'difficulty': data.get('difficulty', 1),
            'options': data.get('options', []),
            'answer': data['answer'],
            'explanation': data.get('explanation', ''),
            'code_snippet': data.get('code_snippet', ''),
            'language': data.get('language', ''),
            'scratch_image': data.get('scratch_image', ''),
            'points': data.get('points', 10),
            'time_limit': data.get('time_limit', 60),
            'created_by': g.user_id,
            'is_public': data.get('is_public', False),
            'created_at': datetime.now()
        }

        question = Question.create(**question_data)

        return jsonify({
            'success': True,
            'data': to_dict(question)
        })

    except Exception as e:
        return jsonify({'error': 'Failed to create question', 'message': str(e)}), 500

@teacher_bp.route('/questions/<question_id>', methods=['GET'])
@teacher_required
def get_question(question_id):
    """
    获取单个题目详情
    """
    db = get_db()
    question = db.questions.find_one({'_id': ObjectId(question_id)})

    if not question:
        return jsonify({'error': 'Question not found'}), 404

    return jsonify({
        'success': True,
        'data': to_dict(question)
    })

@teacher_bp.route('/questions/<question_id>', methods=['PUT'])
@teacher_required
def update_question(question_id):
    """
    更新题目
    """
    db = get_db()

    # 检查题目是否存在
    question = db.questions.find_one({'_id': ObjectId(question_id)})
    if not question:
        return jsonify({'error': 'Question not found'}), 404

    # 检查权限（只能修改自己创建的题目）
    if str(question['created_by']) != g.user_id and g.user['role'] != 'admin':
        return jsonify({'error': 'Permission denied'}), 403

    data = request.get_json()

    # 构建更新数据
    update_fields = [
        'title', 'type', 'category', 'difficulty', 'options',
        'answer', 'explanation', 'code_snippet', 'language',
        'scratch_image', 'points', 'time_limit', 'is_public'
    ]

    update_data = {'updated_at': datetime.now()}
    for field in update_fields:
        if field in data:
            update_data[field] = data[field]

    db.questions.update_one(
        {'_id': ObjectId(question_id)},
        {'$set': update_data}
    )

    # 返回更新后的题目
    updated = db.questions.find_one({'_id': ObjectId(question_id)})

    return jsonify({
        'success': True,
        'data': to_dict(updated)
    })

@teacher_bp.route('/questions/<question_id>', methods=['DELETE'])
@teacher_required
def delete_question(question_id):
    """
    删除题目
    """
    db = get_db()

    # 检查题目是否存在
    question = db.questions.find_one({'_id': ObjectId(question_id)})
    if not question:
        return jsonify({'error': 'Question not found'}), 404

    # 检查权限
    if str(question['created_by']) != g.user_id and g.user['role'] != 'admin':
        return jsonify({'error': 'Permission denied'}), 403

    # 检查题目是否已被试卷使用
    used_in_exams = db.exams.count_documents({'questions': question_id})
    if used_in_exams > 0:
        return jsonify({
            'error': 'Cannot delete question that is used in exams',
            'exam_count': used_in_exams
        }), 400

    db.questions.delete_one({'_id': ObjectId(question_id)})

    return jsonify({
        'success': True,
        'message': 'Question deleted successfully'
    })

@teacher_bp.route('/questions/batch', methods=['POST'])
@teacher_required
def batch_import_questions():
    """
    批量导入题目
    支持JSON格式数组
    """
    data = request.get_json()
    questions = data.get('questions', [])

    if not questions:
        return jsonify({'error': 'No questions provided'}), 400

    db = get_db()
    imported_count = 0
    errors = []

    for idx, q in enumerate(questions):
        try:
            q['created_by'] = g.user_id
            q['created_at'] = datetime.now()
            db.questions.insert_one(q)
            imported_count += 1
        except Exception as e:
            errors.append({'index': idx, 'error': str(e)})

    return jsonify({
        'success': True,
        'data': {
            'imported_count': imported_count,
            'total': len(questions),
            'errors': errors
        }
    })

# ========== 试卷管理 ==========

@teacher_bp.route('/exams', methods=['GET'])
@teacher_required
def get_exams():
    """
    获取试卷列表
    """
    db = get_db()

    category = request.args.get('category')
    is_published = request.args.get('is_published')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    query = {}
    if category:
        query['category'] = category
    if is_published is not None:
        query['is_published'] = is_published.lower() == 'true'

    # 教师只能看到自己创建的试卷
    if g.user['role'] != 'admin':
        query['created_by'] = g.user_id

    skip = (page - 1) * per_page
    total = db.exams.count_documents(query)
    exams = list(db.exams.find(query).skip(skip).limit(per_page))

    return jsonify({
        'success': True,
        'data': {
            'exams': [to_dict(e) for e in exams],
            'total': total,
            'page': page,
            'per_page': per_page
        }
    })

@teacher_bp.route('/exams', methods=['POST'])
@teacher_required
def create_exam():
    """
    创建新试卷
    """
    data = request.get_json()

    required_fields = ['title', 'questions']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400

    try:
        exam_data = {
            'title': data['title'],
            'description': data.get('description', ''),
            'questions': data['questions'],
            'total_points': data.get('total_points', 100),
            'time_limit': data.get('time_limit', 1800),
            'difficulty': data.get('difficulty', 'easy'),
            'category': data.get('category', 'mixed'),
            'created_by': g.user_id,
            'is_published': data.get('is_published', False),
            'created_at': datetime.now()
        }

        exam = Exam.create(**exam_data)

        return jsonify({
            'success': True,
            'data': to_dict(exam)
        })

    except Exception as e:
        return jsonify({'error': 'Failed to create exam', 'message': str(e)}), 500

@teacher_bp.route('/exams/<exam_id>', methods=['GET'])
@teacher_required
def get_exam(exam_id):
    """
    获取试卷详情（包含完整题目信息）
    """
    db = get_db()
    exam = db.exams.find_one({'_id': ObjectId(exam_id)})

    if not exam:
        return jsonify({'error': 'Exam not found'}), 404

    # 检查权限
    if str(exam['created_by']) != g.user_id and g.user['role'] != 'admin':
        return jsonify({'error': 'Permission denied'}), 403

    # 获取完整题目信息
    question_ids = [ObjectId(qid) for qid in exam['questions']]
    questions = list(db.questions.find({'_id': {'$in': question_ids}}))

    exam_dict = to_dict(exam)
    exam_dict['questions_detail'] = [to_dict(q) for q in questions]

    return jsonify({
        'success': True,
        'data': exam_dict
    })

@teacher_bp.route('/exams/<exam_id>', methods=['PUT'])
@teacher_required
def update_exam(exam_id):
    """
    更新试卷
    """
    db = get_db()

    exam = db.exams.find_one({'_id': ObjectId(exam_id)})
    if not exam:
        return jsonify({'error': 'Exam not found'}), 404

    if str(exam['created_by']) != g.user_id and g.user['role'] != 'admin':
        return jsonify({'error': 'Permission denied'}), 403

    data = request.get_json()

    update_fields = [
        'title', 'description', 'questions', 'total_points',
        'time_limit', 'difficulty', 'category', 'is_published'
    ]

    update_data = {'updated_at': datetime.now()}
    for field in update_fields:
        if field in data:
            update_data[field] = data[field]

    db.exams.update_one(
        {'_id': ObjectId(exam_id)},
        {'$set': update_data}
    )

    updated = db.exams.find_one({'_id': ObjectId(exam_id)})

    return jsonify({
        'success': True,
        'data': to_dict(updated)
    })

@teacher_bp.route('/exams/<exam_id>', methods=['DELETE'])
@teacher_required
def delete_exam(exam_id):
    """
    删除试卷
    """
    db = get_db()

    exam = db.exams.find_one({'_id': ObjectId(exam_id)})
    if not exam:
        return jsonify({'error': 'Exam not found'}), 404

    if str(exam['created_by']) != g.user_id and g.user['role'] != 'admin':
        return jsonify({'error': 'Permission denied'}), 403

    db.exams.delete_one({'_id': ObjectId(exam_id)})

    return jsonify({
        'success': True,
        'message': 'Exam deleted successfully'
    })

@teacher_bp.route('/exams/<exam_id>/publish', methods=['POST'])
@teacher_required
def publish_exam(exam_id):
    """
    发布试卷
    """
    db = get_db()

    exam = db.exams.find_one({'_id': ObjectId(exam_id)})
    if not exam:
        return jsonify({'error': 'Exam not found'}), 404

    if str(exam['created_by']) != g.user_id and g.user['role'] != 'admin':
        return jsonify({'error': 'Permission denied'}), 403

    db.exams.update_one(
        {'_id': ObjectId(exam_id)},
        {'$set': {'is_published': True, 'updated_at': datetime.now()}}
    )

    return jsonify({
        'success': True,
        'message': 'Exam published successfully'
    })

# ========== 统计信息 ==========

@teacher_bp.route('/stats', methods=['GET'])
@teacher_required
def get_stats():
    """
    获取教师统计数据
    """
    db = get_db()

    # 统计我创建的题目数量
    question_count = db.questions.count_documents({'created_by': g.user_id})

    # 统计我创建的试卷数量
    exam_count = db.exams.count_documents({'created_by': g.user_id})

    # 统计各分类题目数量
    category_stats = list(db.questions.aggregate([
        {'$match': {'created_by': g.user_id}},
        {'$group': {'_id': '$category', 'count': {'$sum': 1}}}
    ]))

    # 统计答题记录
    my_exams = list(db.exams.find({'created_by': g.user_id}))
    exam_ids = [str(e['_id']) for e in my_exams]

    quiz_count = db.quiz_records.count_documents({'exam_id': {'$in': exam_ids}})

    # 平均分统计
    avg_score = db.quiz_records.aggregate([
        {'$match': {'exam_id': {'$in': exam_ids}}},
        {'$group': {'_id': None, 'avg': {'$avg': '$score'}}}
    ])
    avg_score = list(avg_score)[0]['avg'] if avg_score else 0

    return jsonify({
        'success': True,
        'data': {
            'question_count': question_count,
            'exam_count': exam_count,
            'quiz_count': quiz_count,
            'average_score': round(avg_score, 2),
            'category_stats': {item['_id']: item['count'] for item in category_stats}
        }
    })
