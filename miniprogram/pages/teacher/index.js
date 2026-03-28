// pages/teacher/index.js
const { get } = require('../../utils/request');

Page({
  data: {
    stats: null,
    loading: true
  },

  onLoad() {
    this.loadStats();
  },

  onShow() {
    this.loadStats();
  },

  // 加载统计数据
  async loadStats() {
    // 开发测试：模拟统计数据
    const mockStats = {
      total_questions: 42,
      total_exams: 8,
      total_attempts: 156,
      avg_score: 78.5
    };

    this.setData({
      stats: mockStats,
      loading: false
    });
  },

  // 跳转到题库管理
  goToQuestions() {
    wx.navigateTo({
      url: '/pages/teacher/questions'
    });
  },

  // 跳转到组卷
  goToCreateExam() {
    wx.navigateTo({
      url: '/pages/teacher/create-exam'
    });
  },

  // 返回学生端
  goBack() {
    wx.switchTab({
      url: '/pages/index/index'
    });
  }
});
