import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
st.set_page_config(page_title='Industrial Manufacturing | Long Analysis',layout='wide')
st.markdown('''<style>.stApp{background:#f5f3ef;color:#17243b}h1,h2,h3{color:#17243b!important}section[data-testid="stSidebar"]{background:#19243b}section[data-testid="stSidebar"] label,section[data-testid="stSidebar"] p,section[data-testid="stSidebar"] h2{color:#f5f7fc!important}div[data-testid="stMetric"]{background:white;border:1px solid #e1ddd7;border-radius:12px;padding:12px}</style>''',unsafe_allow_html=True)
st.markdown("""<style>
section[data-testid="stSidebar"] .research-heading {background:#37435c;border-left:5px solid #e8ac70;border-radius:8px;padding:10px 14px;color:#fff;font-size:17px;font-weight:800;margin-top:12px;}
section[data-testid="stSidebar"] .research-description {color:#c3cad8;font-size:14px;line-height:1.5;margin:8px 0 12px;}
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {font-weight:700!important;}
</style>""",unsafe_allow_html=True)
def sidebar_heading(title, description):
 st.sidebar.markdown(f'<div class="research-heading">{title}</div><div class="research-description">{description}</div>',unsafe_allow_html=True)
ROOT=Path(__file__).parent
GROUPS={'Valuation':['B/M','P/E','Forward P/E','EV/EBITDA','Annual FCF Yield'],'Profitability':['GPA','ROIC','ROE','ROA','Annual Gross Margin','Operating Margin','Net Profit Margin'],'Earnings Quality':['STA','SNOA','Cash Conversion','GMgeo'],'Growth':['Annual Revenue Growth','Revenue CAGR','FCF Growth'],'Financial Health':['Altman Z','Interest Coverage','Debt/Equity','Net Debt/EBITDA'],'Momentum':['3M Return','6M Return','12M Return'],'Risk':['Volatility','Sharpe Ratio']}
METRICS=sum(GROUPS.values(),[])
PRESETS={'Balanced':[25,20,15,15,10,10,5],'Deep value':[50,15,15,5,10,0,5],'Growth':[10,20,10,40,5,10,5],'Quality':[15,35,25,5,15,0,5],'Low risk':[15,15,15,5,25,0,25]}
@st.cache_data
def load(name):
 d=pd.read_csv(ROOT/name,low_memory=False); return d[~d.Ticker.isin(['EXPE','COST'])].copy()
d=load('universe_scored.csv'); d['Metric Coverage %']=d[METRICS].notna().mean(axis=1)*100; st.sidebar.title('Research terminal')
# Fixed baseline: full-universe percentiles, equal metric weights within each group.
base_scores=pd.DataFrame(index=d.index)
for group, metrics in GROUPS.items():
 a=d[[m+' Percentile' for m in metrics]]
 base_scores[group]=a.mean(axis=1).where(a.notna().mean(axis=1)>=.6)
base_weights=pd.Series(dict(zip(GROUPS,PRESETS['Balanced'])))
base_den=base_scores.notna().mul(base_weights).sum(axis=1)
d['Overall Score']=(base_scores.fillna(0).mul(base_weights).sum(axis=1)/base_den.replace(0,np.nan)).where(base_den>=.8*base_weights.sum())
d['Overall Rank']=d['Overall Score'].rank(ascending=False,method='min')
sidebar_heading('Explore the market','Navigate between screening, company research and portfolio tools.')
page=st.sidebar.radio('Page',['Market Overview','Stock Screener','Chart Playground','Company Analysis','Peer Comparison','Portfolio Builder','Backtesting Lab','Methodology'])
sidebar_heading('Filter the universe','Choose which manufacturing groups to include in your research.')
sectors=st.sidebar.multiselect('Manufacturing groups',sorted(d.Sector.unique()),default=sorted(d.Sector.unique()))
def reset_weights():
 st.session_state['strategy_preset']='Balanced'
 st.session_state['ranking_basis']='Manufacturing universe'
 for name, defaults in PRESETS.items():
  for i, group in enumerate(GROUPS):
   st.session_state[name+group]=defaults[i]
 for group, metrics in GROUPS.items():
  st.session_state['custom'+group]=False
  for metric in metrics: st.session_state['metric'+metric]=5
sidebar_heading('Choose your strategy','Select an investment approach and compare stocks across the universe or their manufacturing subgroup.')
preset=st.sidebar.selectbox('Strategy',list(PRESETS),key='strategy_preset'); relative=st.sidebar.radio('Ranking basis',['Manufacturing universe','Manufacturing subgroup'],key='ranking_basis'); suffix=' Industry Percentile' if relative.endswith('subgroup') else ' Percentile'
weights={}; scores=pd.DataFrame(index=d.index)
sidebar_heading('Build your own ranking','Adjust the importance of each category. Weights are normalized automatically.')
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
st.sidebar.button('Reset to Default Weights',on_click=reset_weights,use_container_width=True)
w=pd.Series(weights); den=scores.notna().mul(w).sum(axis=1)
d['Custom Score']=(scores.fillna(0).mul(w).sum(axis=1)/den.replace(0,np.nan)).where(den/max(w.sum(),1)>=.8)
if not w.sum(): st.sidebar.warning('Select at least one positive weight.')
d['Custom Rank']=d['Custom Score'].rank(ascending=False,method='min')
if relative.endswith('subgroup'): d['Custom Rank']=d.groupby('Sector')['Custom Score'].rank(ascending=False,method='min')
def pct(x):
 n=x.count(); return (x.rank()-1)/(n-1)*100 if n>1 else x.where(x.isna(),50)
d['Custom Percentile']=d.groupby('Sector')['Custom Score'].transform(pct) if relative.endswith('subgroup') else pct(d['Custom Score'])
sidebar_heading('Define long candidates','Set the minimum percentile required for a stock to qualify as a long candidate.')
threshold=st.sidebar.slider('Long candidate minimum percentile',50,95,75)
d['Signal']=np.select([d['Custom Percentile'].isna(),d['Custom Percentile']>=max(90,threshold),d['Custom Percentile']>=threshold],['Insufficient data','Strong long candidate','Long candidate'],default='Not a Long Candidate')
scope=d[d.Sector.isin(sectors)].copy()
st.title('Industrial Manufacturing'); st.caption('Quantitative long investment research • saved financial snapshot • not live market data')
if scope.empty: st.warning('Select a manufacturing group.'); st.stop()
cols=['Ticker','Company','Sector','Overall Score','Overall Rank','Custom Score','Custom Rank','Signal','Metric Coverage %']
def chart(fig): st.plotly_chart(fig,use_container_width=True)
def choose(): return st.selectbox('Company',sorted(scope.Ticker),format_func=lambda t:t+' — '+str(d.loc[d.Ticker.eq(t),'Company'].iloc[0]))
def prices():
 p=load('historical_prices.csv'); p['Date']=pd.to_datetime(p.Date); return p
if page=='Market Overview':
 options=METRICS+['Overall Score','Overall Rank','Custom Score','Custom Rank']
 with st.expander('Customize Market Overview',expanded=True):
  a,b,c=st.columns(3)
  q=a.text_input('Search ticker or company',key='overview_search')
  sig=b.multiselect('Signals',sorted(d.Signal.unique()),default=sorted(d.Signal.unique()),key='overview_signals')
  coverage=c.slider('Minimum metric coverage (%)',0,100,0,key='overview_coverage')
  groups=st.multiselect('Manufacturing groups on overview',sorted(scope.Sector.unique()),default=sorted(scope.Sector.unique()),key='overview_groups')
  a,b=st.columns(2)
  sort_by=a.selectbox('Rank by',['Overall Rank','Custom Rank'],index=1,key='overview_rank')
  n=b.slider('Companies to display',1,max(2,len(d)),min(20,len(d)),key='overview_count')
  extra=st.multiselect('Display metrics',METRICS,default=['ROIC','Annual FCF Yield','P/E'],key='overview_metrics')
  for m in st.multiselect('Financial filters',METRICS,key='overview_filters'):
   lo,hi=d[m].min(),d[m].max()
   if pd.notna(lo) and pd.notna(hi) and hi>lo:
    low,high=st.slider(m,float(lo),float(hi),(float(lo),float(hi)),key='overview_filter_'+m)
    scope=scope[scope[m].between(low,high)]
 view=scope[(scope.Ticker.str.contains(q,case=False,regex=False)|scope.Company.str.contains(q,case=False,regex=False))&scope.Signal.isin(sig)&scope.Sector.isin(groups)&(scope['Metric Coverage %']>=coverage)].copy()
 a,b,c,e=st.columns(4); a.metric('Companies',len(view)); b.metric('Financial metrics',len(METRICS)); c.metric('Long candidates',view.Signal.isin(['Long candidate','Strong long candidate']).sum()); e.metric('Highest score',f'{view["Custom Score"].max():.2f}' if view['Custom Score'].notna().any() else 'N/A')
 if view.empty: st.warning('No companies match the selected filters.')
 else:
  ranked=view.sort_values([sort_by,sort_by.replace('Rank','Score'),'Ticker'],ascending=[True,False,True],na_position='last').head(n).copy()
  st.subheader('Leading candidates')
  st.caption(f'Showing {len(ranked)} of {len(view)} matching companies, ordered by {sort_by}.')
  out=ranked[cols+extra]; st.dataframe(out,hide_index=True); st.download_button('Export overview',out.to_csv(index=False),'market_overview.csv')
  st.subheader('Visual analysis')
  mode=st.radio('Chart type',['Ranking bar chart','Scatter chart','Score distribution'],horizontal=True,key='overview_chart_type')
  score=sort_by.replace('Rank','Score')
  if mode=='Ranking bar chart':
   metric=st.selectbox('Chart metric',[score]+[m for m in options if m!=score],key='overview_bar_metric')
   plotted=ranked.dropna(subset=[metric])
   if not plotted.empty:
    fig=px.bar(plotted,x=metric,y='Ticker',color='Sector',orientation='h',hover_name='Company',hover_data=['Overall Score','Custom Score'],title=f'{metric} — selected companies',height=max(400,28*len(plotted)+100))
    fig.update_yaxes(categoryorder='array',categoryarray=plotted.Ticker.tolist()[::-1])
    if metric in ['Overall Score','Custom Score']: fig.update_xaxes(range=[0,100])
    chart(fig)
  elif mode=='Scatter chart':
   a,b=st.columns(2)
   x=a.selectbox('Scatter X metric',options,index=options.index('Annual FCF Yield'),key='overview_x')
   y=b.selectbox('Scatter Y metric',options,index=options.index('ROIC'),key='overview_y')
   plotted=ranked.dropna(subset=list(dict.fromkeys([x,y])))
   if not plotted.empty: chart(px.scatter(plotted,x=x,y=y,color='Sector',hover_name='Ticker',hover_data=['Overall Score','Custom Score'],title=f'{x} versus {y}'))
  else:
   distribution=st.selectbox('Score distribution',['Overall Score','Custom Score'],index=1,key='overview_distribution')
   plotted=ranked.dropna(subset=[distribution])
   if not plotted.empty: chart(px.box(plotted,x='Sector',y=distribution,color='Sector',points='all',hover_name='Ticker',title='Score distribution by manufacturing group'))
  if plotted.empty: st.warning('No selected companies have data for the chosen chart metrics.')
  elif len(plotted)<len(ranked): st.caption(f'Chart shows {len(plotted)} of {len(ranked)} selected companies because some metric values are missing.')
elif page=='Stock Screener':
 q=st.text_input('Search ticker or company'); s=scope[scope.Ticker.str.contains(q,case=False,regex=False)|scope.Company.str.contains(q,case=False,regex=False)]
 sig=st.multiselect('Signals',sorted(d.Signal.unique()),default=sorted(d.Signal.unique())); s=s[s.Signal.isin(sig)]
 coverage=st.slider('Minimum metric coverage (%)',0,100,70); s=s[s['Metric Coverage %']>=coverage]
 for m in st.multiselect('Financial filters',METRICS):
  lo,hi=d[m].min(),d[m].max()
  if pd.notna(lo) and hi>lo:
   a,b=st.slider(m,float(lo),float(hi),(float(lo),float(hi))); s=s[s[m].between(a,b)]
 extra=st.multiselect('Display metrics',METRICS,default=['ROIC','Annual FCF Yield','P/E']); sort_by=st.selectbox('Rank by',['Overall Rank','Custom Rank'],index=1); out=s.sort_values(sort_by,ascending=True)[cols+extra]; st.dataframe(out,hide_index=True); st.download_button('Export results',out.to_csv(index=False),'screen.csv')
elif page=='Chart Playground':
 options=METRICS+['Overall Score','Overall Rank','Custom Score','Custom Rank']; mode=st.radio('Chart',['Scatter','Ranking','Distribution','Correlation'])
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
 a,b,c,e=st.columns(4); a.metric('Overall Score',f'{r["Overall Score"]:.2f}'); b.metric('Overall Rank',f'{r["Overall Rank"]:.0f}' if pd.notna(r['Overall Rank']) else 'N/A'); c.metric('Custom Score',f'{r["Custom Score"]:.2f}'); e.metric('Custom Rank',f'{r["Custom Rank"]:.0f}' if pd.notna(r['Custom Rank']) else 'N/A')
 st.caption('Overall ranks use the full universe; custom ranks follow the selected ranking basis.')
 b,c=st.columns(2); b.metric('Price',f'{r["Stock Price"]:.2f} {r.Currency}'); c.metric('ROIC',f'{r.ROIC:.2%}')
 chart(px.bar(x=list(GROUPS),y=scores.loc[r.name].values,labels={'x':'Factor','y':'Score'},range_y=[0,100]))
 p=prices(); p=p[p.Ticker.eq(t)].sort_values('Date'); years=st.selectbox('Price history (years)',[1,2,3,4,5],index=4); p=p[p.Date>=p.Date.max()-pd.DateOffset(years=years)]; chart(px.line(p,x='Date',y='Adj Close',title='Adjusted price history'))
 f=load('historical_financials_repaired.csv'); f=f[f.Ticker.eq(t)]; freq=st.radio('Financial frequency',['yearly','quarterly']); statement=st.selectbox('Statement',f.Statement.unique()); f=f[(f.Frequency==freq)&(f.Statement==statement)].sort_values('Date'); numeric=f.select_dtypes('number').dropna(axis=1,how='all').columns.tolist(); m=st.selectbox('Financial line item',numeric) if numeric else None
 if m: chart(px.bar(f,x='Date',y=m,title=m+' (reporting currency)'))
 st.dataframe(pd.DataFrame({'Metric':METRICS,'Value':[r[m] for m in METRICS]}),hide_index=True)
elif page=='Peer Comparison':
 ts=st.multiselect('Companies',sorted(scope.Ticker),default=scope.sort_values('Custom Score',ascending=False).Ticker.head(3).tolist()); m=st.selectbox('Metric',METRICS); rows=d[d.Ticker.isin(ts)].copy(); rows['Group median']=rows.Sector.map(d.groupby('Sector')[m].median()); chart(px.bar(rows,x='Ticker',y=[m,'Group median'],barmode='group')); st.dataframe(rows[['Ticker','Sector','Overall Score','Overall Rank','Custom Score','Custom Rank']+METRICS],hide_index=True)
 if ts: chart(px.line_polar(scores.loc[rows.index].assign(Ticker=rows.Ticker).melt(id_vars='Ticker',var_name='Factor',value_name='Score'),r='Score',theta='Factor',color='Ticker',line_close=True,range_r=[0,100]))

elif page=='Portfolio Builder':
 ts=st.multiselect('Portfolio stocks',sorted(scope.Ticker),default=scope[scope.Currency.eq('USD')].sort_values('Custom Score',ascending=False).Ticker.head(3).tolist()); rf=st.slider('Risk-free rate (%)',0.,10.,3.)/100
 if ts:
  if d[d.Ticker.isin(ts)].Currency.nunique()!=1 or d[d.Ticker.isin(ts)].Currency.isna().any(): st.warning('Choose stocks with the same trading currency.'); st.stop()
  w=np.array([st.number_input(t+' allocation',0.,100.,100./len(ts)) for t in ts]);
  if w.sum()==0: st.stop()
  w=w/w.sum(); p=prices(); p=p[p.Ticker.isin(ts)].pivot_table(index='Date',columns='Ticker',values='Adj Close').sort_index().reindex(columns=ts).dropna(); years=st.slider('History (years)',1,5,3); p=p[p.index>=p.index.max()-pd.DateOffset(years=years)]; returns=p.pct_change().dropna(); pr=returns.dot(w)
  if len(pr)<2: st.warning('Insufficient common history.'); st.stop()
  wealth=(1+pr).cumprod(); vol=pr.std()*np.sqrt(252); a,b,c=st.columns(3); a.metric('Annualized return',f'{wealth.iloc[-1]**(252/len(pr))-1:.2%}'); b.metric('Volatility',f'{vol:.2%}'); c.metric('Sharpe',f'{(pr.mean()-((1+rf)**(1/252)-1))*252/vol:.2f}' if vol else 'N/A'); chart(px.line(wealth*100,title='Hypothetical daily rebalanced portfolio (starts near 100)')); chart(px.pie(names=ts,values=w)); chart(px.imshow(returns.corr(),text_auto='.2f',zmin=-1,zmax=1)); st.caption('Retrospective illustration using current selections; daily rebalancing, no fees or taxes. Not a historical strategy backtest.')
elif page=='Backtesting Lab':
 from backtest_ui import show
 show()
else:
 st.header('Methodology')
 st.write('Percentile-based rankings across 162 manufacturing stocks using historical Yahoo Finance data.')
 st.write('Overall Score uses fixed Balanced category weights and equal metric weights within each category, with full-universe percentiles. Overall Rank is independent of sidebar settings. Custom Score and Rank follow the selected weights and ranking basis. Both require 60% metric coverage per category and 80% weighted category coverage.')
 st.write('Rankings are relative and do not represent expected returns.')
 st.write('Financial metrics include valuation, profitability, earnings quality, growth, financial health, momentum and risk.')
 st.write('Historical performance does not guarantee future results.')
 st.dataframe(pd.DataFrame([(g,m) for g,ms in GROUPS.items() for m in ms],columns=['Factor','Metric']),hide_index=True)
