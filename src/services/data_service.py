import pandas as pd
import datetime
import datetime as dt

def load_data(filepath):
    """
    Load and clean sales data.
    """
    # Try reading with different encodings
    try:
        df = pd.read_csv(filepath, encoding='ISO-8859-1')
    except UnicodeDecodeError:
        df = pd.read_csv(filepath, encoding='utf-8')

    # Convert Order Date to datetime
    # The format in sample seen: 2/24/2003 0:00
    df['ORDERDATE'] = pd.to_datetime(df['ORDERDATE'])
    
    # Ensure SALES is numeric
    df['SALES'] = pd.to_numeric(df['SALES'], errors='coerce')
    
    # Create Year and Month columns for easier filtering
    df['YEAR_ID'] = df['ORDERDATE'].dt.year
    df['MONTH_ID'] = df['ORDERDATE'].dt.month
    df['MONTH_NAME'] = df['ORDERDATE'].dt.strftime('%B')
    
    return df
