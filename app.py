import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
st.set_page_config(page_title='Industrial Manufacturing | Long Analysis',layout='wide')
st.markdown('''<style>.stApp{background:#f5f3ef;color:#17243b}h1,h2,h3{color:#17243b!important}section[data-testid="stSidebar"]{background:#19243b}section[data-testid="stSidebar"] label,section[data-testid="stSidebar"] p,section[data-testid="stSidebar"] h2{color:#f5f7fc!important}div[data-testid="stMetric"]{background:white;border:1px solid #e1ddd7;border-radius:12px;padding:12px}</style>''',unsafe_allow_html=True)
ROOT=Path(__file__).parent
GROUPS={'Valuation':['B/M','P/E','Forward P/E','EV/EBITDA','Annual FCF Yield'],'Profitability':['GPA','ROIC','ROE','ROA','Annual Gross Margin','Operating Margin','Net Profit Margin'],'Earnings Quality':['STA','SNOA','Cash Conversion','GMgeo'],'Growth':['Annual Revenue Growth','Revenue CAGR','FCF Growth'],'Financial Health':['Altman Z','Interest Coverage','Debt/Equity','Net Debt/EBITDA'],'Momentum':['3M Return','6M Return','12M Return'],'Risk':['Volatility','Max Drawdown','Sharpe Ratio']}
METRICS=sum(GROUPS.values(),[])
PRESETS={'Balanced':[25,20,15,15,10,10,5],'Deep value':[50,15,15,5,10,0,5],'Growth':[10,20,10,40,5,10,5],'Quality':[15,35,25,5,15,0,5],'Low risk':[15,15,15,5,25,0,25]}
@st.cache_data
def load(name):
 d=pd.read_csv(ROOT/name,low_memory=False); return d[~d.Ticker.isin(['EXPE','COST'])].copy()
d=load('universe_scored.csv'); st.sidebar.title('Research terminal')
page=st.sidebar.radio('Page',['Market Overview','Stock Screener','Chart Playground','Company Analysis','Peer Comparison','Valuation Lab','Portfolio Builder','Backtesting Lab','Methodology'])
preset=st.sidebar.selectbox('Strategy',list(PRESETS)); relative=st.sidebar.radio('Ranking basis',['Manufacturing universe','Manufacturing subgroup']); suffix=' Industry Percentile' if relative.endswith('subgroup') else ' Percentile'
weights={}; scores=pd.DataFrame(index=d.index)
with st.sidebar.expander('Customize factor weights',expanded=True):
 for i,(group,metrics) in enumerate(GROUPS.items()):
  weights[group]=st.slider(group,0,100,PRESETS[preset][i],5,key=preset+group)
  mw={m:1 for m in metrics}
  if st.checkbox('Customize '+group,key='custom'+group):
   mw={m:st.slider(m,0,10,5,key='metric'+m) for m in metrics}
  active=[m for m in metrics if mw[m]>0]; cols=[m+suffix for m in active]
  if not cols: scores[group]=np.nan; continue
  a=d[cols]; w=np.array([mw[m] for m in active]); den=a.notna().mul(w).sum(axis=1)
  scores[group]=(a.fillna(0).mul(w).sum(axis=1)/den.replace(0,np.nan)).where(den/w.sum()>=.6)
w=pd.Series(weights); den=scores.notna().mul(w).sum(axis=1)
d['Custom Score']=(scores.fillna(0).mul(w).sum(axis=1)/den.replace(0,np.nan)).where(den/max(w.sum(),1)>=.8)
if not w.sum(): st.sidebar.warning('Select at least one positive weight.')
d['Custom Rank']=d['Custom Score'].rank(ascending=False,method='min')
if relative.endswith('subgroup'): d['Custom Rank']=d.groupby('Sector')['Custom Score'].rank(ascending=False,method='min')
def pct(x):
 n=x.count(); return (x.rank()-1)/(n-1)*100 if n>1 else x.where(x.isna(),50)
d['Custom Percentile']=d.groupby('Sector')['Custom Score'].transform(pct) if relative.endswith('subgroup') else pct(d['Custom Score'])
threshold=st.sidebar.slider('Long candidate minimum percentile',50,95,75)
d['Signal']=np.select([d['Custom Percentile'].isna(),d['Custom Percentile']>=max(90,threshold),d['Custom Percentile']>=threshold],['Insufficient data','Strong long candidate','Long candidate'],default='Other')
sectors=st.sidebar.multiselect('Manufacturing groups',sorted(d.Sector.unique()),default=sorted(d.Sector.unique())); scope=d[d.Sector.isin(sectors)].copy()
st.title('Industrial Manufacturing'); st.caption('Quantitative long investment research • saved financial snapshot • not live market data')
if scope.empty: st.warning('Select a manufacturing group.'); st.stop()
cols=['Ticker','Company','Sector','Custom Score','Custom Rank','Signal','Metric Coverage %']
def chart(fig): st.plotly_chart(fig,use_container_width=True)
def choose(): return st.selectbox('Company',sorted(scope.Ticker),format_func=lambda t:t+' — '+str(d.loc[d.Ticker.eq(t),'Company'].iloc[0]))
def prices():
 p=load('historical_prices.csv'); p['Date']=pd.to_datetime(p.Date); return p
if page=='Market Overview':
 a,b,c,e=st.columns(4); a.metric('Companies',len(scope)); b.metric('Financial metrics',len(METRICS)); c.metric('Long candidates',scope.Signal.str.contains('candidate').sum()); e.metric('Highest score',f'{scope["Custom Score"].max():.2f}')
 chart(px.scatter(scope,x='Annual FCF Yield',y='ROIC',color='Sector',hover_name='Ticker',hover_data=['Custom Score'],title='Value versus capital efficiency'))
 st.subheader('Leading candidates'); st.dataframe(scope.sort_values('Custom Score',ascending=False)[cols].head(20),hide_index=True)
 chart(px.box(scope,x='Sector',y='Custom Score',color='Sector',title='Score distribution by manufacturing group'))
elif page=='Stock Screener':
 q=st.text_input('Search ticker or company'); s=scope[scope.Ticker.str.contains(q,case=False,regex=False)|scope.Company.str.contains(q,case=False,regex=False)]
 sig=st.multiselect('Signals',sorted(d.Signal.unique()),default=sorted(d.Signal.unique())); s=s[s.Signal.isin(sig)]
 coverage=st.slider('Minimum metric coverage (%)',0,100,70); s=s[s['Metric Coverage %']>=coverage]
 for m in st.multiselect('Financial filters',METRICS):
  lo,hi=d[m].min(),d[m].max()
  if pd.notna(lo) and hi>lo:
   a,b=st.slider(m,float(lo),float(hi),(float(lo),float(hi))); s=s[s[m].between(a,b)]
 extra=st.multiselect('Display metrics',METRICS,default=['ROIC','Annual FCF Yield','P/E']); out=s.sort_values('Custom Score',ascending=False)[cols+extra]; st.dataframe(out,hide_index=True); st.download_button('Export results',out.to_csv(index=False),'screen.csv')
elif page=='Chart Playground':
 options=METRICS+['Custom Score']; mode=st.radio('Chart',['Scatter','Ranking','Distribution','Correlation'])
 x=st.selectbox('Metric',options)
 if mode=='Scatter':
    y=st.selectbox('Y metric',options,index=1); chart(px.scatter(scope,x=x,y=y,color='Sector',hover_name='Ticker'))
 elif mode=='Ranking':
  n=st.slider('Companies',5,50,20); ascending=st.checkbox('Lowest values first'); chart(px.bar(scope.dropna(subset=[x]).sort_values(x,ascending=ascending).head(n),x='Ticker',y=x,color='Sector'))
 elif mode=='Distribution': chart(px.histogram(scope,x=x,color='Sector',nbins=30))
 else:
  ms=st.multiselect('Correlation metrics',options,default=options[:8]);
  if len(ms)>1: chart(px.imshow(scope[ms].corr(method='spearman'),zmin=-1,zmax=1,color_continuous_scale='RdBu_r',text_auto='.2f'))
elif page=='Company Analysis':
 t=choose(); r=d[d.Ticker.eq(t)].iloc[0]; st.subheader(r.Company); st.write(r.Signal, ' | ',r.Sector)
 a,b,c=st.columns(3); a.metric('Custom score',f'{r["Custom Score"]:.2f}'); b.metric('Price',f'{r["Stock Price"]:.2f} {r.Currency}'); c.metric('ROIC',f'{r.ROIC:.2%}')
 chart(px.bar(x=list(GROUPS),y=scores.loc[r.name].values,labels={'x':'Factor','y':'Score'},range_y=[0,100]))
 p=prices(); p=p[p.Ticker.eq(t)].sort_values('Date'); years=st.selectbox('Price history (years)',[1,2,3,4,5],index=4); p=p[p.Date>=p.Date.max()-pd.DateOffset(years=years)]; chart(px.line(p,x='Date',y='Adj Close',title='Adjusted price history'))
 f=load('historical_financials_repaired.csv'); f=f[f.Ticker.eq(t)]; freq=st.radio('Financial frequency',['yearly','quarterly']); statement=st.selectbox('Statement',f.Statement.unique()); f=f[(f.Frequency==freq)&(f.Statement==statement)].sort_values('Date'); numeric=f.select_dtypes('number').dropna(axis=1,how='all').columns.tolist(); m=st.selectbox('Financial line item',numeric) if numeric else None
 if m: chart(px.bar(f,x='Date',y=m,title=m+' (reporting currency)'))
 st.dataframe(pd.DataFrame({'Metric':METRICS,'Value':[r[m] for m in METRICS]}),hide_index=True)
elif page=='Peer Comparison':
 ts=st.multiselect('Companies',sorted(scope.Ticker),default=scope.sort_values('Custom Score',ascending=False).Ticker.head(3).tolist()); m=st.selectbox('Metric',METRICS); rows=d[d.Ticker.isin(ts)].copy(); rows['Group median']=rows.Sector.map(d.groupby('Sector')[m].median()); chart(px.bar(rows,x='Ticker',y=[m,'Group median'],barmode='group')); st.dataframe(rows[['Ticker','Sector']+METRICS],hide_index=True)
 if ts: chart(px.line_polar(scores.loc[rows.index].assign(Ticker=rows.Ticker).melt(id_vars='Ticker',var_name='Factor',value_name='Score'),r='Score',theta='Factor',color='Ticker',line_close=True,range_r=[0,100]))
elif page=='Valuation Lab':
 t=choose(); r=d[d.Ticker.eq(t)].iloc[0]; st.subheader(r.Company)
 st.subheader('Discounted Cash Flow (DCF) Valuation')
 st.caption('Estimate intrinsic share value using projected free cash flows.')
 if pd.isna(r.Currency) or r.Currency!=r['Financial Currency']: st.warning('Trading and reporting currencies differ or are unknown. DCF disabled.'); st.stop()
 def val(k): return float(r[k]) if pd.notna(r[k]) else 0.0
 f=load('historical_financials_repaired.csv'); f=f[(f.Ticker==t)&(f.Frequency=='yearly')]
 inc=f[f.Statement.eq('Income Statement')][['Date','EBIT','TaxRateForCalcs']]
 cf=f[f.Statement.eq('Cash Flow')][['Date','DepreciationAndAmortization','CapitalExpenditure','ChangeInWorkingCapital']]
 annual=inc.merge(cf,on='Date').sort_values('Date').tail(1)
 valid=not annual.empty and annual.drop(columns='Date').notna().all(axis=None) and 0<=annual.TaxRateForCalcs.iloc[0]<=1 and annual.CapitalExpenditure.iloc[0]<=0
 default_fc=0.0
 if valid:
  row=annual.iloc[0]; nopat=row.EBIT*(1-row.TaxRateForCalcs); default_fc=(nopat+row.DepreciationAndAmortization+row.CapitalExpenditure+row.ChangeInWorkingCapital)/1e6
  a,b=st.columns(2); a.metric('Annual NOPAT',f'{nopat/1e6:,.2f}M {r.Currency}'); b.metric('Estimated annual FCFF',f'{default_fc:,.2f}M {r.Currency}')
  st.caption(f'Fiscal year ended {row.Date}. Adjust the starting FCFF for unusual items if needed.')
 else: st.info('Latest annual FCFF inputs are incomplete or invalid. Enter a starting estimate manually.')
 with st.expander('Valuation methodology and assumptions'):
  st.write('FCFF = NOPAT + depreciation and amortization − capital expenditures − increase in operating working capital. The cash flow statement reports CapEx and working capital changes as signed cash flows, so these are added as reported. NOPAT = EBIT × (1 − tax rate).')
  st.write('The starting estimate uses the latest annual statements, not a normalized multi-year forecast. Verify inputs and currency against filings. DCF estimates are sensitive to assumptions.')
  if valid: st.dataframe(annual,hide_index=True)
 fc=st.number_input('Starting FCFF (millions)',value=float(default_fc),key=f'fcff_{t}'); debt=st.number_input('Net debt (millions)',value=(val('Total Debt')-val('Total Cash'))/1e6); shares=st.number_input('Shares outstanding (millions)',min_value=0.0,value=val('Shares Outstanding')/1e6); g=st.slider('Annual growth (%)',-20.,30.,5.); wacc=st.slider('WACC (%)',3.,25.,10.); tg=st.slider('Terminal growth (%)',-2.,5.,2.); years=st.slider('Forecast years',3,10,5)
 def dcf(g,w,tg):
  if w<=tg or shares<=0 or fc<=0:return np.nan
  flows=fc*(1+g/100)**np.arange(1,years+1); return ((flows/(1+w/100)**np.arange(1,years+1)).sum()+flows[-1]*(1+tg/100)/((w-tg)/100)/(1+w/100)**years-debt)/shares
 fair=dcf(g,wacc,tg)
 if np.isfinite(fair):
  a,b=st.columns(2); a.metric('Estimated value per share',f'{fair:.2f} {r.Currency}'); b.metric('Implied upside',f'{fair/val("Stock Price")-1:.2%}' if val('Stock Price')>0 else 'N/A'); ws=np.arange(wacc-2,wacc+2.1,1); gs=np.arange(tg-1,tg+1.1,.5); matrix=pd.DataFrame([[dcf(g,w,z) for z in gs] for w in ws],index=ws,columns=gs); chart(px.imshow(matrix,text_auto='.2f',labels={'x':'Terminal growth %','y':'WACC %','color':'Value'})); st.dataframe(pd.DataFrame({'Scenario':['Bear','Base','Bull'],'Value':[dcf(g-3,wacc+1,tg),fair,dcf(g+3,wacc-1,tg)]}))
 else: st.info('Enter positive FCFF and shares; WACC must exceed terminal growth.')
elif page=='Portfolio Builder':
 ts=st.multiselect('Portfolio stocks',sorted(scope.Ticker),default=scope[scope.Currency.eq('USD')].sort_values('Custom Score',ascending=False).Ticker.head(3).tolist()); rf=st.slider('Risk-free rate (%)',0.,10.,3.)/100
 if ts:
  if d[d.Ticker.isin(ts)].Currency.nunique()!=1 or d[d.Ticker.isin(ts)].Currency.isna().any(): st.warning('Choose stocks with the same trading currency.'); st.stop()
  w=np.array([st.number_input(t+' allocation',0.,100.,100./len(ts)) for t in ts]);
  if w.sum()==0: st.stop()
  w=w/w.sum(); p=prices(); p=p[p.Ticker.isin(ts)].pivot_table(index='Date',columns='Ticker',values='Adj Close').sort_index().reindex(columns=ts).dropna(); years=st.slider('History (years)',1,5,3); p=p[p.index>=p.index.max()-pd.DateOffset(years=years)]; returns=p.pct_change().dropna(); pr=returns.dot(w)
  if len(pr)<2: st.warning('Insufficient common history.'); st.stop()
  wealth=(1+pr).cumprod(); vol=pr.std()*np.sqrt(252); a,b,c,e=st.columns(4); a.metric('Annualized return',f'{wealth.iloc[-1]**(252/len(pr))-1:.2%}'); b.metric('Volatility',f'{vol:.2%}'); c.metric('Sharpe',f'{(pr.mean()-((1+rf)**(1/252)-1))*252/vol:.2f}' if vol else 'N/A'); e.metric('Max drawdown',f'{(wealth/wealth.cummax()-1).min():.2%}'); chart(px.line(wealth*100,title='Hypothetical daily rebalanced portfolio (starts near 100)')); chart(px.pie(names=ts,values=w)); chart(px.imshow(returns.corr(),text_auto='.2f',zmin=-1,zmax=1)); st.caption('Retrospective illustration using current selections; daily rebalancing, no fees or taxes. Not a historical strategy backtest.')
elif page=='Backtesting Lab':
 from backtest_ui import show
 show()
else:
 st.header('Methodology'); st.write('162 original manufacturing stocks; Expedia and Costco excluded. Saved Yahoo Finance snapshot. Percentile scores use the supplied cleaned dataset; higher scores indicate preferred factor values. Subgroups use the original Sector classifications. Category scores require 60% weighted coverage; overall scores require 80%. Rankings are relative, not expected returns.'); st.write('STA = (net income − CFO)/assets; SNOA = (assets − cash − liabilities + debt)/assets; B/M = book equity/market cap; GPA = gross profit/assets; ROIC = NOPAT/average invested capital. Altman Z uses standard manufacturing coefficients. Annual FCF = CFO − absolute CapEx. GMgeo = geometric mean of three annual gross margins.'); st.write('Annual and trailing metrics have different periods. Revenue and EBITDA may be reconstructed; annual EPS growth is excluded. Risk-free rate for saved Sharpe is 3%; fallback tax rate is 25%. Correlated factors may double-count signals. Foreign currency 
