"""Supervisor Agent - orchestrates phases and manages HITL (Human-in-the-Loop) approvals"""
import logging
from typing import List, Dict, Any, Tuple
import pandas as pd
from idamp.profiler import profile_agent_tool
from idamp.sttm import sttm_agent_tool
from idamp.agents import bronze_agent_tool, silver_agent_tool, gold_agent_tool
from idamp.reporter import reporter_agent_tool
from idamp.utils import load_json, save_json, ensure_dir

logger = logging.getLogger("idamp.supervisor")

class SupervisorAgent:
    """Orchestrates all IDAMP phases and manages HITL checkpoints"""
    
    def __init__(self):
        self.phase_history = []
        self.approvals = {}
    
    def phase_1_profile_bronze_sttm(self, csv_paths: List[str]) -> Tuple[Dict, str]:
        """
        Phase 1: Profile data and generate Bronze STTM
        
        Output: profile.json, sttm_bronze.csv
        HITL Gate: human approves Bronze STTM
        """
        logger.info("=== PHASE 1: Profile & Bronze STTM ===")
        ensure_dir("outputs")
        
        profiles = {}
        dfs = {}
        
        # Profile all CSVs
        for csv_path in csv_paths:
            df = pd.read_csv(csv_path)
            dfs[csv_path] = df
            profile_json = f"outputs/profile_{csv_path.split('/')[-1].replace('.csv', '.json')}"
            profile_agent_tool(csv_path, profile_json)
            profiles[csv_path] = load_json(profile_json)
            logger.info(f"Profiled: {csv_path}")
        
        # Generate Bronze STTM
        # For now, use first CSV as template
        if csv_paths:
            first_csv = csv_paths[0]
            df = dfs[first_csv]
            sttm_bronze = f"outputs/sttm_bronze.csv"
            sttm_agent_tool(df, "bronze", sttm_bronze)
            logger.info(f"Generated Bronze STTM: {sttm_bronze}")
        
        self.phase_history.append(("Phase 1", "Completed"))
        return profiles, sttm_bronze
    
    def phase_2_bronze_execute_silver_sttm(self, csv_paths: List[str], bronze_approved: bool) -> Tuple[List[str], str]:
        """
        Phase 2: Execute Bronze layer and generate Silver STTM
        
        Prerequisites: Phase 1 Bronze STTM approved (HITL gate)
        Output: *_bronze.parquet files, sttm_silver.csv
        HITL Gate: human approves Silver STTM
        """
        if not bronze_approved:
            logger.warning("Phase 2: Bronze STTM not approved, skipping")
            return [], ""
        
        logger.info("=== PHASE 2: Bronze Execute & Silver STTM ===")
        ensure_dir("outputs")
        
        bronze_paths = []
        
        # Execute Bronze for each CSV
        for csv_path in csv_paths:
            df = pd.read_csv(csv_path)
            filename = csv_path.split('/')[-1].replace('.csv', '')
            bronze_path = bronze_agent_tool(df, filename, csv_path)
            bronze_paths.append(bronze_path)
            logger.info(f"Bronze executed: {bronze_path}")
        
        # Generate Silver STTM from first Bronze
        if bronze_paths:
            df_silver = pd.read_parquet(bronze_paths[0])
            sttm_silver = f"outputs/sttm_silver.csv"
            sttm_agent_tool(df_silver, "silver", sttm_silver)
            logger.info(f"Generated Silver STTM: {sttm_silver}")
        
        self.phase_history.append(("Phase 2", "Completed"))
        return bronze_paths, sttm_silver
    
    def phase_3_silver_execute_gold_sttm(self, bronze_paths: List[str], silver_approved: bool) -> Tuple[List[str], str]:
        """
        Phase 3: Execute Silver layer and generate Gold STTM
        
        Prerequisites: Phase 2 Silver STTM approved (HITL gate)
        Output: *_silver.parquet files, sttm_gold.csv
        HITL Gate: human approves Gold STTM
        """
        if not silver_approved:
            logger.warning("Phase 3: Silver STTM not approved, skipping")
            return [], ""
        
        logger.info("=== PHASE 3: Silver Execute & Gold STTM ===")
        ensure_dir("outputs")
        
        silver_paths = []
        
        # Execute Silver for each Bronze
        for bronze_path in bronze_paths:
            silver_path = silver_agent_tool(bronze_path)
            silver_paths.append(silver_path)
            logger.info(f"Silver executed: {silver_path}")
        
        # Generate Gold STTM
        if silver_paths:
            df_gold = pd.read_parquet(silver_paths[0])
            sttm_gold = f"outputs/sttm_gold.csv"
            sttm_agent_tool(df_gold, "gold", sttm_gold)
            logger.info(f"Generated Gold STTM: {sttm_gold}")
        
        self.phase_history.append(("Phase 3", "Completed"))
        return silver_paths, sttm_gold
    
    def phase_4_gold_execute_report(self, silver_paths: List[str], intent: str, gold_approved: bool) -> Tuple[str, str]:
        """
        Phase 4: Execute Gold layer and generate report
        
        Prerequisites: Phase 3 Gold STTM approved (HITL gate)
        Output: *.parquet (Gold tables), report.html
        No gate — pipeline complete
        """
        if not gold_approved:
            logger.warning("Phase 4: Gold STTM not approved, skipping")
            return "", ""
        
        logger.info("=== PHASE 4: Gold Execute & Report ===")
        ensure_dir("outputs")
        
        # Execute Gold
        gold_path = gold_agent_tool(silver_paths, intent, "gold_master")
        logger.info(f"Gold executed: {gold_path}")
        
        # Generate Report
        report_path = reporter_agent_tool(gold_path, intent, "outputs/report.html")
        logger.info(f"Report generated: {report_path}")
        
        self.phase_history.append(("Phase 4", "Completed"))
        return gold_path, report_path
    
    def get_phase_history(self) -> List[Tuple[str, str]]:
        """Get execution history"""
        return self.phase_history
