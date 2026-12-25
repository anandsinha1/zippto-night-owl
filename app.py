import pandas as pd, streamlit as st
st.set_page_config(page_title='Zippto Night Owl', layout='wide')

@st.cache_data
def load(): return pd.read_parquet('dashboard.parquet')
d = load()

st.title('Zippto Night Owl: do late-night orders make money?')
f = st.sidebar
city = f.multiselect('City', sorted(d.city.unique()))
band = f.multiselect('Hour band (IST)', sorted(d.band.unique()))
weeks = f.slider('Week (launch = week 9)', 1, 16, (9, 16))
grp = f.multiselect('Experiment group', sorted(d.grp.unique()))
for col, sel in (('city', city), ('band', band), ('grp', grp)):
    if sel: d = d[d[col].isin(sel)]
d = d[d.week.between(*weeks)]
if d.empty: st.warning('No orders match these filters.'); st.stop()

def kpis(x):
    n = x.groupby('customer_id').size()
    return {'Orders': len(x), 'GMV (Rs)': x.gmv.sum(), 'AOV (Rs)': x.gmv.mean(),
            'Margin/order (Rs)': x.cm.mean(), 'Repeat rate %': 100*(n >= 2).mean(),
            'On-time %': 100*x.on_time.mean()}

for col, (k, v) in zip(st.columns(6), kpis(d).items()):
    col.metric(k, f'{v:,.0f}' if k in ('Orders', 'GMV (Rs)') else f'{v:,.1f}')
st.caption('Margin = 22% of (GMV - discount) + delivery fee - rider - packaging - night store cost '
           '(spread over night orders in the same city and week). Refunds are not deducted. '
           'Repeat rate = share of customers in this selection with 2+ orders.')

metric = st.selectbox('Weekly trend', list(kpis(d)))
split = st.radio('Split by', ['city', 'band', 'grp'], horizontal=True)
t = pd.DataFrame([{'week': w, split: s, metric: kpis(x)[metric]} for (w, s), x in d.groupby(['week', split])])
st.line_chart(t.pivot(index='week', columns=split, values=metric))

st.subheader('Drill down: city > store > orders')
table = lambda g: pd.DataFrame({k: kpis(x) for k, x in g}).T.round(1)
st.dataframe(table(d.groupby('city')))
c = st.selectbox('City to open', sorted(d.city.unique()))
dc = d[d.city == c]
st.dataframe(table(dc.groupby('store_id')))
s = st.selectbox('Store to open', sorted(dc.store_id.unique()))
st.dataframe(dc[dc.store_id == s].sort_values('ts_ist', ascending=False).head(500), hide_index=True)

st.subheader('Experiment: free-delivery lift in night orders per user')
w = pd.read_csv('weekly_lift.csv').set_index('week')
st.line_chart(w[['lift_pct', 'lo', 'hi']])
st.caption('All assigned users, 95% CI. Not affected by the filters above.')
st.dataframe(pd.read_csv('experiment_results.csv'), hide_index=True)
