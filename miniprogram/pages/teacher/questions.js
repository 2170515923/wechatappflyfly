// pages/teacher/questions.js
const { get, post, del } = require('../../utils/request');

Page({
  data: {
    questions: [],
    loading: false,
    page: 1,
    hasMore: true,
    category: '',
    type: '',
    keyword: '',
    showAddModal: false,
    editingQuestion: null,
    form: {
      title: '',
      type: 'single',
      category: 'python',
      difficulty: 1,
      options: [
        { id: 'A', text: '', is_correct: false },
        { id: 'B', text: '', is_correct: false },
        { id: 'C', text: '', is_correct: false },
        { id: 'D', text: '', is_correct: false }
      ],
      answer: '',
      explanation: '',
      code_snippet: '',
      points: 10,
      time_limit: 60
    }
  },

  onLoad() {
    this.loadQuestions();
  },

  // 加载题目列表
  async loadQuestions(reset = false) {
    if (this.data.loading) return;

    if (reset) {
      this.setData({ page: 1, questions: [], hasMore: true });
    }

    this.setData({ loading: true });

    // 开发测试：模拟题目数据
    const mockQuestions = [
      {
        _id: 'q001',
        type: 'single',
        category: 'scratch',
        title: 'Scratch中，哪个积木可以让角色移动10步？',
        correct_answer: 'A',
        points: 10
      },
      {
        _id: 'q002',
        type: 'judge',
        category: 'scratch',
        title: 'Scratch中的循环积木可以重复执行代码块。',
        correct_answer: 'true',
        points: 10
      },
      {
        _id: 'q004',
        type: 'single',
        category: 'python',
        title: 'Python中，print()函数的作用是什么？',
        correct_answer: 'B',
        points: 10
      },
      {
        _id: 'q005',
        type: 'code_read',
        category: 'python',
        title: '以下代码的输出结果是什么？',
        correct_answer: 'B',
        points: 20
      },
      {
        _id: 'q007',
        type: 'single',
        category: 'cpp',
        title: 'C++程序的主函数名称是什么？',
        correct_answer: 'A',
        points: 10
      }
    ];

    // 根据分类筛选
    let filtered = mockQuestions;
    if (this.data.category) {
      filtered = mockQuestions.filter(q => q.category === this.data.category);
    }

    this.setData({
      questions: filtered,
      hasMore: false,
      loading: false
    });
  },

  // 搜索
  onSearch(e) {
    this.setData({ keyword: e.detail.value });
    this.loadQuestions(true);
  },

  // 筛选分类
  filterCategory(e) {
    const category = e.currentTarget.dataset.category;
    this.setData({ category: category === this.data.category ? '' : category });
    this.loadQuestions(true);
  },

  // 显示添加弹窗
  showAddModal() {
    this.setData({
      showAddModal: true,
      editingQuestion: null,
      form: {
        title: '',
        type: 'single',
        category: 'python',
        difficulty: 1,
        options: [
          { id: 'A', text: '', is_correct: false },
          { id: 'B', text: '', is_correct: false },
          { id: 'C', text: '', is_correct: false },
          { id: 'D', text: '', is_correct: false }
        ],
        answer: '',
        explanation: '',
        code_snippet: '',
        points: 10,
        time_limit: 60
      }
    });
  },

  // 关闭弹窗
  closeModal() {
    this.setData({ showAddModal: false });
  },

  // 表单输入
  onTitleInput(e) {
    this.setData({ 'form.title': e.detail.value });
  },

  onTypeChange(e) {
    this.setData({ 'form.type': e.detail.value });
  },

  onCategoryChange(e) {
    this.setData({ 'form.category': e.detail.value });
  },

  onDifficultyChange(e) {
    this.setData({ 'form.difficulty': parseInt(e.detail.value) });
  },

  onOptionInput(e) {
    const index = e.currentTarget.dataset.index;
    const value = e.detail.value;
    this.setData({ [`form.options[${index}].text`]: value });
  },

  onCorrectChange(e) {
    const index = e.currentTarget.dataset.index;
    const options = this.data.form.options.map((opt, i) => ({
      ...opt,
      is_correct: i === index
    }));
    this.setData({
      'form.options': options,
      'form.answer': options[index].id
    });
  },

  onExplanationInput(e) {
    this.setData({ 'form.explanation': e.detail.value });
  },

  onCodeInput(e) {
    this.setData({ 'form.code_snippet': e.detail.value });
  },

  // 提交题目
  async submitQuestion() {
    const form = this.data.form;

    if (!form.title) {
      wx.showToast({ title: '请输入题目', icon: 'none' });
      return;
    }

    if (form.type === 'single' && !form.answer) {
      wx.showToast({ title: '请选择正确答案', icon: 'none' });
      return;
    }

    wx.showLoading({ title: '保存中...' });

    try {
      const res = await post('/api/teacher/questions', form);

      if (res.success) {
        wx.showToast({ title: '添加成功', icon: 'success' });
        this.closeModal();
        this.loadQuestions(true);
      } else {
        wx.showToast({ title: res.error || '添加失败', icon: 'none' });
      }
    } catch (error) {
      wx.showToast({ title: '添加失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  // 删除题目
  async deleteQuestion(e) {
    const id = e.currentTarget.dataset.id;

    wx.showModal({
      title: '确认删除',
      content: '确定要删除这道题目吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            const result = await del(`/api/teacher/questions/${id}`);
            if (result.success) {
              wx.showToast({ title: '删除成功', icon: 'success' });
              this.loadQuestions(true);
            } else {
              wx.showToast({ title: result.error || '删除失败', icon: 'none' });
            }
          } catch (error) {
            wx.showToast({ title: '删除失败', icon: 'none' });
          }
        }
      }
    });
  },

  // 加载更多
  loadMore() {
    if (this.data.hasMore && !this.data.loading) {
      this.loadQuestions();
    }
  },

  // 返回
  goBack() {
    wx.navigateBack();
  }
});
