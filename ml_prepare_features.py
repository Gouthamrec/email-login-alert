import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime, timedelta

# URL-encode special chars in your password:
# Goutham@#2006 -> Goutham%40%232006
DATABASE_URL = "mysql+pymysql://root:Goutham%40%232006@localhost/security_system"

def load_and_aggregate(minutes=5):
    engine = create_engine(DATABASE_URL)
    
    query = f"""
    SELECT username, status, ip_address, login_time
    FROM login_logs
    WHERE login_time > NOW() - INTERVAL {minutes} MINUTE
    """
    
    df = pd.read_sql(query, engine)
    
    if df.empty:
        print("No recent login data to analyze.")
        return None

    # Aggregate features for ML model
    failed_count = df[df['status'] == 'failed'].shape[0]
    success_count = df[df['status'] == 'success'].shape[0]
    unique_usernames = df['username'].nunique()
    
    # Time span in seconds between earliest and latest login_time
    time_span = (df['login_time'].max() - df['login_time'].min()).total_seconds()

    # Prepare DataFrame for ML
    features = pd.DataFrame([{
        'failed_count': failed_count,
        'success_count': success_count,
        'unique_usernames': unique_usernames,
        'time_span': time_span,
        # 'label': ''  # If training data, add labels here
    }])

    # Save features CSV
    features.to_csv("ml_features.csv", index=False)
    print("ML features dataset saved as ml_features.csv")
    return features

if __name__ == "__main__":
    load_and_aggregate(5)
