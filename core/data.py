import pandas as pd
import os

folder = r'C:\Users\user\Desktop\Projects\Footy\Data\footy data'

for filename in os.listdir(folder):
    if not filename.endswith('.csv'):
        continue

    path = os.path.join(folder, filename)
    df = pd.read_csv(path)

    print(f'\n--- {filename} ---')
    print('Total rows:', len(df))
    print('Total columns:', len(df.columns))
    print('Missing values:', df.isna().sum().sum())

    if 'date' in df.columns:
        dates = pd.to_datetime(df['date'], errors='coerce')
        print('Date range:', dates.min(), 'to', dates.max())

    if 'transfer_date' in df.columns:
        dates = pd.to_datetime(df['transfer_date'], errors='coerce')
        print('Transfer date range:', dates.min(), 'to', dates.max())

    if 'player_id' in df.columns:
        print('Unique players:', df['player_id'].nunique())