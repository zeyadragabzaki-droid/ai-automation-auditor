import json
import streamlit as st
import plotly.graph_objects as go

from app.rules import (
    analyze_workflow,
    generate_recommendations,
    get_nodes,
    get_connections,
    get_ai_nodes,
    find_ai_chains
)
from app.scorer import (
    calculate_score,
    calculate_category_scores
)
from app.savings import calculate_savings
from app.workflow_map import create_workflow_map
from app.pdf_generator import generate_pdf_report

# ==========================================
# PAGE CONFIG
# ==========================================
st.set_page_config(
    page_title="AI Automation Auditor",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================
if 'report_unlocked' not in st.session_state:
    st.session_state['report_unlocked'] = False
if 'analyzed_data' not in st.session_state:
    st.session_state['analyzed_data'] = None

# ==========================================
# CUSTOM CSS (MINIMAL & THEME ADAPTIVE)
# ==========================================
st.markdown(
    """
    <style>
    /* Clean up default Streamlit padding for a SaaS look */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    st.title("System Settings")
    st.markdown("Configure baseline metrics for the audit engine.")
    st.divider()
    
    monthly_executions = st.number_input("Monthly Executions", min_value=1, value=3000, step=100)
    cost_per_ai_call = st.number_input("Cost per AI Call (USD)", min_value=0.0, value=0.003, step=0.001, format="%.4f")
    
    st.divider()
    st.caption("System Version 1.2.0 | Enterprise Edition")

# ==========================================
# HEADER
# ==========================================
st.title("AI Automation Auditor")
st.markdown("Identify bottlenecks, secure endpoints, and calculate precise AI cost reductions in your n8n workflows.")
st.write("") # Spacer

# ==========================================
# DATA PROCESSING FUNCTION
# ==========================================
def process_workflow(workflow_data):
    nodes = get_nodes(workflow_data)
    connections = get_connections(workflow_data)
    ai_nodes = get_ai_nodes(nodes)
    ai_chains = find_ai_chains(workflow_data, nodes)
    workflow_map = create_workflow_map(workflow_data)
    
    issues = analyze_workflow(workflow_data)
    overall_score = calculate_score(issues)
    category_scores = calculate_category_scores(issues)
    recommendations = generate_recommendations(issues)
    savings = calculate_savings(issues, monthly_executions, cost_per_ai_call, len(ai_nodes), len(ai_chains))
    
    return {
        "nodes": nodes,
        "connections": connections,
        "ai_nodes": ai_nodes,
        "ai_chains": ai_chains,
        "workflow_map": workflow_map,
        "issues": issues,
        "overall_score": overall_score,
        "category_scores": category_scores,
        "recommendations": recommendations,
        "savings": savings
    }

# ==========================================
# MAIN WORKFLOW
# ==========================================
uploaded_file = st.file_uploader("Upload n8n Workflow (JSON format)", type=["json"])

if uploaded_file is not None:
    try:
        workflow = json.load(uploaded_file)
        workflow_name = workflow.get("name", "Unnamed Workflow")
        
        # Analyze data immediately but hold the display
        if st.session_state['analyzed_data'] is None:
            st.session_state['analyzed_data'] = process_workflow(workflow)
            
        data = st.session_state['analyzed_data']

        # ==========================================
        # LEAD GENERATION GATE
        # ==========================================
        if not st.session_state['report_unlocked']:
            st.divider()
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                with st.container(border=True):
                    st.subheader("Audit Processing Complete")
                    st.markdown("We have analyzed your workflow and identified optimization opportunities. Enter your details to unlock the full dashboard and download your PDF report.")
                    
                    with st.form("lead_capture_form"):
                        name = st.text_input("Full Name")
                        email = st.text_input("Business Email")
                        submit_button = st.form_submit_button("Unlock Full Report", use_container_width=True)
                        
                        if submit_button:
                            if name and email and "@" in email:
                                st.session_state['report_unlocked'] = True
                                st.rerun()
                            else:
                                st.error("Please provide a valid name and business email.")

        # ==========================================
        # FULL DASHBOARD (UNLOCKED)
        # ==========================================
        if st.session_state['report_unlocked']:
            
            st.divider()
            st.subheader("Architecture Overview")
            
            # Using native Streamlit metrics which adapt to themes automatically
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                with st.container(border=True):
                    st.metric("Total Nodes", len(data["nodes"]))
            with col2:
                with st.container(border=True):
                    st.metric("AI Nodes", len(data["ai_nodes"]))
            with col3:
                with st.container(border=True):
                    st.metric("Connections", len(data["connections"]))
            with col4:
                with st.container(border=True):
                    st.metric("AI Chains", len(data["ai_chains"]))

            # ==========================================
            # CHARTS SECTION
            # ==========================================
            st.divider()
            st.subheader("System Health Metrics")
            
            chart_col1, chart_col2 = st.columns(2)
            
            with chart_col1:
                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=data["overall_score"],
                    title={'text': "Overall Health Score"},
                    gauge={
                        'axis': {'range': [0, 100], 'tickwidth': 1},
                        'bar': {'color': "#3b82f6"},
                        'bgcolor': "rgba(0,0,0,0)",
                        'borderwidth': 0,
                        'steps': [
                            {'range': [0, 50], 'color': "rgba(239, 68, 68, 0.2)"},
                            {'range': [50, 80], 'color': "rgba(234, 179, 8, 0.2)"},
                            {'range': [80, 100], 'color': "rgba(34, 197, 94, 0.2)"}
                        ]
                    }
                ))
                fig_gauge.update_layout(
                    height=350, 
                    margin=dict(l=20, r=20, t=50, b=20),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig_gauge, use_container_width=True, theme="streamlit")

            with chart_col2:
                categories = [c.replace("_", " ").title() for c in data["category_scores"].keys()]
                scores = list(data["category_scores"].values())
                
                fig_bar = go.Figure(go.Bar(
                    x=scores,
                    y=categories,
                    orientation='h',
                    marker=dict(color='#3b82f6')
                ))
                fig_bar.update_layout(
                    title="Category Performance",
                    xaxis=dict(range=[0, 100]),
                    height=350,
                    margin=dict(l=20, r=20, t=50, b=20),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig_bar, use_container_width=True, theme="streamlit")

            # ==========================================
            # SAVINGS CALCULATION
            # ==========================================
            st.divider()
            st.subheader("Financial Impact Analysis")
            
            savings = data["savings"]
            if savings["estimated_savings"] > 0:
                with st.container(border=True):
                    st.markdown(f"<h3 style='text-align: center; color: #22c55e;'>Estimated Monthly Savings: ${savings['estimated_savings']:.2f}</h3>", unsafe_allow_html=True)
                    st.markdown(f"<p style='text-align: center;'>By consolidating AI operations, you can reduce execution costs by <strong>{savings['savings_percentage']:.1f}%</strong>.</p>", unsafe_allow_html=True)
                    
                    s_col1, s_col2 = st.columns(2)
                    s_col1.metric("Current Monthly Cost", f"${savings['current_monthly_cost']:.2f}")
                    s_col2.metric("Optimized Monthly Cost", f"${savings['optimized_monthly_cost']:.2f}")
            else:
                st.info("The workflow architecture is highly efficient. No significant AI cost reduction opportunities were identified.")

            # ==========================================
            # ISSUES & RECOMMENDATIONS
            # ==========================================
            st.divider()
            st.subheader("Security & Performance Audit")
            
            i_col1, i_col2 = st.columns(2)
            
            with i_col1:
                st.markdown(f"**Detected Issues ({len(data['issues'])})**")
                if not data['issues']:
                    st.success("No major technical issues detected.")
                else:
                    for issue in data['issues']:
                        if issue['severity'] == 'critical':
                            st.error(f"**{issue['title']}**\n\n{issue['description']}")
                        else:
                            st.warning(f"**{issue['title']}**\n\n{issue['description']}")

            with i_col2:
                st.markdown(f"**Strategic Recommendations ({len(data['recommendations'])})**")
                if not data['recommendations']:
                    st.info("No actionable recommendations at this time.")
                else:
                    for rec in data['recommendations']:
                        st.info(f"**{rec['title']}**\n\n**Action:** {rec['recommendation']}\n\n**Impact:** {rec['impact']}")

            # ==========================================
            # REPORT DOWNLOAD
            # ==========================================
            st.divider()
            st.subheader("Generate Deliverables")
            
            pdf_bytes = generate_pdf_report(
                workflow_name=workflow_name,
                overall_score=data["overall_score"],
                savings=data["savings"],
                issues=data["issues"],
                recommendations=data["recommendations"]
            )
            
            safe_name = workflow_name.replace(" ", "_").replace("/", "_").replace("\\", "_")
            
            st.download_button(
                label="Download Professional PDF Report",
                data=pdf_bytes,
                file_name=f"{safe_name}_Audit_Report.pdf",
                mime="application/pdf",
                use_container_width=True,
                type="primary"
            )
            
    except json.JSONDecodeError:
        st.error("Invalid JSON file. Please ensure you uploaded a valid n8n workflow export.")
    except Exception as error:
        st.error(f"System Error: {error}")