"""
数据库初始化脚本
创建示例题目和试卷
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from datetime import datetime
from models import Database, get_db
from bson import ObjectId

def init_database():
    """初始化数据库并添加示例数据"""
    print("=" * 50)
    print("初始化数据库...")
    print("=" * 50)

    db_instance = Database()
    db = db_instance.connect()

    # 清空旧数据
    db.questions.delete_many({})
    db.exams.delete_many({})

    print("已清空旧数据")

    # 添加示例题目
    sample_questions = [
        # Python 题目
        {
            "_id": ObjectId(),
            "title": "Python中print()函数的作用是什么？",
            "type": "single",
            "category": "python",
            "difficulty": 1,
            "options": [
                {"id": "A", "text": "获取用户输入"},
                {"id": "B", "text": "在控制台输出内容", "is_correct": True},
                {"id": "C", "text": "定义变量"},
                {"id": "D", "text": "创建循环"}
            ],
            "answer": "B",
            "explanation": "print()是Python的内置函数，用于将内容输出到控制台。",
            "code_snippet": "",
            "points": 10,
            "time_limit": 30,
            "created_at": datetime.now()
        },
        {
            "_id": ObjectId(),
            "title": "以下代码的输出结果是？",
            "type": "code_read",
            "category": "python",
            "difficulty": 2,
            "options": [
                {"id": "A", "text": "0 1 2"},
                {"id": "B", "text": "0 2 4", "is_correct": True},
                {"id": "C", "text": "1 2 3"},
                {"id": "D", "text": "2 4 6"}
            ],
            "answer": "B",
            "explanation": "range(3)生成0,1,2，乘以2后得到0,2,4",
            "code_snippet": "for i in range(3):\n    print(i * 2)",
            "points": 15,
            "time_limit": 45,
            "created_at": datetime.now()
        },
        {
            "_id": ObjectId(),
            "title": "Python中的列表用哪种括号表示？",
            "type": "single",
            "category": "python",
            "difficulty": 1,
            "options": [
                {"id": "A", "text": "() 圆括号"},
                {"id": "B", "text": "[] 方括号", "is_correct": True},
                {"id": "C", "text": "{} 花括号"},
                {"id": "D", "text": "<> 尖括号"}
            ],
            "answer": "B",
            "explanation": "Python中列表使用方括号[]表示，例如：[1, 2, 3]",
            "code_snippet": "my_list = [1, 2, 3]",
            "points": 10,
            "time_limit": 20,
            "created_at": datetime.now()
        },
        {
            "_id": ObjectId(),
            "title": "len([1, 2, 3, 4, 5]) 的返回值是？",
            "type": "fill",
            "category": "python",
            "difficulty": 1,
            "options": [],
            "answer": "5",
            "explanation": "len()函数返回列表中元素的个数，这个列表有5个元素。",
            "code_snippet": "",
            "points": 10,
            "time_limit": 20,
            "created_at": datetime.now()
        },

        # Scratch 题目
        {
            "_id": ObjectId(),
            "title": "Scratch中，点击绿旗会触发哪个积木？",
            "type": "single",
            "category": "scratch",
            "difficulty": 1,
            "options": [
                {"id": "A", "text": "当角色被点击"},
                {"id": "B", "text": "当绿旗被点击", "is_correct": True},
                {"id": "C", "text": "当接收到消息"},
                {"id": "D", "text": "当按下空格键"}
            ],
            "answer": "B",
            "explanation": "绿旗是Scratch程序的启动标志，点击绿旗会触发'当绿旗被点击'积木。",
            "code_snippet": "",
            "points": 10,
            "time_limit": 20,
            "created_at": datetime.now()
        },
        {
            "_id": ObjectId(),
            "title": "Scratch中的'重复执行10次'属于什么结构？",
            "type": "single",
            "category": "scratch",
            "difficulty": 2,
            "options": [
                {"id": "A", "text": "顺序结构"},
                {"id": "B", "text": "选择结构"},
                {"id": "C", "text": "循环结构", "is_correct": True},
                {"id": "D", "text": "分支结构"}
            ],
            "answer": "C",
            "explanation": "'重复执行'是典型的循环结构，用于重复执行某段代码。",
            "code_snippet": "",
            "points": 15,
            "time_limit": 30,
            "created_at": datetime.now()
        },
        {
            "_id": ObjectId(),
            "title": "在Scratch中，要让小猫向右移动100步，应该使用哪个积木？",
            "type": "single",
            "category": "scratch",
            "difficulty": 1,
            "options": [
                {"id": "A", "text": "移动10步"},
                {"id": "B", "text": "移动100步", "is_correct": True},
                {"id": "C", "text": "将x坐标增加100"},
                {"id": "D", "text": "将y坐标增加100"}
            ],
            "answer": "B",
            "explanation": "'移动100步'积木可以让角色向当前面向的方向移动100步。",
            "code_snippet": "",
            "points": 10,
            "time_limit": 25,
            "created_at": datetime.now()
        },

        # C++ 题目
        {
            "_id": ObjectId(),
            "title": "C++中，int类型变量a的声明正确的是？",
            "type": "single",
            "category": "cpp",
            "difficulty": 1,
            "options": [
                {"id": "A", "text": "int a;", "is_correct": True},
                {"id": "B", "text": "integer a;"},
                {"id": "C", "text": "var a;"},
                {"id": "D", "text": "a int;"}
            ],
            "answer": "A",
            "explanation": "C++中使用'int 变量名;'的格式声明整型变量。",
            "code_snippet": "",
            "points": 10,
            "time_limit": 20,
            "created_at": datetime.now()
        },
        {
            "_id": ObjectId(),
            "title": "C++程序的入口函数是？",
            "type": "single",
            "category": "cpp",
            "difficulty": 1,
            "options": [
                {"id": "A", "text": "start()"},
                {"id": "B", "text": "run()"},
                {"id": "C", "text": "main()", "is_correct": True},
                {"id": "D", "text": "begin()"}
            ],
            "answer": "C",
            "explanation": "main()函数是C++程序的执行入口，程序从这里开始执行。",
            "code_snippet": "int main() {\n    return 0;\n}",
            "points": 10,
            "time_limit": 20,
            "created_at": datetime.now()
        },
        {
            "_id": ObjectId(),
            "title": "C++中使用什么符号表示单行注释？",
            "type": "single",
            "category": "cpp",
            "difficulty": 1,
            "options": [
                {"id": "A", "text": "//", "is_correct": True},
                {"id": "B", "text": "/*"},
                {"id": "C", "text": "#"},
                {"id": "D", "text": "'"}
            ],
            "answer": "A",
            "explanation": "// 用于单行注释，/* */ 用于多行注释。",
            "code_snippet": "// 这是单行注释\nint x = 5;",
            "points": 10,
            "time_limit": 20,
            "created_at": datetime.now()
        }
    ]

    # 插入题目
    db.questions.insert_many(sample_questions)
    print(f"已插入 {len(sample_questions)} 道题目")

    # 创建示例试卷
    python_questions = [str(q["_id"]) for q in sample_questions if q["category"] == "python"]
    scratch_questions = [str(q["_id"]) for q in sample_questions if q["category"] == "scratch"]
    cpp_questions = [str(q["_id"]) for q in sample_questions if q["category"] == "cpp"]

    sample_exams = [
        {
            "_id": ObjectId(),
            "title": "Python入门测试",
            "description": "测试Python基础知识，包括变量、循环、列表等概念",
            "questions": python_questions,
            "total_points": 45,
            "time_limit": 600,
            "difficulty": "easy",
            "category": "python",
            "is_published": True,
            "created_at": datetime.now()
        },
        {
            "_id": ObjectId(),
            "title": "Scratch基础测验",
            "description": "Scratch图形化编程基础概念测试",
            "questions": scratch_questions,
            "total_points": 35,
            "time_limit": 480,
            "difficulty": "easy",
            "category": "scratch",
            "is_published": True,
            "created_at": datetime.now()
        },
        {
            "_id": ObjectId(),
            "title": "C++入门测试",
            "description": "C++基础语法测试，包括变量声明、main函数等",
            "questions": cpp_questions,
            "total_points": 30,
            "time_limit": 450,
            "difficulty": "easy",
            "category": "cpp",
            "is_published": True,
            "created_at": datetime.now()
        }
    ]

    db.exams.insert_many(sample_exams)
    print(f"已插入 {len(sample_exams)} 套试卷")

    print("\n" + "=" * 50)
    print("数据库初始化完成！")
    print("=" * 50)
    print("\n可用试卷：")
    for exam in sample_exams:
        print(f"  - {exam['title']} ({exam['category']})")

if __name__ == '__main__':
    init_database()
