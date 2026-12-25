import json, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from reportlab.platypus import *; from reportlab.lib import colors; from reportlab.lib.styles import getSampleStyleSheet; from xml.sax.saxutils import escape
R=json.load(open('data/results.json')); f=R['facts']; d=pd.read_parquet('data/orders.parquet'); d=d[d.post]
ex=pd.read_csv('data/experiment.csv'); w=pd.read_csv('data/weekly_lift.csv'); S=getSampleStyleSheet(); P=lambda t,s='BodyText':Paragraph(t,S[s])
def T(rows,widths=None):
    t=Table([[P(str(c)) for c in r] for r in rows],colWidths=widths,repeatRows=1)
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.4,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#FFC857')),('VALIGN',(0,0),(-1,-1),'TOP')])); return t
def chart(x,y,title,name):
    plt.figure(figsize=(7,2.6)); plt.bar(x,y,color=['#c0392b' if v<0 else '#16877b' for v in y]); plt.axhline(0,c='k',lw=.7); plt.title(title); plt.tight_layout(); plt.savefig(name,dpi=150); plt.close(); return Image(name,width=460,height=171)
s=f['scen']; L=lambda items:[P('• '+i) for i in items]
memo=[P('CFO memo: should Zippto keep night delivery?','Title'),
 P(f"<b>Decision:</b> end free night delivery now. Keep night delivery only as a time-boxed 8-week fix in Bengaluru and Mumbai with a break-even target, and cut back night stores in Gurugram and Hyderabad. Close nights if the target is missed."),
 P('Evidence','Heading2'),*L([f"<b>Nights lose money.</b> Rs {f['night_cm']:.2f} per order vs Rs {f['day_cm']:.2f} by day, a total of Rs {-f['night_loss']/1e5:.1f} lakh lost in 8 weeks. Hyderabad (-52.14) and Gurugram (-50.65) drive it; Bengaluru (-1.77) is near break-even.",
 f"<b>Volume is below break-even.</b> A store gets {f['orders_per_store_night']:.1f} orders a night and needs about {f['breakeven']:.0f} to cover its Rs 2,300 cost.",
 f"<b>Free delivery buys little.</b> Night orders per user rose 14.85%, but margin per user (before store cost) fell, and the weekly lift faded from {w.lift_pct.iloc[0]:.0f}% to about {abs(round(w.lift_pct.iloc[-1]))}%. Night users did not order more by day."]),
 P('What charging a fee does','Heading2'),P(f"If all users behaved like the control group, night margin would be about Rs {s['control']:.2f} per order, against Rs {s['free_delivery']:.2f} if all got free delivery. A fee alone is therefore not enough: store cost must also come down."),
 P('Risks','Heading2'),*L(['Closing night stores may lose demand rather than move it to nearby stores; test in one city first.','Only 8 weeks of data; night demand may still be settling.','Removing a free benefit may upset users who had it; watch day orders and churn.','Projections scale experiment behaviour to all users and are estimates, not tested results.']),
 P('<b>Success test:</b> at least 47 orders per store-night (at current per-order economics) or a non-negative margin per night order after 8 weeks.')]
h=d.groupby('hour').cm.mean(); cb=d.pivot_table('cm','city','band','mean').round(1)
story=memo+[PageBreak(),P('1. Data quality','Heading1'),T([['Issue / step','Rows','Fix']]+R['dq'],[180,80,200]),
 P('2. Unit economics','Heading1'),P('Margin = 22% x (GMV - discount) + delivery fee - rider cost - Rs 7 packaging - night store cost. This follows the cost sheet; refunds are not deducted in the headline.'),
 P(f"If refunds are deducted in full, night margin is Rs {f['night_cm_refund']:.2f} per order, so the conclusion holds."),chart(h.index,h.values,'Margin per order by hour since launch (Rs)','report/hour.png'),
 T([['City']+list(cb.columns)]+[[i]+list(r) for i,r in zip(cb.index,cb.values)]),
 PageBreak(),P('3. The 12 questions','Heading1'),T([['Question','Answer','Query']]+[[a['q'],a['answer'],escape(a['sql']).replace('\n','<br/>')] for a in R['answers']],[95,105,260]),
 P('Queries run on the table built by sql/01_clean.sql. Money is in Rs. Refunds are assigned to the parent order’s date.'),
 PageBreak(),P('4. Experiment readout','Heading1'),P(f"Intention-to-treat on all assigned users. Sample-ratio check p = {f['srm']:.2f}; pre-launch order frequency is balanced. Welch tests with 95% CI on the difference (free minus control). Several metrics are tested, so treat p values near 0.02 with caution."),
 T([['Metric','Free','Control','Lift %','95% CI','p']]+[[r.metric,f'{r.free:.3f}',f'{r.control:.3f}',f'{r.lift_pct:.2f}',f'{r.ci_low:.3f} to {r.ci_high:.3f}',f'{r.p:.4f}'] for r in ex.itertuples()],[140,55,55,45,100,50]),
 chart(w.week,w.lift_pct,'Night-order lift by week (%): novelty check','report/lift.png'),
 P('5. Bonus','Heading1'),P(f"Day orders per user, night users vs others: before launch {f['beh']['before launch'][0]:.2f} vs {f['beh']['before launch'][1]:.2f}; since launch {f['beh']['since launch'][0]:.2f} vs {f['beh']['since launch'][1]:.2f}. This is descriptive: no meaningful difference. The dashboard has a 4-week night forecast (back-test MAPE {f['mape']:.1f}%)."),
 P('6. AI judgment','Heading1'),*L(['<b>Where AI helped:</b> Claude (AI) wrote the SQL, analysis code, dashboard and report draft.',
 '<b>How it was checked:</b> the 12 answers were computed twice, in pandas and then in DuckDB SQL, and matched; the code asserts that all store-night cost is allocated.',
 '<b>Where AI was wrong:</b> its first margin formula subtracted costs from full GMV and ignored the 22% gross margin in the cost sheet. That would have made night orders look highly profitable. It was corrected against cost_sheet.json.'])]
SimpleDocTemplate('report/Zippto_Night_Owl_Report.pdf',leftMargin=65,rightMargin=65,topMargin=45,bottomMargin=45).build(story)
