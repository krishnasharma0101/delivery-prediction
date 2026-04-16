import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in kilometers
    
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(a))
    
    return R * c

def preprocess_data(df):
    df = df.copy()
    
    # Strip whitespace from string columns
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].astype(str).str.strip()
        
    # Replace empty strings with NaN
    df = df.replace({'nan': np.nan, 'None': np.nan, '': np.nan})
    
    df['Delivery_Time'] = pd.to_numeric(df['Delivery_Time'], errors='coerce')
    df = df.dropna(subset=['Delivery_Time'])
        
    # Convert numerical columns
    num_cols = ['Agent_Age', 'Agent_Rating']
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
        df[col] = df[col].fillna(df[col].median())
        
    # Distance feature
    df['Distance_km'] = haversine_distance(
        df['Store_Latitude'].astype(float),
        df['Store_Longitude'].astype(float),
        df['Drop_Latitude'].astype(float),
        df['Drop_Longitude'].astype(float)
    )
    
    # Date/Time features
    try:
        df['Order_Date'] = pd.to_datetime(df['Order_Date'])
        df['Day_of_Week'] = df['Order_Date'].dt.dayofweek
        df['Month'] = df['Order_Date'].dt.month
    except:
        pass
        
    # Categorical Encoding
    cat_cols = ['Weather', 'Traffic', 'Vehicle', 'Area', 'Category']
    le = LabelEncoder()
    for col in cat_cols:
        if col in df.columns:
            df[col] = df[col].fillna('Unknown').astype(str)
            df[col] = le.fit_transform(df[col])
        
    # Drop raw date/time and IDs for simplicity
    cols_to_drop = ['Order_ID', 'Order_Date', 'Order_Time', 'Pickup_Time', 
                    'Store_Latitude', 'Store_Longitude', 'Drop_Latitude', 'Drop_Longitude']
    df = df.drop(columns=[col for col in cols_to_drop if col in df.columns])
    
    return df

if __name__ == "__main__":
    print("Loading data...")
    df = pd.read_csv('amazon_delivery.csv')

    print("Preprocessing data...")
    df_processed = preprocess_data(df)

    X = df_processed.drop('Delivery_Time', axis=1)
    y = df_processed['Delivery_Time']

    print("Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Training XGBoost Regressor...")
    model = xgb.XGBRegressor(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42)
    model.fit(X_train, y_train)

    print("Evaluating model...")
    y_pred = model.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)

    print(f"Mean Absolute Error: {mae:.2f}")
    print(f"Root Mean Squared Error: {rmse:.2f}")
    print(f"R-squared: {r2:.4f}")

    model.save_model('xgboost_delivery_time.json')
    print("Model saved to 'xgboost_delivery_time.json'")
