import pandas as pd

def transform_data(df):
    print("  [Transform] Cleaning and formatting raw data...")
    
    # 1. Clean Revenue (Remove '$' and convert to float)
    df['revenue'] = df['revenue_string'].str.replace('$', '', regex=False).astype(float)
    
    # 2. Convert Date String to Date Object and generate Date Key (YYYYMMDD)
    df['date'] = pd.to_datetime(df['date_string'])
    df['date_key'] = df['date'].dt.strftime('%Y%m%d').astype(int)
    
    # 3. Drop the messy string columns (We only want the clean ones)
    clean_df = df[['property_id', 'room_id', 'date_key', 'revenue', 'reservation_id']]
    
    # 4. Handle any missing values (drop rows where revenue is NULL)
    clean_df = clean_df.dropna()
    
    print(f"  [Transform] Data cleaned successfully. {len(clean_df)} rows ready for warehouse.")
    return clean_df