// pages/rank/rank.js
const { get } = require('../../utils/request');

Page({
  data: {
    currentTab: 'total', // total, month
    rankings: [],
    myRank: null,
    loading: false,
    exams: [],
    currentExam: null
  },

  onLoad() {
    this.loadRankings();
    this.loadExams();
  },

  // 切换Tab
  switchTab(e) {
    const tab = e.currentTarget.dataset.tab;
    this.setData({ currentTab: tab });
    this.loadRankings(tab);
  },

  // 加载排行榜
  async loadRankings(type = 'total') {
    this.setData({ loading: true });

    // 开发测试：模拟排行榜数据
    const mockRankings = [
      { rank: 1, nickname: '小明', total_score: 280, level: 5 },
      { rank: 2, nickname: '小红', total_score: 265, level: 4 },
      { rank: 3, nickname: '小刚', total_score: 250, level: 4 },
      { rank: 4, nickname: '小华', total_score: 230, level: 3 },
      { rank: 5, nickname: '小丽', total_score: 210, level: 3 }
    ];

    const myRank = { rank: 8, total_score: 150, level: 2 };

    this.setData({
      rankings: mockRankings,
      myRank: myRank,
      loading: false
    });
  },

  // 加载试卷列表
  async loadExams() {
    // 开发测试：模拟试卷数据
    const mockExams = [
      { _id: 'exam001', title: 'Scratch入门测试', category: 'scratch', total_points: 35 },
      { _id: 'exam002', title: 'Python基础测验', category: 'python', total_points: 45 },
      { _id: 'exam003', title: 'C++编程挑战', category: 'cpp', total_points: 65 }
    ];

    this.setData({
      exams: mockExams
    });
  },

  // 开始答题
  startQuiz(e) {
    const examId = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/quiz/quiz?examId=${examId}`
    });
  }
});
