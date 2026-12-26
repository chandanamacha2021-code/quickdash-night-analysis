import pandas as pd, numpy as np, json
orders=pd.read_csv("orders.csv"); customers=pd.read_csv("customers.csv")
stores=pd.read_csv("stores.csv"); exp=pd.read_csv("experiment_assignment.csv")
rc=pd.read_csv("cost_rider_by_hour.csv")
print("BEFORE",len(orders))
print("is_test",orders['is_test'].value_counts(dropna=False))
print("source",orders['source_system'].value_counts(dropna=False))
print("status gmv mean"); print(orders.groupby('status')['gmv'].agg(['count','mean','min','max']))
# cleaning
df=orders.drop_duplicates(subset=['order_id'],keep='first').copy()
print("after dedupe",len(df))
df=df[~df['is_test'].astype(str).str.lower().isin(['1','true','yes','t'])]
print("after test remove",len(df))
city_map={'bengaluru':'Bengaluru','bangalore':'Bengaluru','blr':'Bengaluru','mumbai':'Mumbai','bombay':'Mumbai','gurugram':'Gurugram','gurgaon':'Gurugram','hyderabad':'Hyderabad','hyd':'Hyderabad'}
df['city_clean']=df['city'].astype(str).str.strip().str.lower().map(city_map)
# timestamp IST
def parse_time(row):
    s=str(row['created_at'])
    if s.endswith('Z') or row['source_system']=='legacy_pos':
        return pd.to_datetime(s,utc=True).tz_convert('Asia/Kolkata').tz_localize(None)
    return pd.to_datetime(s)
df['created_ist']=df.apply(parse_time,axis=1)
df['hour']=df['created_ist'].dt.hour; df['date']=df['created_ist'].dt.date
df['is_night']=df['hour'].between(0,3)
df.to_csv("cleaned_orders.csv",index=False)
delivered=df[df['status']=='DELIVERED'].copy()
print("\nQ1 delivered cleaned",len(delivered))
since=delivered[delivered['created_ist']>='2026-09-28']
night=since[since['is_night']]
print("Q2 night share since 28Sep",len(night),len(since),len(night)/len(since)*100)
print("Q3 night by city"); print(night.groupby('city_clean').size())
print("Q4 night by hour"); print(night.groupby('hour').agg(orders=('order_id','count'),aov=('gmv','mean')))
print("Q5 AOV night vs day since"); print(since.groupby('is_night')['gmv'].mean())
# margin
delivered=delivered.merge(rc,on='hour',how='left')
delivered['net_rev']=0.22*(delivered['gmv']-delivered['discount'].fillna(0))+delivered['delivery_fee'].fillna(0)
# night store cost per store-night
sn=delivered[delivered['is_night']].groupby(['store_id','date']).size().rename('cnt').reset_index()
sn['store_cost_per_order']=2300/sn['cnt']
delivered=delivered.merge(sn,on=['store_id','date'],how='left')
delivered['store_cost_per_order']=delivered['store_cost_per_order'].fillna(0)
delivered['margin']=delivered['net_rev']-delivered['rider_cost_per_order']-7-delivered['store_cost_per_order']
since2=delivered[delivered['created_ist']>='2026-09-28']
print("Q6 margin per order night vs day"); print(since2.groupby('is_night')['margin'].agg(['count','mean','sum']))
print("Q7 margin by hour night"); print(since2[since2['is_night']].groupby('hour')['margin'].agg(['count','mean','sum']))
print("Q8 ontime night vs day")
since2=since2.copy(); since2['ontime']=since2['delivered_minutes']<=since2['promised_minutes']
print(since2.groupby('is_night')['ontime'].mean()*100)
print("Q9 repeat night customers")
nc=night.groupby('customer_id').size(); print("night customers",len(nc),"repeat>=2",(nc>=2).mean()*100)
print("Q10 top stores night"); print(night.groupby('store_id').size().sort_values(ascending=False).head(10))
print("Q11 weekly night orders")
night2=night.copy(); night2['week']=night2['created_ist'].dt.to_period('W').apply(lambda r:r.start_time)
print(night2.groupby('week').size())
print("Q12 experiment")
e=since.merge(exp,on='customer_id',how='inner'); en=e[e['is_night']]
g=en.groupby('experiment_group').agg(orders=('order_id','count'),users=('customer_id','nunique'),aov=('gmv','mean'))
g['orders_per_user']=g['orders']/exp.groupby('experiment_group')['customer_id'].nunique()
print(g)
print("exp users total"); print(exp['experiment_group'].value_counts())
delivered.to_csv("delivered_with_margin.csv",index=False)
print("\nDONE")