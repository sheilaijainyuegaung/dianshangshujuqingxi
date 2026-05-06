# 电商用户画像与营销策略分析系统

基于 FastAPI + Vue 3 + TensorFlow 构建的电商用户画像与营销策略分析系统。

## 功能特性

- 📊 数据导入与预处理
- 👤 用户画像构建
- 🎯 用户分群（KMeans聚类）
- 📈 RFM分析（改进版）
- 🔮 用户行为预测（LSTM）
- 💡 营销策略生成
- 🧪 A/B测试实验
- 📉 数据可视化与导出

## 技术栈

**后端：** FastAPI + SQLAlchemy + SQLite/PostgreSQL
**前端：** Vue 3 + TypeScript + Element Plus + ECharts
**算法：** scikit-learn + TensorFlow/Keras

## 快速开始

### 后端
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### 前端
```bash
cd frontend
npm install
npm run dev
```