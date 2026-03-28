# -*- coding: utf-8 -*-
"""
初始化数据库示例数据
"""
import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pymongo import MongoClient
from datetime import datetime
from config import config

# 连接数据库
env = os.environ.get('FLASK_ENV', 'development')
cfg = config[env]
client = MongoClient(cfg.MONGODB_URI)
db = client.get_database()

def init_database():
    """初始化数据库和示例数据"""
    print("开始初始化数据库...")

    # 清空现有数据（可选，如需保留请注释掉）
    db.users.delete_many({})
    db.questions.delete_many({})
    db.exams.delete_many({})
    db.quiz_records.delete_many({})
    db.rankings.delete_many({})
    print("已清空旧数据")

    # 1. 创建示例题目
    questions = [
        # Scratch 题目
        {
            "_id": "q001",
            "type": "single",
            "category": "scratch",
            "difficulty": 1,
            "title": "Scratch中，哪个积木可以让角色移动10步？",
            "options": [
                {"id": "A", "text": "移动10步"},
                {"id": "B", "text": "旋转10度"},
                {"id": "C", "text": "改变x坐标10"},
                {"id": "D", "text": "改变y坐标10"}
            ],
            "correct_answer": "A",
            "explanation": "移动10步积木是蓝色的运动积木，可以让角色朝当前方向移动指定步数。",
            "points": 10,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "_id": "q002",
            "type": "judge",
            "category": "scratch",
            "difficulty": 1,
            "title": "Scratch中的循环积木可以重复执行代码块。",
            "correct_answer": "true",
            "explanation": "是的，重复执行积木（循环）可以让代码块重复运行指定次数或无限循环。",
            "points": 10,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "_id": "q003",
            "type": "single",
            "category": "scratch",
            "difficulty": 2,
            "title": "以下哪个积木可以让角色说你好2秒？",
            "options": [
                {"id": "A", "text": "思考"},
                {"id": "B", "text": "说2秒"},
                {"id": "C", "text": "播放声音"},
                {"id": "D", "text": "广播消息"}
            ],
            "correct_answer": "B",
            "explanation": "说2秒积木是紫色的外观积木，可以让角色显示气泡文字指定秒数。",
            "points": 15,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        # Python 题目
        {
            "_id": "q004",
            "type": "single",
            "category": "python",
            "difficulty": 1,
            "title": "Python中，print()函数的作用是什么？",
            "options": [
                {"id": "A", "text": "打印文档"},
                {"id": "B", "text": "在屏幕上输出内容"},
                {"id": "C", "text": "绘制图形"},
                {"id": "D", "text": "播放音乐"}
            ],
            "correct_answer": "B",
            "explanation": "print()函数用于在控制台/屏幕上输出指定的内容。",
            "points": 10,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "_id": "q005",
            "type": "code_read",
            "category": "python",
            "difficulty": 2,
            "title": "以下代码的输出结果是什么？",
            "code_snippet": "x = 5\ny = 3\nprint(x + y)",
            "options": [
                {"id": "A", "text": "53"},
                {"id": "B", "text": "8"},
                {"id": "C", "text": "15"},
                {"id": "D", "text": "x + y"}
            ],
            "correct_answer": "B",
            "explanation": "x=5, y=3, x+y=8，所以输出结果是8。",
            "points": 20,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "_id": "q006",
            "type": "fill",
            "category": "python",
            "difficulty": 2,
            "title": "Python中用于获取用户输入的函数是input()。",
            "correct_answer": "input",
            "explanation": "input()函数用于接收用户的键盘输入。",
            "points": 15,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        # C++ 题目
        {
            "_id": "q007",
            "type": "single",
            "category": "cpp",
            "difficulty": 1,
            "title": "C++程序的主函数名称是什么？",
            "options": [
                {"id": "A", "text": "main"},
                {"id": "B", "text": "start"},
                {"id": "C", "text": "begin"},
                {"id": "D", "text": "run"}
            ],
            "correct_answer": "A",
            "explanation": "C++程序的入口是main()函数。",
            "points": 10,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "_id": "q008",
            "type": "judge",
            "category": "cpp",
            "difficulty": 2,
            "title": "C++中，int类型变量可以存储小数。",
            "correct_answer": "false",
            "explanation": "int类型只能存储整数，存储小数需要使用float或double类型。",
            "points": 15,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "_id": "q009",
            "type": "single",
            "category": "cpp",
            "difficulty": 2,
            "title": "以下哪个是C++的输出语句？",
            "options": [
                {"id": "A", "text": "printf()"},
                {"id": "B", "text": "cout"},
                {"id": "C", "text": "print()"},
                {"id": "D", "text": "echo"}
            ],
            "correct_answer": "B",
            "explanation": "C++使用cout进行输出，printf()是C语言的输出函数。",
            "points": 15,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "_id": "q010",
            "type": "code_read",
            "category": "cpp",
            "difficulty": 3,
            "title": "以下C++代码的输出是什么？",
            "code_snippet": "#include iostream\nusing namespace std;\nint main() {\n    for(int i=0; i<3; i++) {\n        cout << i;\n    }\n    return 0;\n}",
            "options": [
                {"id": "A", "text": "012"},
                {"id": "B", "text": "123"},
                {"id": "C", "text": "0123"},
                {"id": "D", "text": "0 1 2"}
            ],
            "correct_answer": "A",
            "explanation": "循环从i=0开始，i<3，所以输出0、1、2，没有空格分隔。",
            "points": 25,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
    ]

    db.questions.insert_many(questions)
    print(f"已创建 {len(questions)} 道题目")

    # 2. 创建示例试卷
    exams = [
        {
            "_id": "exam001",
            "title": "Scratch入门测试",
            "description": "测试你对Scratch基础知识的掌握程度",
            "category": "scratch",
            "difficulty": 1,
            "questions": ["q001", "q002", "q003"],
            "question_count": 3,
            "total_points": 35,
            "time_limit": 600,  # 10分钟
            "created_by": "admin",
            "is_active": True,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "_id": "exam002",
            "title": "Python基础测验",
            "description": "Python编程语言基础知识测试",
            "category": "python",
            "difficulty": 1,
            "questions": ["q004", "q005", "q006"],
            "question_count": 3,
            "total_points": 45,
            "time_limit": 900,  # 15分钟
            "created_by": "admin",
            "is_active": True,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "_id": "exam003",
            "title": "C++编程挑战",
            "description": "C++语言基础与进阶题目",
            "category": "cpp",
            "difficulty": 2,
            "questions": ["q007", "q008", "q009", "q010"],
            "question_count": 4,
            "total_points": 65,
            "time_limit": 1200,  # 20分钟
            "created_by": "admin",
            "is_active": True,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
    ]

    db.exams.insert_many(exams)
    print(f"已创建 {len(exams)} 份试卷")

    # 3. 创建默认教师账号
    teacher = {
        "openid": "teacher_demo",
        "nickname": "演示教师",
        "avatar": "",
        "role": "teacher",
        "grade": "",
        "school": "",
        "total_score": 0,
        "level": 1,
        "is_active": True,
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }

    # 检查是否已存在
    if not db.users.find_one({"openid": "teacher_demo"}):
        db.users.insert_one(teacher)
        print("已创建演示教师账号")

    print("\n数据库初始化完成！")
    print("可以开始使用了~")

if __name__ == '__main__':
    init_database()
