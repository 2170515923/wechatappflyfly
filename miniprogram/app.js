// app.js
App({
  globalData: {
    userInfo: null,
    token: null,
    apiBaseUrl: 'http://10.206.15.97:5000'
  },

  onLaunch() {
    // 检查本地存储的token
    const token = wx.getStorageSync('token');
    if (token) {
      this.globalData.token = token;
      this.checkLoginStatus();
    }
  },

  // 检查登录状态
  checkLoginStatus() {
    wx.request({
      url: `${this.globalData.apiBaseUrl}/api/auth/profile`,
      header: {
        'Authorization': `Bearer ${this.globalData.token}`
      },
      success: (res) => {
        if (res.statusCode === 200) {
          this.globalData.userInfo = res.data.user;
        } else {
          // Token过期，清除登录状态
          this.clearLoginData();
        }
      },
      fail: () => {
        this.clearLoginData();
      }
    });
  },

  // 清除登录数据
  clearLoginData() {
    wx.removeStorageSync('token');
    this.globalData.token = null;
    this.globalData.userInfo = null;
  },

  // 微信登录
  wxLogin() {
    return new Promise((resolve, reject) => {
      wx.login({
        success: (res) => {
          if (res.code) {
            // 发送code到后端换取token
            wx.request({
              url: `${this.globalData.apiBaseUrl}/api/auth/login`,
              method: 'POST',
              data: { code: res.code },
              success: (loginRes) => {
                if (loginRes.statusCode === 200 && loginRes.data.token) {
                  // 保存token
                  wx.setStorageSync('token', loginRes.data.token);
                  this.globalData.token = loginRes.data.token;
                  this.globalData.userInfo = loginRes.data.user;
                  resolve(loginRes.data);
                } else {
                  reject(loginRes.data);
                }
              },
              fail: reject
            });
          } else {
            reject(new Error('获取微信登录code失败'));
          }
        },
        fail: reject
      });
    });
  }
});
