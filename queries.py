# Advanced SQL Queries for HR Attrition Analysis

QUERIES = {
    "department_performance": """
        WITH DeptStats AS (
            SELECT 
                d.dept_name,
                COUNT(e.employee_id) as total_employees,
                SUM(e.attrition) as exits,
                AVG(e.satisfaction_score) as avg_satisfaction,
                AVG(e.performance_score) as avg_performance
            FROM employees e
            JOIN departments d ON e.dept_id = d.dept_id
            GROUP BY d.dept_name
        )
        SELECT 
            dept_name,
            total_employees,
            exits,
            ROUND(100.0 * exits / total_employees, 1) as attrition_rate,
            ROUND(avg_satisfaction, 2) as avg_satisfaction,
            ROUND(avg_performance, 2) as avg_performance,
            RANK() OVER (ORDER BY (100.0 * exits / total_employees) DESC) as risk_rank
        FROM DeptStats
        ORDER BY risk_rank
    """,
    
    "manager_attrition": """
        WITH ManagerMetrics AS (
            SELECT 
                m.employee_id as manager_id,
                m.role as manager_role,
                d.dept_name,
                COUNT(e.employee_id) as team_size,
                SUM(e.attrition) as team_exits,
                AVG(e.satisfaction_score) as team_satisfaction
            FROM employees e
            JOIN employees m ON e.manager_id = m.employee_id
            JOIN departments d ON e.dept_id = d.dept_id
            GROUP BY m.employee_id
        )
        SELECT 
            manager_id,
            dept_name,
            team_size,
            team_exits,
            ROUND(100.0 * team_exits / team_size, 1) as attrition_rate,
            ROUND(team_satisfaction, 2) as avg_satisfaction,
            AVG(team_exits) OVER(PARTITION BY dept_name) as dept_avg_exits
        FROM ManagerMetrics
        WHERE team_size >= 3
        ORDER BY attrition_rate DESC
        LIMIT 15
    """,
    
    "tenure_risk_cohorts": """
        SELECT 
            CASE 
                WHEN tenure_years < 1 THEN 'New Hire (<1yr)'
                WHEN tenure_years BETWEEN 1 AND 2 THEN 'Early Career (1-2yr)'
                WHEN tenure_years BETWEEN 2 AND 5 THEN 'Mid Tenure (2-5yr)'
                ELSE 'Veteran (5yr+)'
            END as tenure_cohort,
            COUNT(*) as total_employees,
            SUM(attrition) as exits,
            ROUND(100.0 * SUM(attrition) / COUNT(*), 1) as attrition_rate,
            ROUND(AVG(salary), 0) as avg_salary
        FROM employees
        GROUP BY 1
        ORDER BY attrition_rate DESC
    """,
    
    "satisfaction_vs_attrition": """
        SELECT 
            satisfaction_score,
            COUNT(*) as total,
            SUM(attrition) as exits,
            ROUND(100.0 * SUM(attrition) / COUNT(*), 1) as attrition_rate,
            FIRST_VALUE(ROUND(100.0 * SUM(attrition) / COUNT(*), 1)) 
                OVER (ORDER BY satisfaction_score ASC) as worst_rate
        FROM employees
        GROUP BY satisfaction_score
        ORDER BY satisfaction_score
    """,
    "salary_growth_vs_attrition": """
        WITH SalaryChanges AS (
            SELECT 
                employee_id,
                salary,
                LAG(salary) OVER(PARTITION BY employee_id ORDER BY effective_date) as prev_salary
            FROM salary_history
        ),
        GrowthStats AS (
            SELECT 
                e.employee_id,
                e.attrition,
                AVG(CAST(s.salary as FLOAT) / s.prev_salary) - 1 as avg_growth
            FROM employees e
            JOIN SalaryChanges s ON e.employee_id = s.employee_id
            WHERE s.prev_salary IS NOT NULL
            GROUP BY 1, 2
        )
        SELECT 
            CASE 
                WHEN avg_growth <= 0 THEN 'Stagnant/Decrease'
                WHEN avg_growth <= 0.05 THEN 'Low Growth (0-5%)'
                ELSE 'High Growth (5%+)'
            END as growth_bucket,
            COUNT(*) as emp_count,
            ROUND(100.0 * SUM(attrition) / COUNT(*), 1) as attrition_rate
        FROM GrowthStats
        GROUP BY 1
    """,
    "performance_trend_risk": """
        WITH PerformanceTrend AS (
            SELECT 
                employee_id,
                rating,
                review_date,
                LAG(rating) OVER(PARTITION BY employee_id ORDER BY review_date) as prev_rating
            FROM performance_reviews
        )
        SELECT 
            CASE 
                WHEN rating < prev_rating THEN 'Declining'
                WHEN rating > prev_rating THEN 'Improving'
                ELSE 'Stable'
            END as trend,
            COUNT(DISTINCT e.employee_id) as emp_count,
            ROUND(100.0 * SUM(e.attrition) / COUNT(DISTINCT e.employee_id), 1) as attrition_rate
        FROM employees e
        JOIN PerformanceTrend p ON e.employee_id = p.employee_id
        WHERE p.prev_rating IS NOT NULL
        GROUP BY 1
    """
}

QUERY_EXPLANATIONS = {
    "department_performance": "Uses a **CTE** to pre-calculate department metrics, then applies a **Window Function (RANK)** to identify the highest risk departments based on attrition rate.",
    "manager_attrition": "Demonstrates a **Self-Join** to link employees to managers, followed by a **Window Function (AVG OVER PARTITION)** to compare individual manager performance against their department's average.",
    "tenure_risk_cohorts": "Uses a complex **CASE statement** to create dynamic cohorts directly in SQL, allowing for granular analysis of turnover patterns by tenure.",
    "satisfaction_vs_attrition": "Employs the **FIRST_VALUE** window function to provide a baseline comparison for each satisfaction level against the 'worst' performing cohort.",
    "salary_growth_vs_attrition": "Combines **CTEs** and **LAG() window functions** to calculate historical salary growth percentage per employee, then aggregates to show correlation with attrition.",
    "performance_trend_risk": "Analyzes temporal performance data using **LAG()** to identify 'Declining' vs 'Improving' performance trends and their impact on employee retention."
}
