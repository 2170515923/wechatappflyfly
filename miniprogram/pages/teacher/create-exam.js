// pages/teacher/create-exam.js
const { get, post } = require('../../utils/request');

Page({
  data: {
    step: 1, // 1: 基本信息, 2: 选择题目
    form: {
      title: '',
      description: '',
      category: 'python',
      difficulty: 'easy',
      time_limit: 30,
      total_points: 100
    },
    questions: [],
    selectedQuestions: [],
    loading: false
  },

  onLoad() {
    this.loadQuestions();
  },

  // 加载题目列表
  async loadQuestions() {
    this.setData({ loading: true });

    // 开发测试：模拟题目数据
    const mockQuestions = [
      {
        _id: 'q001',
        type: 'single',
        category: 'scratch',
        title: 'Scratch中，哪个积木可以让角色移动10步？',
        difficulty: 1,
        points: 10
      },
      {
        _id: 'q002',
        type: 'judge',
        category: 'scratch',
        title: 'Scratch中的循环积木可以重复执行代码块。',
        difficulty: 1,
        points: 10
      },
      {
        _id: 'q003',
        type: 'single',
        category: 'scratch',
        title: '以下哪个积木可以让角色说"你好"2秒？',
        difficulty: 2,
        points: 15
      },
      {
        _id: 'q004',
        type: 'single',
        category: 'python',
        title: 'Python中，print()函数的作用是什么？',
        difficulty: 1,
        points: 10
      },
      {
        _id: 'q005',
        type: 'code_read',
        category: 'python',
        title: '以下代码的输出结果是什么？',
        difficulty: 2,
        points: 20
      },
      {
        _id: 'q006',
        type: 'fill',
        category: 'python',
        title: 'Python中用于获取用户输入的函数是input()。',
        difficulty: 2,
        points: 15
      },
      {
        _id: 'q007',
        type: 'single',
        category: 'cpp',
        title: 'C++程序的主函数名称是什么？',
        difficulty: 1,
        points: 10
      },
      {
        _id: 'q008',
        type: 'judge',
        category: 'cpp',
        title: 'C++中，int类型变量可以存储小数。',
        difficulty: 2,
        points: 15
      }
    ];

    this.setData({
      questions: mockQuestions,
      loading: false
    });
  },

  // 表单输入
  onTitleInput(e) {
    this.setData({ 'form.title': e.detail.value });
  },

  onDescInput(e) {
    this.setData({ 'form.description': e.detail.value });
  },

  onCategoryChange(e) {
    this.setData({ 'form.category': e.detail.value });
  },

  onDifficultyChange(e) {
    this.setData({ 'form.difficulty': e.detail.value });
  },

  onTimeChange(e) {
    this.setData({ 'form.time_limit': parseInt(e.detail.value) });
  },

  onPointsChange(e) {
    this.setData({ 'form.total_points': parseInt(e.detail.value) });
  },

  // 下一步
  nextStep() {
    if (!this.data.form.title) {
      wx.showToast({ title: '请输入试卷标题', icon: 'none' });
      return;
    }
    this.setData({ step: 2 });
  },

  // 上一步
  prevStep() {
    this.setData({ step: 1 });
  },

  // 选择/取消选择题目
  toggleQuestion(e) {
    const id = e.currentTarget.dataset.id;
    const selected = this.data.selectedQuestions;
    const index = selected.indexOf(id);

    if (index > -1) {
      selected.splice(index, 1);
    } else {
      selected.push(id);
    }

    this.setData({ selectedQuestions: selected });
  },

  // 创建试卷
  async createExam() {
    if (this.data.selectedQuestions.length === 0) {
      wx.showToast({ title: '请至少选择一道题目', icon: 'none' });
      return;
    }

    wx.showLoading({ title: '创建中...' });

    // 开发测试：模拟创建成功
    setTimeout(() => {
      wx.hideLoading();
      wx.showToast({ title: '创建成功', icon: 'success' });
      setTimeout(() => {
        wx.navigateBack();
      }, 1500);
    }, 500);
  },

  // 返回
  goBack() {
    wx.navigateBack();
  }
});
