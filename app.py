"""Main Streamlit Application for IDAMP"""
import streamlit as st
import pandas as pd
import os
from pathlib import Path
from idamp.supervisor import SupervisorAgent
from idamp.utils import setup_logging, load_json

# Setup logging
logger = setup_logging()

st.set_page_config(page_title="IDAMP - Intent-Driven Agentic Medallion Pipeline", layout="wide")

st.title("🏛️ IDAMP - Intent-Driven Agentic Medallion Pipeline")
st.markdown("""
**Transform raw data through Bronze → Silver → Gold layers with Human-in-the-Loop (HITL) approvals at critical checkpoints.**
""")

# Initialize session state
if 'supervisor' not in st.session_state:
    st.session_state.supervisor = SupervisorAgent()
    st.session_state.phase = 0
    st.session_state.csv_paths = []
    st.session_state.intent = ""
    st.session_state.bronze_approved = False
    st.session_state.silver_approved = False
    st.session_state.gold_approved = False
    st.session_state.bronze_paths = []
    st.session_state.silver_paths = []
    st.session_state.gold_path = ""
    st.session_state.report_path = ""

st.sidebar.header("Pipeline Status")
st.sidebar.info(f"📍 Phase: {st.session_state.phase}")
st.sidebar.write(f"✓ Bronze: {st.session_state.bronze_approved}")
st.sidebar.write(f"✓ Silver: {st.session_state.silver_approved}")
st.sidebar.write(f"✓ Gold: {st.session_state.gold_approved}")

# ============================================================================
# PHASE 0: CSV UPLOAD & INTENT CAPTURE
# ============================================================================

st.header("Phase 0: Data Upload & Intent Capture")

uploaded_files = st.file_uploader("📁 Upload CSV files", type=['csv'], accept_multiple_files=True)

if uploaded_files:
    st.session_state.csv_paths = []
    for uploaded_file in uploaded_files:
        # Save uploaded file
        save_path = f"inputs/{uploaded_file.name}"
        os.makedirs("inputs", exist_ok=True)
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.session_state.csv_paths.append(save_path)
    
    st.success(f"✓ Uploaded {len(uploaded_files)} file(s)")
    
    for csv_path in st.session_state.csv_paths:
        df = pd.read_csv(csv_path)
        with st.expander(f"Preview: {os.path.basename(csv_path)}"):
            st.dataframe(df.head(10))
            st.write(f"Rows: {len(df)} | Columns: {len(df.columns)}")

st.session_state.intent = st.text_input("💡 Business Intent", placeholder="e.g., What is the total sales by region?")

if st.button("▶️ Start Pipeline (Phase 1)", key="start_phase1"):
    if st.session_state.csv_paths and st.session_state.intent:
        st.session_state.phase = 1
        st.rerun()
    else:
        st.error("Please upload CSV files and enter a business intent")

# ============================================================================
# PHASE 1: PROFILE & BRONZE STTM WITH HITL GATE
# ============================================================================

if st.session_state.phase >= 1:
    st.divider()
    st.header("Phase 1: Profile Data & Generate Bronze STTM")
    
    if not st.session_state.bronze_approved:
        st.info("🔍 Profiling data and generating Bronze STTM rules...")
        
        try:
            profiles, sttm_bronze_path = st.session_state.supervisor.phase_1_profile_bronze_sttm(
                st.session_state.csv_paths
            )
            
            # Display profiles
            st.subheader("📊 Data Profiles")
            for csv_path, profile in profiles.items():
                with st.expander(f"Profile: {os.path.basename(csv_path)}"):
                    st.json(profile)
            
            # Display Bronze STTM
            st.subheader("📋 Proposed Bronze STTM")
            if os.path.exists(sttm_bronze_path):
                sttm_text = open(sttm_bronze_path).read()
                st.text_area("Bronze STTM Rules", value=sttm_text, height=200, disabled=True)
            
            # HITL Gate
            st.warning("🛑 HUMAN APPROVAL REQUIRED")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Approve Bronze STTM", key="approve_bronze"):
                    st.session_state.bronze_approved = True
                    st.session_state.phase = 2
                    st.success("Bronze STTM approved! Proceeding to Phase 2...")
                    st.rerun()
            with col2:
                if st.button("❌ Reject & Revise", key="reject_bronze"):
                    st.error("Bronze STTM rejected. Please upload different files.")
        
        except Exception as e:
            st.error(f"Error in Phase 1: {str(e)}")
            logger.exception(f"Phase 1 error: {str(e)}")

# ============================================================================
# PHASE 2: BRONZE EXECUTE & SILVER STTM WITH HITL GATE
# ============================================================================

if st.session_state.phase >= 2 and st.session_state.bronze_approved:
    st.divider()
    st.header("Phase 2: Execute Bronze & Generate Silver STTM")
    
    if not st.session_state.silver_approved:
        st.info("⚙️ Executing Bronze ingestion and generating Silver STTM rules...")
        
        try:
            bronze_paths, sttm_silver_path = st.session_state.supervisor.phase_2_bronze_execute_silver_sttm(
                st.session_state.csv_paths,
                bronze_approved=True
            )
            st.session_state.bronze_paths = bronze_paths
            
            # Display Bronze outputs
            st.subheader("✓ Bronze Layer Outputs")
            for bronze_path in bronze_paths:
                st.write(f"📦 {os.path.basename(bronze_path)}")
            
            # Display Silver STTM
            st.subheader("📋 Proposed Silver STTM")
            if os.path.exists(sttm_silver_path):
                sttm_text = open(sttm_silver_path).read()
                st.text_area("Silver STTM Rules", value=sttm_text, height=200, disabled=True)
            
            # HITL Gate
            st.warning("🛑 HUMAN APPROVAL REQUIRED")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Approve Silver STTM", key="approve_silver"):
                    st.session_state.silver_approved = True
                    st.session_state.phase = 3
                    st.success("Silver STTM approved! Proceeding to Phase 3...")
                    st.rerun()
            with col2:
                if st.button("❌ Reject & Revise", key="reject_silver"):
                    st.error("Silver STTM rejected.")
        
        except Exception as e:
            st.error(f"Error in Phase 2: {str(e)}")
            logger.exception(f"Phase 2 error: {str(e)}")

# ============================================================================
# PHASE 3: SILVER EXECUTE & GOLD STTM WITH HITL GATE
# ============================================================================

if st.session_state.phase >= 3 and st.session_state.silver_approved:
    st.divider()
    st.header("Phase 3: Execute Silver & Generate Gold STTM")
    
    if not st.session_state.gold_approved:
        st.info("⚙️ Executing Silver cleansing and generating Gold STTM rules...")
        
        try:
            silver_paths, sttm_gold_path = st.session_state.supervisor.phase_3_silver_execute_gold_sttm(
                st.session_state.bronze_paths,
                silver_approved=True
            )
            st.session_state.silver_paths = silver_paths
            
            # Display Silver outputs
            st.subheader("✓ Silver Layer Outputs")
            for silver_path in silver_paths:
                st.write(f"📦 {os.path.basename(silver_path)}")
            
            # Display Gold STTM
            st.subheader("📋 Proposed Gold STTM")
            if os.path.exists(sttm_gold_path):
                sttm_text = open(sttm_gold_path).read()
                st.text_area("Gold STTM Rules", value=sttm_text, height=200, disabled=True)
            
            # HITL Gate
            st.warning("🛑 HUMAN APPROVAL REQUIRED")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Approve Gold STTM", key="approve_gold"):
                    st.session_state.gold_approved = True
                    st.session_state.phase = 4
                    st.success("Gold STTM approved! Proceeding to Phase 4...")
                    st.rerun()
            with col2:
                if st.button("❌ Reject & Revise", key="reject_gold"):
                    st.error("Gold STTM rejected.")
        
        except Exception as e:
            st.error(f"Error in Phase 3: {str(e)}")
            logger.exception(f"Phase 3 error: {str(e)}")

# ============================================================================
# PHASE 4: GOLD EXECUTE & GENERATE REPORT (NO GATE)
# ============================================================================

if st.session_state.phase >= 4 and st.session_state.gold_approved:
    st.divider()
    st.header("Phase 4: Execute Gold & Generate Report")
    
    if not st.session_state.report_path:
        st.info("🏆 Executing Gold materialisation and generating executive report...")
        
        try:
            gold_path, report_path = st.session_state.supervisor.phase_4_gold_execute_report(
                st.session_state.silver_paths,
                st.session_state.intent,
                gold_approved=True
            )
            st.session_state.gold_path = gold_path
            st.session_state.report_path = report_path
            
            st.success("✅ Pipeline Complete!")
            
        except Exception as e:
            st.error(f"Error in Phase 4: {str(e)}")
            logger.exception(f"Phase 4 error: {str(e)}")
    
    if st.session_state.report_path and os.path.exists(st.session_state.report_path):
        st.subheader("📊 Executive Report")
        
        # Display report
        with open(st.session_state.report_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
            st.components.v1.html(html_content, height=800, scrolling=True)
        
        # Download options
        col1, col2 = st.columns(2)
        with col1:
            with open(st.session_state.report_path, 'r') as f:
                st.download_button(
                    label="📥 Download HTML Report",
                    data=f.read(),
                    file_name="idamp_report.html",
                    mime="text/html"
                )
        
        with col2:
            if st.session_state.gold_path:
                st.write("✅ Gold Parquet saved to:")
                st.code(st.session_state.gold_path)

# ============================================================================
# SIDEBAR: SUMMARY & HISTORY
# ============================================================================

st.sidebar.divider()
st.sidebar.header("Execution History")
for phase, status in st.session_state.supervisor.get_phase_history():
    st.sidebar.write(f"{phase}: {status}")
