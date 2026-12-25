import json, pandas as pd, plotly.express as px, plotly.graph_objects as go, streamlit as st
st.set_page_config('Zippto Night Owl',page_icon='🦉',layout='wide')
@st.cache_data
def load(): return pd.read_parquet('data/orders.parquet'), json.load(open('data/results.json'))
df,R=load(); f=R['facts']
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600;800&family=Exo+2:wght@300;400;600&family=Space+Mono:wght@700&display=swap');
.stApp{background:radial-gradient(900px 600px at 8% -5%,#6b46c199,transparent 60%),radial-gradient(800px 600px at 100% 10%,#3b82f655,transparent 60%),linear-gradient(180deg,#0f0c29,#1d1a45 55%,#0f0c29) fixed;font-family:'Exo 2',sans-serif}
.stApp:before{content:"";position:fixed;inset:0;pointer-events:none;background-image:radial-gradient(1.5px 1.5px at 20px 30px,#fff,transparent),radial-gradient(1px 1px at 130px 90px,#00d9ff,transparent),radial-gradient(1.5px 1.5px at 70px 170px,#c4b5fd,transparent);background-size:230px 230px,310px 310px,410px 410px;opacity:.5;animation:twinkle 5s ease-in-out infinite alternate}
@keyframes twinkle{to{opacity:.18}}
header[data-testid="stHeader"],[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:transparent!important}
.stApp p,.stApp label,.stApp li{font-family:'Exo 2',sans-serif;line-height:1.6}
.stApp h1,.stApp h2,.stApp h3,.stApp h4{font-family:Orbitron,sans-serif;letter-spacing:.02em}
[data-testid="stMainBlockContainer"]{max-width:1280px;padding-top:4rem}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#1e1650f2,#0f0c29f2);border-right:1px solid #8b5cf655;box-shadow:8px 0 32px #6b46c133}
.hero{padding:40px;border-radius:24px;background:linear-gradient(135deg,#4c1d95cc,#312e81bb,#1e3a8acc);border:1px solid #8b5cf688;box-shadow:0 0 44px #8b5cf666,inset 0 0 60px #00d9ff1a;position:relative;overflow:hidden}
.hero h1{margin:0;padding:0;font-size:clamp(1.9rem,4vw,3.2rem);font-weight:800;background:linear-gradient(90deg,#00d9ff,#c4b5fd,#60a5fa,#00d9ff);background-size:200% 100%;-webkit-background-clip:text;color:transparent;animation:flow 8s linear infinite}
@keyframes flow{to{background-position:200% 0}}
.hero p{margin:12px 0 0;color:#eef2ff;font-size:1.15rem;max-width:44rem}
.moon{position:absolute;right:48px;top:50%;margin-top:-48px;width:96px;height:96px;border-radius:50%;box-shadow:inset -26px 8px 0 #c4b5fd;filter:drop-shadow(0 0 18px #8b5cf6)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:16px;margin:16px 0 28px}
.card{padding:20px;border-radius:16px;background:linear-gradient(160deg,#ffffff14,#ffffff05);border:1px solid #8b5cf655;box-shadow:inset 0 2px 0 var(--c),0 8px 28px #0006;transition:box-shadow .3s,transform .3s}
.card:hover{transform:translateY(-4px);box-shadow:inset 0 2px 0 var(--c),0 0 28px #8b5cf6aa}
.card small{display:block;color:#c7d2fe;font-size:.85rem;min-height:2.6em}
.card b{font:700 clamp(1.2rem,1.8vw,1.65rem) 'Space Mono',monospace;color:var(--c);text-shadow:0 0 16px #8b5cf699;white-space:nowrap}
[data-testid="stPlotlyChart"]{background:#17143acc;border:1px solid #8b5cf644;border-radius:18px;padding:10px;box-shadow:0 0 24px #6b46c133}
[data-testid="stTab"]{border-radius:999px;padding:6px 18px;background:#8b5cf622;border:1px solid #8b5cf655;margin-right:8px}
[data-testid="stTab"][aria-selected="true"]{background:linear-gradient(90deg,#6b46c1,#2563eb);box-shadow:0 0 18px #8b5cf6aa}
[data-testid="stTab"] p{color:#fff;font-weight:600}
div[data-baseweb="tab-highlight"],div[data-baseweb="tab-border"]{display:none}
@media(max-width:700px){.moon{display:none}.hero{padding:24px}}
@media(prefers-reduced-motion:reduce){*,*:before{animation:none!important;transition:none!important}}
</style>""",unsafe_allow_html=True)
px.defaults.color_discrete_map={'Night':'#a78bfa','Day':'#60a5fa','actual':'#00d9ff','forecast':'#c084fc'}
px.defaults.color_discrete_sequence=['#00d9ff','#a78bfa','#a78bfa']
def cards(items):
    st.markdown('<div class="grid">'+''.join(f'<div class="card" style="--c:{c}"><small>{l}</small><b>{v}</b></div>' for l,v,c in items)+'</div>',unsafe_allow_html=True)
st.markdown(f"""<div class="hero"><div class="moon"></div><h1>Zippto Night Owl</h1><p><b>Verdict:</b> stop free delivery and put nights on a break-even deadline.</p></div>""",unsafe_allow_html=True)
st.caption('Headline since launch (filters do not change these four)')
cards([('Night margin / order',f"−₹{-f['night_cm']:.2f}",'#a78bfa'),('Day margin / order',f"₹{f['day_cm']:.2f}",'#60a5fa'),('Night lost in 8 weeks',f"₹{-f['night_loss']/1e5:.1f} L",'#f472b6'),('Store-night orders: now / need',f"{f['orders_per_store_night']:.1f} / {f['breakeven']:.0f}",'#00d9ff')])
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
n=d.groupby('customer_id').size()
st.markdown('#### Filtered view')
cards([('Orders',f'{len(d):,}','#00d9ff'),('GMV',f'₹{d.gmv.sum()/1e7:.2f} Cr','#a78bfa'),('AOV',f'₹{d.gmv.mean():.0f}','#a78bfa'),('Margin / order',f"{'−' if d.margin.mean()<0 else ''}₹{abs(d.margin.mean()):.2f}",'#f472b6' if d.margin.mean()<0 else '#38bdf8'),('Repeat rate',f'{(n>=2).mean():.1%}','#60a5fa'),('On-time',f'{d.ontime.mean():.1%}','#38bdf8')])
def show(fig,c=st): fig.update_layout(template='plotly_dark',font=dict(family='Exo 2, sans-serif',color='#e0e7ff'),title_font=dict(family='Orbitron, sans-serif',size=15),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',hovermode='closest',margin=dict(l=20,r=20,t=60,b=20)); c.plotly_chart(fig,width='stretch',theme=None)
sign=['#f472b6','#38bdf8']
tabs=st.tabs(['Trends','Unit economics','Experiment','Forecast','12 answers','Data quality','Drill-down'])
with tabs[0]:
    g=d.groupby(['week','night'],as_index=False).agg(orders=('gmv','size'),aov=('gmv','mean'),margin=('margin','mean'),ontime=('ontime','mean'))
    g['time']=g.night.map({True:'Night',False:'Day'})
    cols=st.columns(2)
    for i,(m,t) in enumerate([('orders','Orders'),('aov','AOV (₹)'),('margin','Margin per order (₹)'),('ontime','On-time share')]):
        show(px.line(g,x='week',y=m,color='time',markers=True,title=t,line_shape='spline'),cols[i%2])
with tabs[1]:
    h=d.groupby('hour',as_index=False).margin.mean(); h['result']=h.margin.gt(0).map({True:'Profit',False:'Loss'})
    show(px.bar(h,x='hour',y='margin',color='result',color_discrete_map={'Loss':sign[0],'Profit':sign[1]},title='Margin per order by hour (₹)'))
    show(px.imshow(d.pivot_table('margin','city','band','mean'),text_auto='.0f',color_continuous_scale=['#be185d','#312e81','#0369a1'],color_continuous_midpoint=0,title='Margin per order: city × hour band (₹)'))
    b=d.assign(t=d.night.map({True:'Night',False:'Day'})).groupby('t')[['net_revenue','rider_cost','store_cost','refund']].mean()
    b['packaging']=7.0; st.subheader('Margin build-up, ₹ per order')
    st.dataframe(d.assign(t=d.night.map({True:'Night',False:'Day'})).groupby('t')[['gmv','discount']].mean().join(b).assign(margin=d.groupby(d.night.map({True:'Night',False:'Day'})).margin.mean()).round(2))
    cols=st.columns(2)
    for i,(night,name) in enumerate([(False,'Day'),(True,'Night')]):
        x=d[d.night==night]
        if x.empty: continue
        steps=[x.net_revenue.mean(),-x.rider_cost.mean(),-7,-x.store_cost.mean()]+([-x.refund.mean()] if ref else [])
        labels=['Net revenue','Rider','Packaging','Night store']+(['Refunds'] if ref else [])
        show(go.Figure(go.Waterfall(x=labels+['Margin'],y=steps+[0],measure=['relative']*len(steps)+['total'],text=[f'{v:.1f}' for v in steps+[sum(steps)]],textposition='outside',increasing_marker_color='#00d9ff',decreasing_marker_color='#f472b6',totals_marker_color='#a78bfa')).update_layout(title=f'{name}: where each rupee goes'),cols[i])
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
