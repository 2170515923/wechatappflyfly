// pages/quiz/quiz.js
const { get, post } = require('../../utils/request');

Page({
  data: {
    examId: null,
    exam: null,
    questions: [],
    currentIndex: 0,
    answers: {}, // {questionId: answer}
    timeLeft: 0,
    totalTime: 0,
    loading: true,
    submitted: false,
    timer: null,
    startTime: null
  },

  onLoad(options) {
    const examId = options.examId;
    if (!examId) {
      wx.showToast({ title: '试卷ID错误', icon: 'none' });
      wx.navigateBack();
      return;
    }

    this.setData({ examId });
    this.loadExam(examId);
  },

  onUnload() {
    // 清除计时器
    if (this.data.timer) {
      clearInterval(this.data.timer);
    }
  },

  // 加载试卷
  async loadExam(examId) {
    // 开发测试：模拟试卷数据
    const mockExams = {
      'exam001': {
        title: 'Scratch入门测试',
        time_limit: 600,
        questions: [
          {
            _id: 'q001',
            type: 'single',
            title: 'Scratch中，哪个积木可以让角色移动10步？',
            options: [
              { id: 'A', text: '移动10步' },
              { id: 'B', text: '旋转10度' },
              { id: 'C', text: '改变x坐标10' },
              { id: 'D', text: '改变y坐标10' }
            ],
            correct_answer: 'A'
          },
          {
            _id: 'q002',
            type: 'judge',
            title: 'Scratch中的循环积木可以重复执行代码块。',
            correct_answer: 'true'
          },
          {
            _id: 'q003',
            type: 'single',
            title: '以下哪个积木可以让角色说"你好"2秒？',
            options: [
              { id: 'A', text: '思考' },
              { id: 'B', text: '说...2秒' },
              { id: 'C', text: '播放声音' },
              { id: 'D', text: '广播消息' }
            ],
            correct_answer: 'B'
          }
        ]
      },
      'exam002': {
        title: 'Python基础测验',
        time_limit: 900,
        questions: [
          {
            _id: 'q004',
            type: 'single',
            title: 'Python中，print()函数的作用是什么？',
            options: [
              { id: 'A', text: '打印文档' },
              { id: 'B', text: '在屏幕上输出内容' },
              { id: 'C', text: '绘制图形' },
              { id: 'D', text: '播放音乐' }
            ],
            correct_answer: 'B'
          },
          {
            _id: 'q005',
            type: 'code_read',
            title: '以下代码的输出结果是什么？',
            code_snippet: 'x = 5\ny = 3\nprint(x + y)',
            options: [
              { id: 'A', text: '53' },
              { id: 'B', text: '8' },
              { id: 'C', text: '15' },
              { id: 'D', text: 'x + y' }
            ],
            correct_answer: 'B'
          },
          {
            _id: 'q006',
            type: 'fill',
            title: 'Python中用于获取用户输入的函数是______()。',
            correct_answer: 'input'
          }
        ]
      },
      'exam003': {
        title: 'C++编程挑战',
        time_limit: 1200,
        questions: [
          {
            _id: 'q007',
            type: 'single',
            title: 'C++程序的主函数名称是什么？',
            options: [
              { id: 'A', text: 'main' },
              { id: 'B', text: 'start' },
              { id: 'C', text: 'begin' },
              { id: 'D', text: 'run' }
            ],
            correct_answer: 'A'
          },
          {
            _id: 'q008',
            type: 'judge',
            title: 'C++中，int类型变量可以存储小数。',
            correct_answer: 'false'
          },
          {
            _id: 'q009',
            type: 'single',
            title: '以下哪个是C++的输出语句？',
            options: [
              { id: 'A', text: 'printf()' },
              { id: 'B', text: 'cout <<' },
              { id: 'C', text: 'print()' },
              { id: 'D', text: 'echo' }
            ],
            correct_answer: 'B'
          },
          {
            _id: 'q010',
            type: 'code_read',
            title: '以下C++代码的输出是什么？',
            code_snippet: '#include <iostream>\nusing namespace std;\nint main() {\n    for(int i=0; i<3; i++) {\n        cout << i;\n    }\n    return 0;\n}',
            options: [
              { id: 'A', text: '012' },
              { id: 'B', text: '123' },
              { id: 'C', text: '0123' },
              { id: 'D', text: '0 1 2' }
            ],
            correct_answer: 'A'
          }
        ]
      }
    };

    const exam = mockExams[examId] || mockExams['exam001'];

    this.setData({
      exam: exam,
      questions: exam.questions,
      timeLeft: exam.time_limit,
      totalTime: exam.time_limit,
      loading: false,
      startTime: new Date().toISOString()
    });

    // 开始计时
    this.startTimer();
  },

  // 开始计时
  startTimer() {
    const timer = setInterval(() => {
      const timeLeft = this.data.timeLeft - 1;
      this.setData({ timeLeft });

      if (timeLeft <= 0) {
        clearInterval(timer);
        wx.showToast({ title: '时间到！', icon: 'none' });
        this.submitQuiz();
      }
    }, 1000);

    this.setData({ timer });
  },

  // 格式化时间显示
  formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  },

  // 选择答案
  selectAnswer(e) {
    if (this.data.submitted) return;

    const { questionId, answer } = e.currentTarget.dataset;
    this.setData({
      [`answers.${questionId}`]: answer
    });
  },

  // 上一题
  prevQuestion() {
    if (this.data.currentIndex > 0) {
      this.setData({
        currentIndex: this.data.currentIndex - 1
      });
    }
  },

  // 下一题
  nextQuestion() {
    const { currentIndex, questions } = this.data;
    if (currentIndex < questions.length - 1) {
      this.setData({
        currentIndex: currentIndex + 1
      });
    }
  },

  // 跳转到指定题目
  jumpToQuestion(e) {
    const index = e.currentTarget.dataset.index;
    this.setData({ currentIndex: index });
  },

  // 提交试卷
  submitQuiz() {
    const { answers, questions, submitted } = this.data;
    if (submitted) return;

    // 检查是否有未答题目
    const unanswered = questions.filter(q => !answers[q._id]);
    if (unanswered.length > 0) {
      wx.showModal({
        title: '提示',
        content: `还有 ${unanswered.length} 道题未答，确定提交吗？`,
        success: (res) => {
          if (res.confirm) {
            this.doSubmit();
          }
        }
      });
    } else {
      wx.showModal({
        title: '确认提交',
        content: '确定要提交答案吗？',
        success: (res) => {
          if (res.confirm) {
            this.doSubmit();
          }
        }
      });
    }
  },

  // 执行提交
  async doSubmit() {
    const { examId, answers, questions, startTime } = this.data;

    // 清除计时器
    if (this.data.timer) {
      clearInterval(this.data.timer);
    }

    this.setData({ submitted: true });
    wx.showLoading({ title: '提交中...' });

    // 开发测试：本地计算分数
    let correctCount = 0;
    let totalPoints = 0;
    let earnedPoints = 0;

    const answerDetails = questions.map(q => {
      const userAnswer = answers[q._id] || '';
      const isCorrect = userAnswer.toString().toLowerCase() === q.correct_answer.toString().toLowerCase();
      if (isCorrect) correctCount++;
      totalPoints += 10;
      if (isCorrect) earnedPoints += 10;
      return {
        question_id: q._id,
        user_answer: userAnswer || '未作答',
        correct_answer: q.correct_answer,
        is_correct: isCorrect
      };
    });

    const score = Math.round((earnedPoints / totalPoints) * 100);

    // 保存到本地存储
    const mockRecord = {
      record_id: 'record_' + Date.now(),
      score: score,
      correct_count: correctCount,
      total_questions: questions.length,
      answers: answerDetails,
      total_time: this.data.totalTime - this.data.timeLeft
    };
    wx.setStorageSync('last_record', mockRecord);

    wx.hideLoading();

    // 跳转到结果页
    wx.redirectTo({
      url: `/pages/result/result?recordId=${mockRecord.record_id}`
    });
  }
});
