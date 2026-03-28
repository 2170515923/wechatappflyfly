// pages/login/login.js
const app = getApp();
const { post } = require('../../utils/request');

Page({
  data: {
    loading: false,
    nickname: '',
    grade: '',
    school: ''
  },

  // 微信登录
  async handleLogin() {
    this.setData({ loading: true });

    try {
      // 获取用户信息
      const { userInfo } = await wx.getUserProfile({
        desc: '用于完善用户资料'
      });

      // 微信登录
      const loginRes = await app.wxLogin();

      // 更新用户信息
      if (loginRes.token) {
        await post('/api/auth/register', {
          nickname: userInfo.nickName,
          avatar: userInfo.avatarUrl,
          grade: this.data.grade,
          school: this.data.school
        });

        wx.showToast({
          title: '登录成功',
          icon: 'success'
        });

        setTimeout(() => {
          wx.switchTab({
            url: '/pages/index/index'
          });
        }, 1500);
      }
    } catch (error) {
      console.error('登录失败:', error);
      wx.showToast({
        title: '登录失败',
        icon: 'none'
      });
    } finally {
      this.setData({ loading: false });
    }
  },

  // 简单登录（不获取用户信息）
  async handleSimpleLogin() {
    this.setData({ loading: true });

    try {
      const loginRes = await app.wxLogin();

      if (loginRes.token) {
        wx.showToast({
          title: '登录成功',
          icon: 'success'
        });

        setTimeout(() => {
          wx.switchTab({
            url: '/pages/index/index'
          });
        }, 1500);
      }
    } catch (error) {
      wx.showToast({
        title: '登录失败',
        icon: 'none'
      });
    } finally {
      this.setData({ loading: false });
    }
  },

  // 输入框变化
  onNicknameChange(e) {
    this.setData({ nickname: e.detail.value });
  },

  onGradeChange(e) {
    this.setData({ grade: e.detail.value });
  },

  onSchoolChange(e) {
    this.setData({ school: e.detail.value });
  }
});
