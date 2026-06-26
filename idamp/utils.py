"""Utility functions for IDAMP system"""
import os
import json
import logging
from pathlib import Path
from datetime import datetime
import pandas as pd

def setup_logging():
    """Configure logging for the system"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"idamp_{timestamp}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger("idamp")

def ensure_dir(path: str) -> str:
    """Ensure directory exists"""
    Path(path).mkdir(parents=True, exist_ok=True)
    return path

def save_json(data: dict, filepath: str) -> None:
    """Save dict to JSON file"""
    ensure_dir(os.path.dirname(filepath))
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, default=str)

def load_json(filepath: str) -> dict:
    """Load dict from JSON file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_parquet(filepath: str) -> pd.DataFrame:
    """Load parquet to DataFrame"""
    return pd.read_parquet(filepath)

def save_parquet(df: pd.DataFrame, filepath: str) -> str:
    """Save DataFrame to parquet"""
    ensure_dir(os.path.dirname(filepath))
    df.to_parquet(filepath, index=False)
    return filepath

def load_csv(filepath: str) -> pd.DataFrame:
    """Load CSV to DataFrame"""
    return pd.read_csv(filepath)
