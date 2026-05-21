from data import load_or_generate_marketing_data

df = load_or_generate_marketing_data()
print('Loaded rows:', len(df))
spend_conv = df.groupby('Platform')[['Spend','Conversions']].sum().reset_index()
print('\nSpend vs Conversions by Platform:')
print(spend_conv.to_string(index=False))
