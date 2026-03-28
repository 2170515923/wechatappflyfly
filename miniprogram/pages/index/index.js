// pages/index/index.js
const app = getApp();
const { get } = require('../../utils/request');

Page({
  data: {
    userInfo: null,
    isLoggedIn: false,
    exams: [],
    loading: true,
    categories: [
      { id: 'scratch', name: 'Scratch', icon: '🐱', color: '#FF9800' },
      { id: 'python', name: 'Python', icon: '🐍', color: '#4CAF50' },
      { id: 'cpp', name: 'C++', icon: '⚡', color: '#2196F3' }
    ],
    stats: {
      completedExams: 0,
      totalScore: 0,
      level: 1
    }
  },

  onLoad() {
    this.checkLoginStatus();
  },

  onShow() {
    if (this.data.isLoggedIn) {
      this.loadData();
    }
  },

  // 检查登录状态
  checkLoginStatus() {
    // 开发测试：模拟已登录
    const mockUser = {
      nickname: '测试用户',
      avatar: '',
      level: 3
    };

    // 模拟试卷数据
    const mockExams = [
      {
        _id: 'exam001',
        title: 'Scratch入门测试',
        description: '测试你对Scratch基础知识的掌握程度',
        category: 'scratch',
        question_count: 3,
        total_points: 35,
        timeMinutes: 10
      },
      {
        _id: 'exam002',
        title: 'Python基础测验',
        description: 'Python编程语言基础知识测试',
        category: 'python',
        question_count: 3,
        total_points: 45,
        timeMinutes: 15
      },
      {
        _id: 'exam003',
        title: 'C++编程挑战',
        description: 'C++语言基础与进阶题目',
        category: 'cpp',
        question_count: 4,
        total_points: 65,
        timeMinutes: 20
      }
    ];

    this.setData({
      isLoggedIn: true,
      userInfo: mockUser,
      exams: mockExams,
      loading: false,
      'stats.totalScore': 150,
      'stats.completedExams': 2,
      'stats.level': 3
    });
  },

  // 加载数据
  async loadData() {
    this.setData({ loading: true });

    try {
      // 获取试卷列表
      const examsRes = await get('/api/quiz/exams');
      if (examsRes.success) {
        // 处理时间格式
        const exams = examsRes.data.exams.slice(0, 5).map(exam => ({
          ...exam,
          timeMinutes: Math.floor(exam.time_limit / 60)
        }));
        this.setData({ exams });
      }

      // 获取用户信息
      const profileRes = await get('/api/auth/profile');
      if (profileRes.success) {
        this.setData({
          userInfo: profileRes.user,
          'stats.totalScore': profileRes.user.total_score || 0,
          'stats.level': profileRes.user.level || 1
        });
      }
    } catch (error) {
      console.error('加载数据失败:', error);
    } finally {
      this.setData({ loading: false });
    }
  },

  // 跳转到登录页
  goToLogin() {
    wx.navigateTo({
      url: '/pages/login/login'
    });
  },

  // 跳转到老师端
  goToTeacher() {
    wx.navigateTo({
      url: '/pages/teacher/index'
    });
  },

  // 跳转到试卷列表
  goToExams() {
    wx.switchTab({
      url: '/pages/rank/rank'
    });
  },

  // 开始答题
  startQuiz(e) {
    const examId = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/quiz/quiz?examId=${examId}`
    });
  },

  // 按分类查看
  goToCategory(e) {
    const category = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/rank/rank?category=${category}`
    });
  },

  // 下拉刷新
  onPullDownRefresh() {
    this.loadData().then(() => {
      wx.stopPullDownRefresh();
    });
  }
});
