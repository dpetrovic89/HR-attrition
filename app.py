import gradio as gr
import pandas as pd
import sqlite3
import data_manager
import queries
import visuals

# ── Analysis logic ────────────────────────────────────────────────────────────

def run_analysis(file_obj):
    """Main analysis driver."""
    try:
        if file_obj is not None:
            # Handle user upload (simplified for this demo to just use sample if invalid)
            df_employees, df_depts, df_reviews, df_salary_hist = data_manager.generate_sample_data()
            status = "✅ User file received (simulated with sample data for multi-table demo)."
        else:
            df_employees, df_depts, df_reviews, df_salary_hist = data_manager.generate_sample_data()
            status = "📊 Using 4-table relational sample dataset for SQL showcase."

        conn = data_manager.load_to_sqlite(df_employees, df_depts, df_reviews, df_salary_hist)
        
        # Run specific queries for the UI
        res_dept = data_manager.run_query(conn, queries.QUERIES["department_performance"])
        res_mgr = data_manager.run_query(conn, queries.QUERIES["manager_attrition"])
        res_ten = data_manager.run_query(conn, queries.QUERIES["tenure_risk_cohorts"])
        res_sat = data_manager.run_query(conn, queries.QUERIES["satisfaction_vs_attrition"])
        res_growth = data_manager.run_query(conn, queries.QUERIES["salary_growth_vs_attrition"])
        res_trend = data_manager.run_query(conn, queries.QUERIES["performance_trend_risk"])

        # Build visuals
        fig_kpis = visuals.fig_kpis(df_employees)
        fig_dept = visuals.fig_department(res_dept)
        fig_mgr = visuals.fig_manager(res_mgr)
        fig_ten = visuals.fig_tenure(res_ten)
        fig_sat = visuals.fig_satisfaction(res_sat)
        fig_gro = visuals.fig_salary_growth(res_growth)
        fig_tre = visuals.fig_performance_trend(res_trend)

        return (
            fig_kpis,
            fig_dept, queries.QUERIES["department_performance"], queries.QUERY_EXPLANATIONS["department_performance"],
            fig_mgr, queries.QUERIES["manager_attrition"], queries.QUERY_EXPLANATIONS["manager_attrition"],
            fig_ten, queries.QUERIES["tenure_risk_cohorts"], queries.QUERY_EXPLANATIONS["tenure_risk_cohorts"],
            fig_sat, queries.QUERIES["satisfaction_vs_attrition"], queries.QUERY_EXPLANATIONS["satisfaction_vs_attrition"],
            fig_gro, queries.QUERIES["salary_growth_vs_attrition"], queries.QUERY_EXPLANATIONS["salary_growth_vs_attrition"],
            fig_tre, queries.QUERIES["performance_trend_risk"], queries.QUERY_EXPLANATIONS["performance_trend_risk"],
            status,
            gr.update(visible=True)
        )
    except Exception as e:
        return (None,) * 13 + (f"❌ Error: {str(e)}", gr.update(visible=False))

def run_custom_sql(sql_query):
    """Executes custom SQL from the 'SQL Lab'."""
    try:
        # We need a fresh connection or a shared one. For simplicity, we'll re-generate sample data.
        df_emp, df_dept, df_rev, df_sal = data_manager.generate_sample_data()
        conn = data_manager.load_to_sqlite(df_emp, df_dept, df_rev, df_sal)
        result = data_manager.run_query(conn, sql_query)
        return result.to_markdown(index=False)
    except Exception as e:
        return f"⚠️ SQL Error: {str(e)}"

# ── Custom CSS ────────────────────────────────────────────────────────────────

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;600;700&display=swap');

body, .gradio-container {
    background: #0F0F1A !important;
    font-family: 'Rajdhani', sans-serif !important;
    color: #E8E8F0 !important;
}

.gr-button-primary {
    background: linear-gradient(135deg, #E8303A, #C0192A) !important;
    border: none !important;
    font-family: 'Share Tech Mono', monospace !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
}

.sql-code-block {
    background: #1A1A2E !important;
    border-left: 4px solid #E8303A !important;
    font-family: 'Share Tech Mono', monospace !important;
    padding: 15px !important;
    color: #00FFCC !important;
    font-size: 0.9em !important;
}

.sql-explanation {
    font-style: italic;
    color: #888 !important;
    margin-bottom: 20px;
}

h1 {
    font-family: 'Share Tech Mono', monospace !important;
    letter-spacing: 4px !important;
    text-shadow: 0 0 20px rgba(232, 48, 58, 0.4);
}

.gr-tab-item {
    font-family: 'Share Tech Mono', monospace !important;
}
"""

# ── Gradio UI ─────────────────────────────────────────────────────────────────

def build_ui():
    with gr.Blocks(css=CSS, title="HR SQL Showcase") as demo:
        gr.Markdown("# 🔳 HR ATTRITION SQL ANALYZER")
        gr.Markdown("### *Showcasing Advanced Relational Logic & Data Insights*")

        with gr.Row():
            with gr.Column(scale=1):
                file_input = gr.File(label="Upload Dataset")
                run_btn = gr.Button("▶ GENERATE ANALYSIS", variant="primary")
            with gr.Column(scale=3):
                status_box = gr.Markdown("Click 'Generate Analysis' to populate the dashboard with relational sample data.")
                kpi_plot = gr.Plot(label="")

        results_section = gr.Column(visible=False)

        with results_section:
            with gr.Tabs():
                # Tab 1: Department Analysis
                with gr.Tab("🏢 Department Risk"):
                    with gr.Row():
                        with gr.Column(scale=3):
                            p_dept = gr.Plot()
                        with gr.Column(scale=2):
                            gr.Markdown("#### 💻 Technical Logic")
                            exp_dept = gr.Markdown(elem_classes="sql-explanation")
                            code_dept = gr.Code(language="sql", elem_classes="sql-code-block")
                
                # Tab 2: Manager Risk
                with gr.Tab("👔 Manager Performance"):
                    with gr.Row():
                        with gr.Column(scale=3):
                            p_mgr = gr.Plot()
                        with gr.Column(scale=2):
                            gr.Markdown("#### 💻 Technical Logic")
                            exp_mgr = gr.Markdown(elem_classes="sql-explanation")
                            code_mgr = gr.Code(language="sql", elem_classes="sql-code-block")

                # Tab 3: Tenure Cohorts
                with gr.Tab("⏱ Tenure Cohorts"):
                    with gr.Row():
                        with gr.Column(scale=3):
                            p_ten = gr.Plot()
                        with gr.Column(scale=2):
                            gr.Markdown("#### 💻 Technical Logic")
                            exp_ten = gr.Markdown(elem_classes="sql-explanation")
                            code_ten = gr.Code(language="sql", elem_classes="sql-code-block")

                # Tab 4: Satisfaction
                with gr.Tab("😊 Satisfaction Signal"):
                    with gr.Row():
                        with gr.Column(scale=3):
                            p_sat = gr.Plot()
                        with gr.Column(scale=2):
                            gr.Markdown("#### 💻 Technical Logic")
                            exp_sat = gr.Markdown(elem_classes="sql-explanation")
                            code_sat = gr.Code(language="sql", elem_classes="sql-code-block")

                # Tab 5: Salary Growth
                with gr.Tab("📈 Salary Growth"):
                    with gr.Row():
                        with gr.Column(scale=3):
                            p_gro = gr.Plot()
                        with gr.Column(scale=2):
                            gr.Markdown("#### 💻 Technical Logic")
                            exp_gro = gr.Markdown(elem_classes="sql-explanation")
                            code_gro = gr.Code(language="sql", elem_classes="sql-code-block")

                # Tab 6: Performance Trends
                with gr.Tab("🎯 Performance Trends"):
                    with gr.Row():
                        with gr.Column(scale=3):
                            p_tre = gr.Plot()
                        with gr.Column(scale=2):
                            gr.Markdown("#### 💻 Technical Logic")
                            exp_tre = gr.Markdown(elem_classes="sql-explanation")
                            code_tre = gr.Code(language="sql", elem_classes="sql-code-block")

                # Tab 7: SQL LAB
                with gr.Tab("🧪 SQL LAB"):
                    gr.Markdown("### Explore the data yourself with custom SQL queries.")
                    gr.Markdown("Available tables: `employees`, `departments`, `performance_reviews`, `salary_history`")
                    sql_input = gr.Textbox(
                        label="Enter SQLite Query",
                        placeholder="SELECT * FROM employees LIMIT 5",
                        lines=5,
                        value="SELECT d.dept_name, COUNT(*) as emp_count \nFROM employees e \nJOIN departments d ON e.dept_id = d.dept_id \nGROUP BY 1"
                    )
                    sql_run_btn = gr.Button("EXECUTE SQL", variant="secondary")
                    sql_output = gr.Markdown()

        # Wire up
        run_btn.click(
            fn=run_analysis,
            inputs=[file_input],
            outputs=[
                kpi_plot, 
                p_dept, code_dept, exp_dept,
                p_mgr, code_mgr, exp_mgr,
                p_ten, code_ten, exp_ten,
                p_sat, code_sat, exp_sat,
                p_gro, code_gro, exp_gro,
                p_tre, code_tre, exp_tre,
                status_box, results_section
            ]
        )
        
        sql_run_btn.click(fn=run_custom_sql, inputs=[sql_input], outputs=[sql_output])

    return demo

if __name__ == "__main__":
    demo = build_ui()
    demo.launch()
