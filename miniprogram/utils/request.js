// utils/request.js
const app = getApp();
const BASE_URL = app.globalData.apiBaseUrl || 'http://127.0.0.1:5000';

/**
 * 封装网络请求
 */
const request = (options) => {
  return new Promise((resolve, reject) => {
    const token = wx.getStorageSync('token');

    wx.request({
      url: `${BASE_URL}${options.url}`,
      method: options.method || 'GET',
      data: options.data || {},
      header: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
      },
      timeout: 30000,
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(res.data);
        } else if (res.statusCode === 401) {
          // Token过期，清除登录状态并跳转到登录页
          wx.removeStorageSync('token');
          wx.showToast({
            title: '登录已过期',
            icon: 'none'
          });
          setTimeout(() => {
            wx.navigateTo({
              url: '/pages/login/login'
            });
          }, 1500);
          reject(new Error('Unauthorized'));
        } else {
          wx.showToast({
            title: res.data.error || '请求失败',
            icon: 'none'
          });
          reject(res.data);
        }
      },
      fail: (err) => {
        wx.showToast({
          title: '网络错误',
          icon: 'none'
        });
        reject(err);
      }
    });
  });
};

// GET请求
const get = (url, data = {}) => {
  return request({ url, method: 'GET', data });
};

// POST请求
const post = (url, data = {}) => {
  return request({ url, method: 'POST', data });
};

// PUT请求
const put = (url, data = {}) => {
  return request({ url, method: 'PUT', data });
};

// DELETE请求
const del = (url, data = {}) => {
  return request({ url, method: 'DELETE', data });
};

module.exports = {
  request,
  get,
  post,
  put,
  del,
  BASE_URL
};
