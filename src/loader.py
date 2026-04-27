import pandas as pd
import os
import logging

logger= logging.getLogger(__name__)

def load_employees(file_path):
    if not os.path.exists(file_path):
        logger.error(f"File {file_path} does not exist.")
        raise FileNotFoundError(f"File {file_path} does not exist.")
        
    df= pd.read_csv(file_path)
    if df.empty:
        logger.error(f"File {file_path} is empty.")
        raise ValueError("File is empty.")
           
    return df

def load_attendance(file_path):
    if not os.path.exists(file_path):
        logger.error(f"File {file_path} does not exist.")
        raise FileNotFoundError(f"File {file_path} does not exist.")
    df= pd.read_csv(file_path)
    if df.empty:
        logger.error(f"File {file_path} is empty.")
        raise ValueError("File is empty.")
        
    return df
