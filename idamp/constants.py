"""Global constants for IDAMP system"""

BRONZE_PATH = "data/bronze"
SILVER_PATH = "data/silver"
GOLD_PATH = "data/gold"
LOGS_PATH = "logs"

PHASE_PROFILE_BRONZE = "phase_1_profile_bronze"
PHASE_BRONZE_EXECUTE_SILVER = "phase_2_bronze_execute_silver"
PHASE_SILVER_EXECUTE_GOLD = "phase_3_silver_execute_gold"
PHASE_GOLD_EXECUTE_REPORT = "phase_4_gold_execute_report"

STTM_ACTIONS = ["copy", "rename", "aggregate", "cast", "fill_null", "dedup", "surrogate_key"]
STTM_TYPES = ["int", "float", "string", "datetime", "boolean"]
