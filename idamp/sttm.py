"""STTM Generator Agent - generates Source-to-Target Mapping rules"""
import pandas as pd
import io
import csv
import logging
from typing import List, Dict, Any

logger = logging.getLogger("idamp.sttm")

def generate_sttm_for_layer(df: pd.DataFrame, layer: str = "bronze") -> str:
    """
    Generate STTM (Source-to-Target Mapping) CSV rules for a layer.
    
    Args:
        df: input DataFrame
        layer: "bronze", "silver", or "gold"
        
    Returns:
        str: CSV string with STTM rules
    """
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["source_column", "target_column", "action", "target_type", "comments"])
    
    for col in df.columns:
        dtype = str(df[col].dtype)
        action = "copy"
        target_type = "string"
        comments = ""
        
        # Type mapping
        if pd.api.types.is_integer_dtype(dtype):
            target_type = "int"
        elif pd.api.types.is_float_dtype(dtype):
            target_type = "float"
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            target_type = "datetime"
            comments = "Date standardization applied"
        elif pd.api.types.is_bool_dtype(dtype):
            target_type = "boolean"
        
        # Layer-specific transformations
        if layer == "silver":
            n_nulls = df[col].isna().sum()
            if n_nulls > 0:
                action = "fill_null"
                comments = f"Handle {n_nulls} null values"
            if target_type == "datetime":
                action = "cast"
                comments = "Standardize datetime format"
        
        elif layer == "gold":
            n_unique = df[col].nunique()
            # Suggest aggregations for numeric columns with low cardinality
            if pd.api.types.is_numeric_dtype(dtype) and n_unique < 50:
                action = "aggregate"
                comments = "Consider aggregation"
        
        writer.writerow([col, col, action, target_type, comments])
    
    csv_str = out.getvalue()
    logger.info(f"Generated STTM for layer '{layer}' with {len(df.columns)} columns")
    return csv_str

def sttm_agent_tool(df: pd.DataFrame, layer: str, output_csv: str) -> str:
    """
    STTM Generator Tool: Generate and save STTM CSV for a layer
    
    Args:
        df: input DataFrame
        layer: "bronze", "silver", or "gold"
        output_csv: path to output STTM CSV
        
    Returns:
        str: path to output CSV
    """
    sttm_csv = generate_sttm_for_layer(df, layer)
    with open(output_csv, 'w', encoding='utf-8') as f:
        f.write(sttm_csv)
    logger.info(f"STTM saved to {output_csv}")
    return output_csv
