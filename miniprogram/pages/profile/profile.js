// pages/profile/profile.js
const app = getApp();
const { get, post } = require('../../utils/request');

Page({
  data: {
    userInfo: null,
    isLoggedIn: false,
    history: [],
    levelInfo: null,
    loading: true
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
    this.setData({ isLoggedIn: true });
    this.loadData();
  },

  // 加载数据
  async loadData() {
    // 开发测试：模拟数据
    const mockUser = {
      nickname: '测试用户',
      avatar: '',
      grade: '五年级',
      school: '测试小学',
      total_score: 150,
      level: 3
    };

    const mockLevelInfo = {
      current_level: 3,
      next_level: 4,
      points_to_next: 50,
      progress: 75
    };

    const mockHistory = [
      { exam_title: 'Scratch入门测试', score: 85, created_at: '2026-03-28' },
      { exam_title: 'Python基础测验', score: 70, created_at: '2026-03-27' }
    ];

    this.setData({
      userInfo: mockUser,
      levelInfo: mockLevelInfo,
      history: mockHistory,
      loading: false
    });
  },

  // 登录
  goToLogin() {
    wx.navigateTo({
      url: '/pages/login/login'
    });
  },

  // 退出登录
  logout() {
    wx.showModal({
      title: '确认退出',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync('token');
          app.globalData.token = null;
          app.globalData.userInfo = null;

          this.setData({
            isLoggedIn: false,
            userInfo: null
          });

          wx.showToast({
            title: '已退出',
            icon: 'success'
          });
        }
      }
    });
  },

  // 切换到教师模式
  async switchToTeacher() {
    try {
      await post('/api/auth/change-role', { role: 'teacher' });
      wx.showToast({ title: '已切换为教师', icon: 'success' });
      wx.navigateTo({
        url: '/pages/teacher/index'
      });
    } catch (error) {
      wx.showToast({ title: '切换失败', icon: 'none' });
    }
  },

  // 编辑资料
  editProfile() {
    wx.showToast({ title: '功能开发中', icon: 'none' });
  }
});
