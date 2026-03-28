// pages/result/result.js
const { get } = require('../../utils/request');

Page({
  data: {
    recordId: null,
    result: null,
    loading: true,
    showAnalysis: false
  },

  onLoad(options) {
    const recordId = options.recordId;
    if (!recordId) {
      wx.showToast({ title: '记录ID错误', icon: 'none' });
      wx.navigateBack();
      return;
    }

    this.setData({ recordId });
    this.loadResult(recordId);
  },

  // 加载结果
  async loadResult(recordId) {
    // 开发测试：从本地存储读取结果
    const mockRecord = wx.getStorageSync('last_record');
    if (mockRecord) {
      const totalTime = mockRecord.total_time || 0;
      const minutes = Math.floor(totalTime / 60);
      const seconds = totalTime % 60;

      const result = {
        record: {
          score: mockRecord.score,
          correct_count: mockRecord.correct_count,
          total_time: totalTime,
          answers: mockRecord.answers || []
        },
        exam_title: '模拟考试',
        formattedTime: `${minutes}:${seconds.toString().padStart(2, '0')}`
      };

      this.setData({
        result: result,
        loading: false
      });

      this.animateScore();
    } else {
      wx.showToast({ title: '暂无考试记录', icon: 'none' });
      this.setData({ loading: false });
    }
  },

  // 得分动画
  animateScore() {
    // 可以实现数字滚动动画
  },

  // 切换解析显示
  toggleAnalysis() {
    this.setData({
      showAnalysis: !this.data.showAnalysis
    });
  },

  // 返回首页
  goHome() {
    wx.switchTab({
      url: '/pages/index/index'
    });
  },

  // 查看排行榜
  goToRank() {
    wx.switchTab({
      url: '/pages/rank/rank'
    });
  },

  // 分享
  onShareAppMessage() {
    const { result } = this.data;
    return {
      title: `我在编程小将得了${result.record.score}分，来挑战我吧！`,
      path: '/pages/index/index'
    };
  }
});
