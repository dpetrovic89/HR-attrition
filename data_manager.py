import pandas as pd
import numpy as np
import sqlite3
import datetime

def generate_sample_data():
    """Generates a rich, relational dataset for HR attrition analysis."""
    np.random.seed(42)
    n = 500
    
    # 1. Departments Table
    depts_data = [
        {"dept_id": 1, "dept_name": "Engineering", "budget": 1200000},
        {"dept_id": 2, "dept_name": "Sales", "budget": 800000},
        {"dept_id": 3, "dept_name": "Marketing", "budget": 500000},
        {"dept_id": 4, "dept_name": "HR", "budget": 300000},
        {"dept_id": 5, "dept_name": "Finance", "budget": 600000},
        {"dept_id": 6, "dept_name": "Operations", "budget": 700000},
        {"dept_id": 7, "dept_name": "Product", "budget": 900000},
        {"dept_id": 8, "dept_name": "Support", "budget": 400000},
    ]
    df_depts = pd.DataFrame(depts_data)

    # 2. Employees Table
    roles = ["Junior", "Mid", "Senior", "Lead", "Manager", "Director"]
    role_weights = [0.2, 0.3, 0.25, 0.12, 0.08, 0.05]
    
    dept_ids = df_depts["dept_id"].tolist()
    dept_weights = [0.25, 0.2, 0.1, 0.05, 0.1, 0.1, 0.1, 0.1]
    
    emp_ids = [f"EMP{1000+i}" for i in range(n)]
    
    # Assign attributes
    dept_col = np.random.choice(dept_ids, size=n, p=dept_weights)
    role_col = np.random.choice(roles, size=n, p=role_weights)
    tenure_col = np.round(np.random.exponential(3.5, n), 1).clip(0.1, 20)
    salary_col = np.random.normal(75000, 25000, n).clip(30000, 200000).astype(int)
    age_col = np.random.randint(22, 62, n)
    perf_col = np.random.choice([1,2,3,4,5], size=n, p=[0.05, 0.1, 0.4, 0.35, 0.1])
    satisfaction_col = np.random.choice([1,2,3,4,5], size=n, p=[0.08, 0.15, 0.35, 0.3, 0.12])
    
    # Determine attrition
    base_p = 0.15
    attrition_p = []
    for i in range(n):
        p = base_p
        if tenure_col[i] < 1: p += 0.20
        elif tenure_col[i] < 2: p += 0.10
        if satisfaction_col[i] <= 2: p += 0.20
        dept_name = df_depts[df_depts["dept_id"] == dept_col[i]]["dept_name"].values[0]
        if dept_name in ["Sales", "Support"]: p += 0.10
        p = min(max(p, 0.02), 0.95)
        attrition_p.append(p)
    
    attrition_col = [np.random.binomial(1, p) for p in attrition_p]
    
    df_employees = pd.DataFrame({
        "employee_id": emp_ids,
        "dept_id": dept_col,
        "role": role_col,
        "tenure_years": tenure_col,
        "salary": salary_col,
        "age": age_col,
        "performance_score": perf_col,
        "satisfaction_score": satisfaction_col,
        "attrition": attrition_col,
    })
    
    # 3. Manager assignments (self-join relationship)
    managers = df_employees[df_employees["role"].isin(["Manager", "Director"])]["employee_id"].tolist()
    # Assign each employee a manager in their department if possible
    mgr_col = []
    for i, row in df_employees.iterrows():
        dept_mgrs = df_employees[(df_employees["dept_id"] == row["dept_id"]) & 
                                 (df_employees["role"].isin(["Manager", "Director"])) & 
                                 (df_employees["employee_id"] != row["employee_id"])]["employee_id"].tolist()
        if dept_mgrs:
            mgr_col.append(np.random.choice(dept_mgrs))
        else:
            mgr_col.append(np.random.choice(managers) if managers else None)
    df_employees["manager_id"] = mgr_col

    # 4. Performance Reviews Table
    reviews = []
    for emp_id in emp_ids:
        # 1-3 reviews per employee
        num_reviews = np.random.randint(1, 4)
        for r in range(num_reviews):
            reviews.append({
                "review_id": f"REV{10000 + len(reviews)}",
                "employee_id": emp_id,
                "review_date": (datetime.datetime.now() - datetime.timedelta(days=np.random.randint(30, 730))).strftime("%Y-%m-%d"),
                "rating": np.random.randint(1, 6),
                "comments": "Performance review placeholder."
            })
    df_reviews = pd.DataFrame(reviews)

    # 5. Salary History Table
    salary_hist = []
    for i, row in df_employees.iterrows():
        # Current salary and a previous one
        salary_hist.append({
            "hist_id": f"SAL{10000 + len(salary_hist)}",
            "employee_id": row["employee_id"],
            "effective_date": (datetime.datetime.now() - datetime.timedelta(days=np.random.randint(0, 180))).strftime("%Y-%m-%d"),
            "salary": row["salary"]
        })
        if np.random.rand() > 0.3:
            salary_hist.append({
                "hist_id": f"SAL{10000 + len(salary_hist)}",
                "employee_id": row["employee_id"],
                "effective_date": (datetime.datetime.now() - datetime.timedelta(days=np.random.randint(200, 500))).strftime("%Y-%m-%d"),
                "salary": int(row["salary"] * 0.9)
            })
    df_salary_hist = pd.DataFrame(salary_hist)

    return df_employees, df_depts, df_reviews, df_salary_hist

def load_to_sqlite(df_employees, df_depts, df_reviews, df_salary_hist):
    """Loads DataFrames into an in-memory SQLite database."""
    conn = sqlite3.connect(":memory:")
    df_employees.to_sql("employees", conn, if_exists="replace", index=False)
    df_depts.to_sql("departments", conn, if_exists="replace", index=False)
    df_reviews.to_sql("performance_reviews", conn, if_exists="replace", index=False)
    df_salary_hist.to_sql("salary_history", conn, if_exists="replace", index=False)
    return conn

def run_query(conn, sql):
    """Executes a SQL query and returns a DataFrame."""
    return pd.read_sql_query(sql, conn)
