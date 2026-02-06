import pytest
import pandas as pd
import numpy as np

@pytest.fixture
def sample_df():
    """
    Creates a small, deterministic dataframe for testing analytics logic.
    """
    data = {
        'ORDERNUMBER': [1, 2, 3, 4, 5, 6, 7, 8],
        'QUANTITYORDERED': [10, 20, 15, 10, 5, 50, 60, 10],
        'PRICEEACH': [100, 50, 80, 100, 20, 200, 200, 100],
        'SALES': [1000.0, 1000.0, 1200.0, 1000.0, 100.0, 10000.0, 12000.0, 1000.0],
        'ORDERDATE': pd.to_datetime([
            '2023-01-01', '2023-01-05', '2023-01-10', '2023-02-01', 
            '2023-02-15', '2023-03-01', '2023-03-05', '2023-04-01'
        ]),
        'STATUS': ['Shipped']*8,
        'PRODUCTLINE': ['Classic Cars', 'Vintage Cars', 'Classic Cars', 'Trains', 'Trains', 'Planes', 'Planes', 'Classic Cars'],
        'PRODUCTCODE': ['S10_1', 'S10_2', 'S10_1', 'S20_1', 'S20_1', 'S30_1', 'S30_1', 'S10_1'],
        'CUSTOMERNAME': ['Client A', 'Client B', 'Client A', 'Client C', 'Client C', 'Client D', 'Client D', 'Client A'],
        'CITY': ['NYC', 'Paris', 'NYC', 'London', 'London', 'Tokyo', 'Tokyo', 'NYC'],
        'COUNTRY': ['USA', 'France', 'USA', 'UK', 'UK', 'Japan', 'Japan', 'USA'],
        'DEALSIZE': ['Small', 'Small', 'Medium', 'Small', 'Small', 'Large', 'Large', 'Small'],
        'MSRP': [110, 60, 90, 110, 25, 220, 220, 110],
        'TERRITORY': ['NA', 'EMEA', 'NA', 'EMEA', 'EMEA', 'APAC', 'APAC', 'NA'],
        'YEAR_ID': [2023]*8
    }
    return pd.DataFrame(data)
