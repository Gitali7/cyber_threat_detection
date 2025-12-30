import pandas as pd
from sklearn.preprocessing import MinMaxScaler
import numpy as np

def load_data(filepath):
    """
    Load data from a CSV file.
    """
    try:
        data = pd.read_csv(filepath)
        return data
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def preprocess_data(data):
    """
    Preprocess the data:
    1. Handle missing values (if any).
    2. Encode categorical variables (one-hot or label encoding).
    3. Normalize numerical features.
    
    Returns:
        processed_data (DataFrame): Data ready for the model.
        scaler (MinMaxScaler): fitted scaler for future use.
    """
    # Copy data to avoid warnings
    df = data.copy()
    
    # Drop potential label columns if we are doing purely unsupervised detection on features
    # But usually we keep them for validation. Let's separate them if they exist.
    # Common label column names in KDD/IDS datasets: 'label', 'class', 'attack_cat'
    y = None
    label_cols = [col for col in ['label', 'class', 'attack_cat'] if col in df.columns]
    
    if label_cols:
        y = df[label_cols[0]]
        df = df.drop(columns=label_cols)
    
    # 1. Handle missing (simple fill for demo)
    df = df.fillna(0)
    
    # 2. Encode categorical
    # Select object columns
    cat_cols = df.select_dtypes(include=['object']).columns
    
    # [FIX] Drop high cardinality columns (like IDs) to prevent MemoryError
    # If a column has too many unique values, it's likely not useful for this unsupervised model and causes massive OHE expansion
    cols_to_drop = []
    for col in cat_cols:
        if df[col].nunique() > 50: # Threshold: excessive categories implies ID or non-categorical string
            cols_to_drop.append(col)
    
    if cols_to_drop:
        # print(f"Dropping high-cardinality columns: {cols_to_drop}") # Debug
        df = df.drop(columns=cols_to_drop)
        cat_cols = [c for c in cat_cols if c not in cols_to_drop]

    if len(cat_cols) > 0:
        df = pd.get_dummies(df, columns=cat_cols)
    
    # 3. Normalize
    scaler = MinMaxScaler()
    df_scaled = pd.DataFrame(scaler.fit_transform(df), columns=df.columns)
    
    return df_scaled, y, scaler
