import json, pandas as pd, plotly.express as px, streamlit as st
st.set_page_config('Zippto Night Owl',page_icon='🦉',layout='wide')
@st.cache_data
def load(): return pd.read_parquet('data/orders.parquet'), json.load(open('data/results.json'))
df,R=load(); f=R['facts']
st.title('🦉 Zippto Night Owl')
st.markdown(f"**Verdict:** keep nights on a leash, stop free delivery. Since launch each night order earns **₹{f['night_cm']:.2f}** against **₹{f['day_cm']:.2f}** by day.")
s=st.sidebar; s.header('Filters')
period=s.radio('Period',['Since launch','Before launch','All 16 weeks'])
city=s.multiselect('City',sorted(df.city.unique()),placeholder='All')
band=s.multiselect('Hour band',sorted(df.band.unique()),placeholder='All')
wk=s.slider('Week',1,16,(1,16)); grp=s.multiselect('Experiment group',['free_delivery','control'],placeholder='All')
ref=s.toggle('Deduct refunds from margin',False)
s.caption('Night = 00:00-04:00 IST. Store cost (₹2,300 per store-night) is spread over that night’s orders.')
d=df[df.week.between(*wk)]
if period!='All 16 weeks': d=d[d.post==(period=='Since launch')]
for col,sel in [('city',city),('band',band),('grp',grp)]:
    if sel: d=d[d[col].isin(sel)]
if d.empty: st.warning('No orders match these filters.'); st.stop()
d=d.assign(margin=d.cm-(d.refund if ref else 0))
k=st.columns(6); n=d.groupby('customer_id').size()
for c,(lab,val) in zip(k,[('Orders',f'{len(d):,}'),('GMV',f'₹{d.gmv.sum()/1e7:.2f} Cr'),('AOV',f'₹{d.gmv.mean():.0f}'),('Margin / order',f'₹{d.margin.mean():.2f}'),('Repeat rate',f'{(n>=2).mean():.1%}'),('On-time',f'{d.ontime.mean():.1%}')]): c.metric(lab,val)
def show(fig,c=st): fig.update_layout(template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)'); c.plotly_chart(fig,width='stretch')
sign=['#FF6B6B','#2EC4B6']
tabs=st.tabs(['Trends','Unit economics','Experiment','Forecast','12 answers','Data quality','Drill-down'])
with tabs[0]:
    g=d.groupby(['week','night'],as_index=False).agg(orders=('gmv','size'),aov=('gmv','mean'),margin=('margin','mean'),ontime=('ontime','mean'))
    g['time']=g.night.map({True:'Night',False:'Day'})
    cols=st.columns(2)
    for i,(m,t) in enumerate([('orders','Orders'),('aov','AOV (₹)'),('margin','Margin per order (₹)'),('ontime','On-time share')]):
        show(px.line(g,x='week',y=m,color='time',markers=True,title=t),cols[i%2])
with tabs[1]:
    h=d.groupby('hour',as_index=False).margin.mean(); h['result']=h.margin.gt(0).map({True:'Profit',False:'Loss'})
    show(px.bar(h,x='hour',y='margin',color='result',color_discrete_map={'Loss':sign[0],'Profit':sign[1]},title='Margin per order by hour (₹)'))
    show(px.imshow(d.pivot_table('margin','city','band','mean'),text_auto='.0f',color_continuous_scale='RdYlGn',color_continuous_midpoint=0,title='Margin per order: city × hour band (₹)'))
    b=d.assign(t=d.night.map({True:'Night',False:'Day'})).groupby('t')[['net_revenue','rider_cost','store_cost','refund']].mean()
    b['packaging']=7.0; st.subheader('Margin build-up, ₹ per order')
    st.dataframe(d.assign(t=d.night.map({True:'Night',False:'Day'})).groupby('t')[['gmv','discount']].mean().join(b).assign(margin=d.groupby(d.night.map({True:'Night',False:'Day'})).margin.mean()).round(2))
with tabs[2]:
    st.caption('All assigned users since launch, zeros included. Sidebar filters do not apply, so randomisation stays intact.')
    st.dataframe(pd.read_csv('data/experiment.csv').round(4),hide_index=True)
    w=pd.read_csv('data/weekly_lift.csv')
    fig=px.line(w,x='week',y='lift_pct',markers=True,title='Night-order lift by week since launch (%), 95% CI',error_y=w.high-w.lift_pct,error_y_minus=w.lift_pct-w.low); fig.add_hline(y=0,line_dash='dot'); show(fig)
    st.info(f"Sample-ratio check p = {f['srm']:.2f}. The lift fades to about zero by week 8: a novelty effect.")
with tabs[3]:
    fc=pd.read_csv('data/forecast.csv',parse_dates=['ts'])
    if city: fc=fc[fc.city.isin(city)]
    show(px.line(fc.groupby(['ts','kind'],as_index=False).n.sum(),x='ts',y='n',color='kind',title='Night orders per day: actual and 4-week forecast'))
    st.caption(f"Linear trend + weekday pattern per city. Back-test error (MAPE, 14 days): {f['mape']:.1f}%. Treat as directional.")
with tabs[4]:
    for a in R['answers']:
        with st.expander(f"{a['q']}  →  {a['answer']}"): st.code(a['sql'],language='sql')
with tabs[5]: st.dataframe(pd.DataFrame(R['dq'],columns=['Step','Rows','Fix']).astype(str),hide_index=True)
with tabs[6]:
    c=st.selectbox('City',sorted(d.city.unique())); x=d[d.city==c]
    st.dataframe(x.groupby('store_id').agg(orders=('gmv','size'),gmv=('gmv','sum'),aov=('gmv','mean'),margin=('margin','mean'),ontime=('ontime','mean')).round(2))
    store=st.selectbox('Store',sorted(x.store_id.unique())); o=x[x.store_id==store].sort_values('ts',ascending=False)
    st.dataframe(o[['order_id','ts','gmv','discount','delivery_fee','refund','margin','ontime','grp']].head(500),hide_index=True)
