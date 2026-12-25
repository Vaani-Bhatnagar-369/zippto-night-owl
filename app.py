import json, pandas as pd, plotly.express as px, plotly.graph_objects as go, streamlit as st
st.set_page_config('Zippto Night Owl',page_icon='🦉',layout='wide')
@st.cache_data
def load(): return pd.read_parquet('data/orders.parquet'), json.load(open('data/results.json'))
df,R=load(); f=R['facts']
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Exo+2:wght@300;400;600;700&family=Space+Mono&display=swap');
.stApp,.stApp p,.stApp label,.stApp input{font-family:'Exo 2',sans-serif}
.stApp h1,.stApp h2,.stApp h3,.stApp h4,.card b{font-family:'Orbitron','Exo 2',sans-serif!important;letter-spacing:.03em}
.stApp code{font-family:'Space Mono',monospace}
.stApp{background:radial-gradient(900px 600px at 15% 20%,#6b46c166,transparent 60%),radial-gradient(800px 600px at 90% 10%,#3b82f655,transparent 55%),radial-gradient(900px 700px at 60% 100%,#a855f744,transparent 60%),linear-gradient(180deg,#0f0c29,#1d1a47 55%,#141432);background-attachment:fixed}
.stApp::before{content:"";position:fixed;inset:0;pointer-events:none;background-image:radial-gradient(1.5px 1.5px at 20px 30px,#fff,transparent),radial-gradient(1px 1px at 90px 120px,#00d9ff,transparent),radial-gradient(1.5px 1.5px at 160px 60px,#c4b5fd,transparent);background-size:200px 180px;animation:twinkle 4s ease-in-out infinite alternate}
@keyframes twinkle{from{opacity:.15}to{opacity:.6}}
header[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:3.5rem;max-width:1320px}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#1e1950f2,#0f0c29f2);border-right:1px solid #8b5cf666;box-shadow:6px 0 30px #6b46c144}
.hero{padding:34px 36px;border-radius:26px;background:linear-gradient(120deg,#4c1d95,#667eea,#a855f7,#2563eb,#4c1d95);background-size:300% 100%;animation:flow 12s linear infinite,glow 3s ease-in-out infinite alternate;border:1px solid #ffffff33;position:relative;overflow:hidden}
@keyframes flow{to{background-position:300% 0}}
@keyframes glow{from{box-shadow:0 0 24px #8b5cf655}to{box-shadow:0 0 48px #00d9ff66}}
.hero h1{margin:0;padding:0;font-size:2.5rem;font-weight:900;color:#fff;text-shadow:0 0 18px #00d9ffaa}.hero p{margin:12px 0 0;color:#fff;font-size:1.1rem}
.moon{position:absolute;right:36px;top:26px;font-size:76px;filter:drop-shadow(0 0 18px #00d9ff);animation:float 4s ease-in-out infinite alternate}
@keyframes float{to{transform:translateY(12px) rotate(-8deg)}}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(132px,1fr));gap:16px;margin:14px 0 26px}
.card{padding:18px;border-radius:18px;background:linear-gradient(145deg,#667eea26,#a855f714);border:1px solid #8b5cf655;backdrop-filter:blur(12px);box-shadow:inset 0 2px 0 var(--c),0 8px 28px #0006;transition:.3s;animation:rise .7s both}
.card:hover{transform:translateY(-6px);box-shadow:inset 0 2px 0 var(--c),0 0 28px var(--c)}
@keyframes rise{from{opacity:0;transform:translateY(16px)}}
.card small{display:block;min-height:2.6em;color:#c4b5fd;text-transform:uppercase;letter-spacing:.1em;font-size:.72rem}.card b{display:block;font-size:clamp(1.05rem,1.5vw,1.5rem);color:#fff;text-shadow:0 0 14px var(--c)}
[data-testid="stPlotlyChart"],[data-testid="stDataFrame"],[data-testid="stExpander"]{background:#1b174699;border:1px solid #8b5cf655;border-radius:18px;padding:8px;box-shadow:0 0 22px #6b46c133}
[data-testid="stPlotlyChart"]{padding:0;overflow:hidden}
[data-testid="stTab"]{border-radius:999px;padding:6px 18px;background:#8b5cf626;border:1px solid #8b5cf655;margin-right:4px}
[data-testid="stTab"][aria-selected="true"]{background:linear-gradient(90deg,#7c3aed,#2563eb);box-shadow:0 0 18px #00d9ff88}
[data-testid="stTab"] p{color:#fff;font-weight:600}
div[data-baseweb="tab-highlight"],div[data-baseweb="tab-border"]{display:none}
@media(max-width:700px){.moon{display:none}.hero h1{font-size:1.6rem}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>""",unsafe_allow_html=True)
px.defaults.color_discrete_map={'Night':'#c084fc','Day':'#00d9ff','actual':'#22d3ee','forecast':'#c084fc'}
px.defaults.color_discrete_sequence=['#00d9ff','#c084fc','#818cf8']
def cards(items):
    st.markdown('<div class="grid">'+''.join(f'<div class="card" style="--c:{c}"><small>{l}</small><b>{v}</b></div>' for l,v,c in items)+'</div>',unsafe_allow_html=True)
st.markdown(f"""<div class="hero"><div class="moon">🦉</div><h1>Zippto Night Owl</h1><p><b>Verdict:</b> stop free delivery and put nights on a break-even deadline.</p></div>""",unsafe_allow_html=True)
st.caption('Headline since launch (filters do not change these four)')
cards([('Night margin / order',f"−₹{-f['night_cm']:.2f}",'#c084fc'),('Day margin / order',f"₹{f['day_cm']:.2f}",'#00d9ff'),('Night lost in 8 weeks',f"₹{-f['night_loss']/1e5:.1f} L",'#e879f9'),('Store-night orders: now / need',f"{f['orders_per_store_night']:.1f} / {f['breakeven']:.0f}",'#22d3ee')])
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
cards([('Orders',f'{len(d):,}','#22d3ee'),('GMV',f'₹{d.gmv.sum()/1e7:.2f} Cr','#a78bfa'),('AOV',f'₹{d.gmv.mean():.0f}','#c084fc'),('Margin / order',f"{'−' if d.margin.mean()<0 else ''}₹{abs(d.margin.mean()):.2f}",'#e879f9' if d.margin.mean()<0 else '#22d3ee'),('Repeat rate',f'{(n>=2).mean():.1%}','#00d9ff'),('On-time',f'{d.ontime.mean():.1%}','#22d3ee')])
def show(fig,c=st): fig.update_layout(template='plotly_dark',font_family='Exo 2',colorway=['#00d9ff','#c084fc','#818cf8'],paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',hovermode='closest',margin=dict(l=20,r=30,t=60,b=20),legend=dict(orientation='h',x=1,xanchor='right',y=1.12,title_text='')); c.plotly_chart(fig,width='stretch')
sign=['#e879f9','#22d3ee']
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
    show(px.imshow(d.pivot_table('margin','city','band','mean'),text_auto='.0f',color_continuous_scale=['#e879f9','#312e81','#22d3ee'],color_continuous_midpoint=0,title='Margin per order: city × hour band (₹)').update_xaxes(type='category'))
    b=d.assign(t=d.night.map({True:'Night',False:'Day'})).groupby('t')[['net_revenue','rider_cost','store_cost','refund']].mean()
    b['packaging']=7.0; st.subheader('Margin build-up, ₹ per order'); st.caption('Refunds are deducted from margin only when the sidebar toggle is on.')
    st.dataframe(d.assign(t=d.night.map({True:'Night',False:'Day'})).groupby('t')[['gmv','discount']].mean().join(b).assign(margin=d.groupby(d.night.map({True:'Night',False:'Day'})).margin.mean()).round(2))
    cols=st.columns(2)
    for i,(night,name) in enumerate([(False,'Day'),(True,'Night')]):
        x=d[d.night==night]
        if x.empty: continue
        steps=[x.net_revenue.mean(),-x.rider_cost.mean(),-7,-x.store_cost.mean()]+([-x.refund.mean()] if ref else [])
        labels=['Net revenue','Rider','Packaging','Night store']+(['Refunds'] if ref else [])
        show(go.Figure(go.Waterfall(x=labels+['Margin'],y=steps+[0],measure=['relative']*len(steps)+['total'],text=[f'{v+0:.1f}' for v in steps+[sum(steps)]],textposition='outside',increasing_marker_color='#22d3ee',decreasing_marker_color='#e879f9',totals_marker_color='#a78bfa')).update_layout(title=f'{name}: where each rupee goes'),cols[i])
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
