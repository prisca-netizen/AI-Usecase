"""Execution Agents - Bronze, Silver, Gold layer transformations"""
import os
import json
import logging
import pandas as pd
import uuid
from typing import List, Dict, Any
from idamp.utils import save_parquet, load_parquet, save_json, ensure_dir
from idamp.constants import BRONZE_PATH, SILVER_PATH, GOLD_PATH

logger = logging.getLogger("idamp.agents")

class BronzeAgent:
    """Bronze Layer Agent - CSV to Parquet ingestion with metadata"""
    
    @staticmethod
    def execute(df: pd.DataFrame, filename: str, source_file: str = "") -> str:
        """
        Execute Bronze layer ingestion: CSV → Parquet with metadata
        
        Args:
            df: input DataFrame
            filename: output filename (without extension)
            source_file: original source file path
            
        Returns:
            str: path to Bronze parquet file
        """
        ensure_dir(BRONZE_PATH)
        
        # No null handling in Bronze - raw ingestion only
        bronze_path = os.path.join(BRONZE_PATH, f"{filename}_bronze.parquet")
        save_parquet(df, bronze_path)
        
        # Save metadata
        metadata = {
            "filename": filename,
            "rows": len(df),
            "columns": list(df.columns),
            "dtypes": {col: str(df[col].dtype) for col in df.columns},
            "source_file": source_file,
            "layer": "bronze"
        }
        meta_path = bronze_path.replace(".parquet", ".meta.json")
        save_json(metadata, meta_path)
        
        logger.info(f"Bronze: {filename} → {bronze_path} ({len(df)} rows)")
        return bronze_path

class SilverAgent:
    """Silver Layer Agent - data cleansing (nulls, dedup, type casting, standardization)"""
    
    @staticmethod
    def execute(bronze_path: str, filename: str = None) -> str:
        """
        Execute Silver layer cleansing
        
        Args:
            bronze_path: path to Bronze parquet file
            filename: output filename (without extension)
            
        Returns:
            str: path to Silver parquet file
        """
        ensure_dir(SILVER_PATH)
        
        df = load_parquet(bronze_path)
        if filename is None:
            filename = os.path.basename(bronze_path).replace("_bronze.parquet", "")
        
        # 1. Handle nulls - fill numeric with 0, string with ""
        for col in df.select_dtypes(include=['number']).columns:
            df[col] = df[col].fillna(0)
        for col in df.select_dtypes(include=['object']).columns:
            df[col] = df[col].fillna("")
        
        # 2. Remove duplicates
        df = df.drop_duplicates()
        
        # 3. Type casting - ensure proper types
        for col in df.select_dtypes(include=['float']).columns:
            if (df[col] == df[col].astype(int)).all():
                df[col] = df[col].astype(int)
        
        # 4. Add surrogate key if not present
        if '_id' not in df.columns:
            df.insert(0, '_id', range(1, len(df) + 1))
        
        silver_path = os.path.join(SILVER_PATH, f"{filename}_silver.parquet")
        save_parquet(df, silver_path)
        
        metadata = {
            "filename": filename,
            "rows": len(df),
            "columns": list(df.columns),
            "transformations": ["fill_nulls", "dedup", "cast_types", "surrogate_key"],
            "layer": "silver"
        }
        meta_path = silver_path.replace(".parquet", ".meta.json")
        save_json(metadata, meta_path)
        
        logger.info(f"Silver: {filename} → {silver_path} ({len(df)} rows)")
        return silver_path

class GoldAgent:
    """Gold Layer Agent - analytics-ready materialisation with joins and aggregations"""
    
    @staticmethod
    def execute(silver_paths: List[str], intent: str = "", filename: str = "gold_master") -> str:
        """
        Execute Gold layer materialisation: joins, aggregations, intent-driven transformation
        
        Args:
            silver_paths: list of Silver parquet file paths
            intent: business intent/question in plain English
            filename: output filename (without extension)
            
        Returns:
            str: path to Gold parquet file
        """
        ensure_dir(GOLD_PATH)
        
        # Load all Silver tables
        dfs = [load_parquet(p) for p in silver_paths]
        
        if not dfs:
            logger.warning("No Silver files provided for Gold materialisation")
            return ""
        
        # Concatenate all tables
        df = pd.concat(dfs, ignore_index=True)
        
        # Intent-driven transformations
        if intent:
            intent_lower = intent.lower()
            
            # Check for aggregation requests
            if any(word in intent_lower for word in ["sum", "total", "aggregate", "group"]):
                numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
                if numeric_cols:
                    # Perform groupby on categorical columns if present
                    categorical = df.select_dtypes(include=['object', 'string']).columns.tolist()
                    if categorical:
                        df = df.groupby(categorical, as_index=False)[numeric_cols].sum()
                    else:
                        df = df[numeric_cols].sum().to_frame().T
            
            # Check for distinct/unique
            elif any(word in intent_lower for word in ["distinct", "unique"]):
                df = df.drop_duplicates()
            
            # Check for sorting
            elif "order" in intent_lower or "sort" in intent_lower:
                numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
                if numeric_cols:
                    df = df.sort_values(numeric_cols[0], ascending=False)
        
        gold_path = os.path.join(GOLD_PATH, f"{filename}.parquet")
        save_parquet(df, gold_path)
        
        metadata = {
            "filename": filename,
            "rows": len(df),
            "columns": list(df.columns),
            "intent": intent,
            "layer": "gold"
        }
        meta_path = gold_path.replace(".parquet", ".meta.json")
        save_json(metadata, meta_path)
        
        logger.info(f"Gold: {filename} → {gold_path} ({len(df)} rows)")
        return gold_path

def bronze_agent_tool(df: pd.DataFrame, filename: str, source_file: str = "") -> str:
    """Tool wrapper for Bronze Agent"""
    return BronzeAgent.execute(df, filename, source_file)

def silver_agent_tool(bronze_path: str, filename: str = None) -> str:
    """Tool wrapper for Silver Agent"""
    return SilverAgent.execute(bronze_path, filename)

def gold_agent_tool(silver_paths: List[str], intent: str = "", filename: str = "gold_master") -> str:
    """Tool wrapper for Gold Agent"""
    return GoldAgent.execute(silver_paths, intent, filename)
