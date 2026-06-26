"""Data Profiler Agent - inspects raw CSV files and outputs profile JSON"""
import pandas as pd
import logging
from typing import Dict, Any
from idamp.utils import save_json

logger = logging.getLogger("idamp.profiler")

def profile_dataframe(df: pd.DataFrame, filename: str = "") -> Dict[str, Any]:
    """
    Profile a DataFrame and return statistics on all columns.
    
    Returns:
        dict: Profile with column stats and semantics
    """
    profile = {
        "filename": filename,
        "rows": len(df),
        "columns": len(df.columns),
        "columns_profile": {}
    }
    
    for col in df.columns:
        ser = df[col]
        dtype = str(ser.dtype)
        n_nulls = int(ser.isna().sum())
        n_unique = int(ser.nunique(dropna=True))
        
        # Infer semantics
        semantic = "unknown"
        if pd.api.types.is_integer_dtype(dtype):
            semantic = "integer"
        elif pd.api.types.is_float_dtype(dtype):
            semantic = "float"
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            semantic = "datetime"
        elif pd.api.types.is_bool_dtype(dtype):
            semantic = "boolean"
        else:
            semantic = "string"
        
        profile["columns_profile"][col] = {
            "dtype": dtype,
            "semantic": semantic,
            "n_nulls": n_nulls,
            "n_unique": n_unique,
            "pct_null": round(100 * n_nulls / len(df), 2) if len(df) > 0 else 0,
            "sample_values": ser.dropna().unique().tolist()[:5]
        }
    
    logger.info(f"Profiled {filename}: {len(df)} rows, {len(df.columns)} columns")
    return profile

def profile_agent_tool(csv_path: str, output_json: str) -> str:
    """
    Profiler Agent Tool: Load CSV, profile it, save profile JSON
    
    Args:
        csv_path: path to input CSV
        output_json: path to output profile.json
        
    Returns:
        str: path to output JSON
    """
    df = pd.read_csv(csv_path)
    profile = profile_dataframe(df, filename=csv_path)
    save_json(profile, output_json)
    logger.info(f"Profile saved to {output_json}")
    return output_json
