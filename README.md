---
title: HR Attrition SQL Showcase
emoji: �
colorFrom: red
colorTo: grey
sdk: gradio
sdk_version: 4.44.0
app_file: app.py
pinned: false
license: mit
short_description: Advanced SQL analytical dashboard showcasing relational logic & cohort analysis
---

# 🔳 HR Attrition SQL Showcase

**An advanced analytical dashboard designed to showcase deep SQL knowledge and relational data modeling.** This project transforms raw HR data into actionable insights using complex SQL techniques like CTEs, Window Functions, and multi-table joins.

## 🚀 Key Technical Features

- **Relational Data Model**: Features a 4-table schema (`employees`, `departments`, `performance_reviews`, `salary_history`) to demonstrate complex join logic.
- **Advanced SQL Queries**:
    - **CTEs (Common Table Expressions)** for readable, modular logic.
    - **Window Functions**: `LAG()`, `RANK()`, and `FIRST_VALUE()` for temporal and ranking analysis.
    - **Complex Joins**: Self-joins for manager-to-employee relationships.
- **Interactive SQL Lab**: A live playground to run custom SQLite queries against the relational database.
- **SQL Code Viewer**: Every visualization includes a "Technical Logic" panel showing the underlying SQL query and its architectural rationale.
- **Premium UI/UX**: Built with Gradio using a "Cyber Red" aesthetic, custom typography, and responsive Plotly visualizations.

## 📂 Project Structure

- `app.py`: UI orchestration and layout.
- `data_manager.py`: Relational data generation and SQLite interaction layer.
- `queries.py`: Central repository for all advanced SQL logic and explanations.
- `visuals.py`: Premium Plotly chart generation.
- `requirements.txt`: Project dependencies.

## 🛠️ Performance Analysis

The dashboard tracks several critical risk vectors:
1. **Department Risk**: Ranked by attrition rates using `RANK()`.
2. **Manager Performance**: Benchmarked against department averages using `AVG() OVER()`.
3. **Tenure Cohorts**: Dynamic bucketing using complex `CASE` statements.
4. **Temporal Trends**: Analyzing salary growth and performance stability using `LAG()`.

## 📦 Deployment

This app is optimized for **Hugging Face Spaces** (Gradio SDK).

### Standard Deployment:
1. Push this repository to GitHub.
2. Connect your GitHub repository to a new Hugging Face Space.
3. Select the **Gradio** SDK.
4. Launch!

---
*Created as a technical portfolio piece to demonstrate SQL proficiency and full-stack data application development.*
