import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
import html
import plotly.io as pio
from plotly.graph_objects import layout
FORGE_COLORS=['#397D8C','#C18B48','#526E91','#39816B','#9B6675','#7B8794','#A6A04F']
pio.templates['forge']=dict(layout=dict(colorway=FORGE_COLORS,paper_bgcolor='#FFFFFF',plot_bgcolor='#FFFFFF',font=dict(color='#172B36',family='Arial, sans-serif'),xaxis=dict(gridcolor='#E5EBEF',zerolinecolor='#D5DFE4'),yaxis=dict(gridcolor='#E5EBEF',zerolinecolor='#D5DFE4')))
pio.templates.default='plotly_white+forge'
px.defaults.color_discrete_sequence=FORGE_COLORS
st.set_page_config(page_title='FORGE | Industrial Equity Research',page_icon='🏭',layout='wide')
st.markdown("""<style>
.stApp {background:#F1F4F6;color:#172B36;}
[data-testid="stMainBlockContainer"] {padding-top:2rem;max-width:1500px;}
h1,h2,h3 {letter-spacing:-.025em;color:#172B36;}
section[data-testid="stSidebar"] {background:#172B36;}
section[data-testid="stSidebar"] .research-heading {background:#284450;border-left:4px solid #C18B48;border-radius:7px;padding:10px 12px;color:white;font-size:15px;font-weight:750;margin-top:12px;}
section[data-testid="stSidebar"] .research-description {color:#C4D4DB;font-size:13px;line-height:1.5;margin:7px 0 12px;}
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {font-weight:650;}
section[data-testid="stSidebar"] [role="radiogroup"] label {padding:5px 4px;border-radius:5px;}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#284450;}
[data-testid="stMetric"] {background:white;border:1px solid #DCE5E9;border-top:3px solid #397D8C;border-radius:10px;padding:15px;box-shadow:0 3px 12px #172B3608;}
[data-testid="stDataFrame"], [data-testid="stPlotlyChart"] {border:1px solid #DCE5E9;border-radius:9px;background:white;overflow:hidden;}
.forge-brand {padding:12px 0 18px;border-bottom:1px solid #49616B;margin-bottom:12px;display:flex;align-items:center;gap:12px;color:white;}
.forge-brand strong {font-size:29px;letter-spacing:4px;line-height:1;display:block;}
.forge-brand small {font-size:10px;letter-spacing:1.2px;color:#C4D4DB;}
.forge-hero {position:relative;overflow:hidden;background:linear-gradient(115deg,#172B36,#244956);border-radius:12px;padding:26px 28px;margin-bottom:14px;min-height:132px;display:flex;align-items:center;}
.forge-hero-copy {position:relative;z-index:1;max-width:72%;}
.forge-hero h1 {color:white!important;font-size:clamp(24px,3vw,38px);margin:5px 0;line-height:1.15;}
.forge-hero .eyebrow {color:#E5BA80;font-size:11px;letter-spacing:2px;font-weight:700;}
.forge-hero .subtitle {color:#D5E4E9;font-size:13px;}
.forge-art {position:absolute;right:0;top:0;height:100%;width:42%;opacity:.65;pointer-events:none;}
@media(max-width:650px){.forge-hero-copy{max-width:100%}.forge-art{opacity:.18}.forge-hero{padding:20px}}
</style>""",unsafe_allow_html=True)
LOGO='<svg width="42" height="42" viewBox="0 0 42 42" fill="none" aria-hidden="true"><path d="M4 35V16L15 22V10L26 17V6H36V35Z" stroke="#A8D1D7" stroke-width="2"/><path d="M8 31L17 26L23 28L34 16" stroke="#E5BA80" stroke-width="2.5"/><path d="M28 16H34V22" stroke="#E5BA80" stroke-width="2"/></svg>'
ART={
'Market Overview':'<path d="M20 135V70L70 40V135M70 70L120 40V135M120 70L170 40V135M170 70L220 40V135H20M192 55V15H210V46"/><path d="M30 120L85 91L120 100L165 60L235 22" stroke="#E5BA80" stroke-width="2"/>',
'Stock Screener':'<path d="M25 25H235L155 85V132L105 145V85Z"/><path d="M45 45H215M70 62H190M110 100H150"/>',
'Chart Playground':'<path d="M25 20V140H240M40 120L80 75L120 100L160 40L200 65L235 20"/><path d="M45 130V110M85 130V95M125 130V110M165 130V75M205 130V90" stroke="#E5BA80"/>',
'Company Analysis':'<circle cx="135" cy="80" r="55"/><circle cx="135" cy="80" r="34"/><circle cx="135" cy="80" r="12"/><path d="M135 10V150M65 80H205M85 30L185 130M85 130L185 30"/>',
'Peer Comparison':'<path d="M25 135V80H75V135ZM100 135V40H150V135ZM175 135V15H225V135Z"/><path d="M15 145H240M25 60H75M100 20H150"/>',
'Portfolio Builder':'<circle cx="130" cy="80" r="60"/><path d="M130 20V80L185 104M130 80L80 114M130 80L175 40"/><circle cx="130" cy="80" r="8" fill="#E5BA80"/>',
'Backtesting Lab':'<path d="M20 125H240M35 115L70 80L105 95L145 55L180 75L230 25"/><path d="M35 125V138M95 125V138M155 125V138M215 125V138"/><circle cx="145" cy="55" r="5" fill="#E5BA80"/>',
'Methodology':'<path d="M45 20H210V140H45ZM65 45H190M65 65H190M65 85H135M65 105H135"/><circle cx="175" cy="108" r="18"/><path d="M165 108L173 116L187 98"/>'}
ICONS=['◈','⌕','▥','▣','⇄','◉','↗','≡']
ART['Factor Intelligence']='<circle cx="135" cy="80" r="55"/><circle cx="135" cy="80" r="35"/><path d="M135 15V145M70 80H200M90 35L180 125M90 125L180 35"/><circle cx="135" cy="80" r="8" fill="#E5BA80"/>'
ICONS.append('◎')
PAGES=list(ART)
PAGES.remove('Factor Intelligence'); PAGES.insert(PAGES.index('Methodology'),'Factor Intelligence')
ICONS[-2:]=['◎','≡']
def page_banner(page):
 title='Industrial Manufacturing' if page=='Market Overview' else page
 svg='<svg class="forge-art" viewBox="0 0 260 160" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#80B3BF" stroke-opacity=".17"/></pattern></defs><rect width="260" height="160" fill="url(#grid)"/><g fill="none" stroke="#A8D1D7" stroke-width="1.3">'+ART[page]+'</g></svg>'
 st.markdown(f'<div class="forge-hero">{svg}<div class="forge-hero-copy"><div class="eyebrow">FORGE / EQUITY RESEARCH</div><h1>{html.escape(title)}</h1><div class="subtitle">Quantitative research · Industrial manufacturing</div></div></div>',unsafe_allow_html=True)
def sidebar_heading(title, description):
 st.sidebar.markdown(f'<div class="research-heading">{title}</div><div class="research-description">{description}</div>',unsafe_allow_html=True)
ROOT=Path(__file__).parent
GROUPS={'Valuation':['B/M','P/E','Forward P/E','EV/EBITDA','Annual FCF Yield'],'Profitability':['GPA','ROIC','ROE','ROA','Annual Gross Margin','Operating Margin','Net Profit Margin'],'Earnings Quality':['STA','SNOA','Cash Conversion','GMgeo'],'Growth':['Annual Revenue Growth','Revenue CAGR','FCF Growth'],'Financial Health':['Altman Z','Interest Coverage','Debt/Equity','Net Debt/EBITDA'],'Momentum':['3M Return','6M Return','12M Return'],'Risk':['Volatility','Sharpe Ratio']}
METRICS=sum(GROUPS.values(),[])
PRESETS={'Balanced':[25,20,15,15,10,10,5],'Deep value':[50,15,15,5,10,0,5],'Growth':[10,20,10,40,5,10,5],'Quality':[15,35,25,5,15,0,5],'Low risk':[15,15,15,5,25,0,25]}
@st.cache_data
def load(name):
 d=pd.read_csv(ROOT/name,low_memory=False); return d[~d.Ticker.isin(['EXPE','COST'])].copy()
d=load('universe_scored.csv'); d['Metric Coverage %']=d[METRICS].notna().mean(axis=1)*100; st.sidebar.markdown('<div class="forge-brand">'+LOGO+'<div><strong>FORGE</strong><small>INDUSTRIAL EQUITY RESEARCH</small></div></div>',unsafe_allow_html=True)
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
page=st.sidebar.radio('Page',PAGES,format_func=lambda p: ICONS[PAGES.index(p)]+'  '+p)
sidebar_heading('Filter the universe','Choose which manufacturing groups to include in your research.')
sectors=st.sidebar.multiselect('Manufacturing groups',sorted(d.Sector.unique()),default=sorted(d.Sector.unique()))
sidebar_heading('Investment signals','Set Custom Score cutoffs for Buy and Sell signals (0–100).')
threshold=st.sidebar.slider('Buy score threshold',50,95,65)
sell_threshold=st.sidebar.slider('Sell score threshold',5,45,35)
st.sidebar.caption('Strong Buy: at least the higher of 80 and Buy cutoff. Strong Sell: at most the lower of 20 and Sell cutoff.')
def reset_weights():
 st.session_state['strategy_preset']='Balanced'
 st.session_state['ranking_basis']='Manufacturing universe'
 for name, defaults in PRESETS.items():
  for i, group in enumerate(GROUPS): st.session_state[name+group]=defaults[i]
 for group, metrics in GROUPS.items():
  st.session_state['custom'+group]=False
  for metric in metrics: st.session_state['metric'+metric]=5

def shared_widget(widget, label, key, default, location, *args, **kwargs):
 # Canonical values are independent of widget lifecycle and shared by both panels.
 if key not in st.session_state: st.session_state[key]=default
 widget_key=location+'__'+key
 st.session_state[widget_key]=st.session_state[key]
 def sync(): st.session_state[key]=st.session_state[widget_key]
 return widget(label,*args,key=widget_key,on_change=sync,**kwargs)

def ranking_controls(location):
 st.caption('Choose a strategy and adjust factor weights. Weights are normalized automatically; overall rankings remain fixed. Both ranking panels stay synchronized.')
 preset=shared_widget(st.selectbox,'Strategy','strategy_preset','Balanced',location,list(PRESETS))
 relative=shared_widget(st.radio,'Ranking basis','ranking_basis','Manufacturing universe',location,['Manufacturing universe','Manufacturing subgroup'])
 weights={}; metric_weights={}
 factor_columns=st.columns(2) if location=='main' else [st.container()]
 for i,(group,metrics) in enumerate(GROUPS.items()):
  with factor_columns[i%len(factor_columns)]:
   weights[group]=shared_widget(st.slider,group,preset+group,PRESETS[preset][i],location,0,100,step=5)
   mw={m:1 for m in metrics}
   if shared_widget(st.checkbox,'Customize '+group,'custom'+group,False,location):
    mw={m:shared_widget(st.slider,m,'metric'+m,5,location,0,10,step=1) for m in metrics}
   metric_weights[group]=mw
 st.button('Reset to Default Weights',key=location+'__reset',on_click=reset_weights,use_container_width=True)
 return relative,weights,metric_weights
PAGE_INTROS={'Market Overview': 'Explore the industrial manufacturing industry through an interactive financial lens. Discover leading investment candidates, compare manufacturing groups and investigate historical performance. **See how your investment preferences influence company rankings** by adjusting the financial factor weights in the sidebar.', 'Stock Screener': 'Discover potential investment opportunities by building your own financial ranking system. Adjust factor weights, customize individual financial metrics and filter companies based on your investment criteria. **Your rankings update as you experiment**, allowing you to identify companies that align with your investment strategy.', 'Chart Playground': 'Explore relationships between financial metrics through interactive visualizations. Select individual companies, apply financial criteria or choose stocks based on their overall or custom rankings. **Build your own charts** to identify trends, compare financial performance and investigate unusual companies.', 'Company Analysis': "Take a closer look at individual manufacturing companies. Explore historical stock prices, financial statements, profitability, valuation and financial health. **Investigate what drives each company's ranking** and identify its relative strengths and weaknesses.", 'Peer Comparison': 'Compare manufacturing companies side by side using financial ratios and factor scores. Evaluate how companies perform relative to their manufacturing groups and one another. **Identify competitive strengths and weaknesses** across multiple financial categories.', 'Portfolio Builder': 'Construct a hypothetical investment portfolio by selecting companies and adjusting their allocations. Explore historical returns, volatility, diversification and risk-adjusted performance. **Experiment with different portfolio weights** to understand how investment decisions affect overall portfolio performance.', 'Backtesting Lab': 'Investigate how quantitative investment strategies would have performed historically. Customize financial factor weights, portfolio size, rebalancing frequency and transaction costs. **Compare simulated investment performance against market benchmarks** to evaluate historical strategy performance.', 'Methodology': 'Understand the financial concepts and calculations behind the research platform. Explore how financial metrics, percentile rankings, factor weights and historical simulations are used to evaluate companies. **Understand what drives the results**, rather than relying solely on the rankings.'}
PAGE_INTROS['Factor Intelligence']='Stress-test company rankings across different investment philosophies and sampled factor weights. **Explore whether a company remains attractive when your assumptions change.**'
page_banner(page)
st.markdown(PAGE_INTROS[page])
if page in ['Market Overview','Stock Screener']: st.caption('Educational stock analysis based on historical financial data. Scores are relative to the selected ranking universe, not forecasts or investment advice.')
elif page=='Backtesting Lab': st.caption('Historical simulations are subject to data limitations and do not guarantee future performance.')
sidebar_heading('Build your own ranking','Select a strategy, ranking basis and factor weights to customize your rankings.')
with st.sidebar.expander('Customize factor weights',expanded=True):
 relative,weights,metric_weights=ranking_controls('sidebar')
if page=='Stock Screener':
 screener_summary=st.container()
 with st.expander('Build Your Own Ranking',expanded=True):
  relative,weights,metric_weights=ranking_controls('main')
suffix=' Industry Percentile' if relative.endswith('subgroup') else ' Percentile'
scores=pd.DataFrame(index=d.index)
for group,metrics in GROUPS.items():
 mw=metric_weights[group]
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
from research_labs import classify, SIGNAL_COLORS
d['Signal']=classify(d['Custom Score'],threshold,sell_threshold)
scope=d[d.Sector.isin(sectors)].copy()
if scope.empty: st.warning('Select a manufacturing group.'); st.stop()
# Compare current Buy membership with the fixed Balanced full-universe baseline,
# using the same current signal thresholds and selected manufacturing groups.
baseline_signal=classify(d['Overall Score'],threshold,sell_threshold)
baseline_buy=pd.Series(baseline_signal,index=d.index).loc[scope.index].isin(['Buy','Strong Buy'])
current_buy=scope.Signal.isin(['Buy','Strong Buy'])
entered=int((current_buy & ~baseline_buy).sum()); exited=int((baseline_buy & ~current_buy).sum())
def buy_change_caption():
 st.caption(f'Buy membership vs. default Balanced universe ranking: {entered} entered · {exited} left. Signals use score cutoffs; counts can change as weights change.')

cols=['Ticker','Company','Sector','Overall Score','Overall Rank','Custom Score','Custom Rank','Signal','Metric Coverage %']
def chart(fig): st.plotly_chart(fig,use_container_width=True,theme=None)
def choose(): return st.selectbox('Company',sorted(scope.Ticker),format_func=lambda t:t+' — '+str(d.loc[d.Ticker.eq(t),'Company'].iloc[0]))
def prices():
 p=load('historical_prices.csv'); p['Date']=pd.to_datetime(p.Date); return p
if page=='Market Overview':
 a,b,c,e=st.columns(4)
 a.metric('Companies',len(scope)); b.metric('Buy signals',int(scope.Signal.isin(['Buy','Strong Buy']).sum())); c.metric('Average overall score',f'{scope["Overall Score"].mean():.2f}'); e.metric('Average custom score',f'{scope["Custom Score"].mean():.2f}')
 buy_change_caption()
 st.subheader('Leading candidates')
 st.caption('Overall rankings use the fixed baseline. Custom rankings reflect your current ranking settings.')
 for tab,score,rank in zip(st.tabs(['Overall leaders','Custom leaders']),['Overall Score','Custom Score'],['Overall Rank','Custom Rank']):
  with tab:
   leaders=scope.dropna(subset=[score]).sort_values([score,'Ticker'],ascending=[False,True]).head(10)
   st.dataframe(leaders[cols+['ROIC','Annual FCF Yield','P/E']],hide_index=True)
   if not leaders.empty:
    fig=px.bar(leaders,x=score,y='Ticker',color='Sector',orientation='h',hover_name='Company',title='Top 10 by '+score)
    fig.update_yaxes(categoryorder='array',categoryarray=leaders.Ticker.tolist()[::-1]); fig.update_xaxes(range=[0,100]); chart(fig)
   else: st.info('No ranked companies under the selected settings.')
 st.subheader('Investment signal distribution')
 signal_counts=scope.Signal.value_counts().reindex(list(SIGNAL_COLORS),fill_value=0).rename_axis('Signal').reset_index(name='Companies')
 chart(px.bar(signal_counts,x='Signal',y='Companies',color='Signal',color_discrete_map=SIGNAL_COLORS,text='Companies').update_layout(showlegend=False))
 st.caption('Signals use the Custom Score, not forecasts of stock returns.')
 st.subheader('Manufacturing group insights')
 group=scope.groupby('Sector'); summary=group.agg(Companies=('Ticker','size'),**{'Average overall score':('Overall Score','mean'),'Average custom score':('Custom Score','mean'),'Buy signals':('Signal',lambda x:x.isin(['Buy','Strong Buy']).sum())}).reset_index()
 st.dataframe(summary.round(2),hide_index=True)
 chart(px.bar(summary.sort_values('Average overall score'),x=['Average overall score','Average custom score'],y='Sector',orientation='h',barmode='group',title='Average scores by manufacturing group',labels={'value':'Average score','variable':'Ranking model'}))
 st.caption('Group averages exclude missing scores. Custom scores may be subgroup-relative depending on your ranking basis.')
 st.subheader('Leaders by manufacturing group')
 leader_score=st.radio('Group leader score',['Overall Score','Custom Score'],horizontal=True,key='industry_leader_score')
 leaders=scope.dropna(subset=[leader_score]).sort_values([leader_score,'Ticker'],ascending=[False,True]).groupby('Sector',sort=False).head(1)
 st.dataframe(leaders[cols],hide_index=True)
 st.subheader('Group financial profiles')
 metric=st.selectbox('Financial metric to compare',METRICS,index=METRICS.index('ROIC'),key='industry_profile_metric')
 profile=group[metric].agg(['mean','median','count']).reset_index().rename(columns={'mean':'Average','median':'Median','count':'Companies with data'})
 st.dataframe(profile.round(4),hide_index=True)
 chart(px.bar(profile.sort_values('Median'),x='Median',y='Sector',orientation='h',title=f'Median {metric} by manufacturing group',hover_data=['Average','Companies with data']))
 st.caption('Unweighted group statistics; missing values are excluded. Median reduces the influence of extreme observations.')
 st.subheader('Score distribution')
 distribution=st.radio('Distribution score',['Overall Score','Custom Score'],horizontal=True,key='industry_distribution')
 chart(px.box(scope.dropna(subset=[distribution]),x='Sector',y=distribution,color='Sector',hover_name='Ticker',title='Score distribution across selected groups'))
 st.subheader('Historical manufacturing group performance')
 years=st.selectbox('Performance history (years)',[1,2,3,4,5],index=2,key='industry_history')
 p=prices(); p=p[p.Ticker.isin(scope.loc[scope.Currency.eq('USD'),'Ticker'])]; p=p[p.Date>=p.Date.max()-pd.DateOffset(years=years)]
 matrix=p.pivot_table(index='Date',columns='Ticker',values='Adj Close').sort_index()
 if not matrix.empty:
  # Use only stocks with a complete price history in the selected window.
  matrix=matrix.where(matrix>0).dropna(axis=1); curves={}; counts={}
  for sector,rows in group:
   tickers=matrix.columns.intersection(rows.Ticker)
   if len(tickers):
    curves[sector]=(matrix[tickers]/matrix[tickers].iloc[0]*100).mean(axis=1); counts[sector]=len(tickers)
  if curves:
   chart(px.line(pd.DataFrame(curves),title='Equal initial investment by group (base 100)',labels={'value':'Indexed value','variable':'Manufacturing group'}))
   st.caption('USD-listed current constituents with complete adjusted-price history only. Equal initial allocations, buy and hold, no fees or taxes. Retrospective comparison, not a strategy backtest; subject to survivorship bias.')
   st.dataframe(pd.DataFrame({'Manufacturing group':list(counts),'Companies included':list(counts.values())}),hide_index=True)
  else: st.info('No companies have complete price history for this period.')
 else: st.info('No USD price history for the selected groups.')
elif page=='Stock Screener':
 q=st.text_input('Search ticker or company'); s=scope[scope.Ticker.str.contains(q,case=False,regex=False)|scope.Company.str.contains(q,case=False,regex=False)]
 sig=st.multiselect('Signals',list(SIGNAL_COLORS),default=list(SIGNAL_COLORS)); s=s[s.Signal.isin(sig)]
 coverage=st.slider('Minimum metric coverage (%)',0,100,70); s=s[s['Metric Coverage %']>=coverage]
 for m in st.multiselect('Financial filters',METRICS):
  lo,hi=d[m].min(),d[m].max()
  if pd.notna(lo) and hi>lo:
   a,b=st.slider(m,float(lo),float(hi),(float(lo),float(hi))); s=s[s[m].between(a,b)]
 st.subheader('Ranking controls')
 a,b,c=st.columns(3)
 sort_by=a.selectbox('Rank by',['Custom Rank','Overall Rank','Custom Score','Overall Score'])
 rank_limit=b.selectbox('Rank filter',['All ranks','Custom Rank','Overall Rank'])
 ascending=c.selectbox('Order',['Best first','Worst first'])=='Best first'
 if rank_limit!='All ranks':
  limit=st.number_input('Maximum rank (e.g. 10 for top 10)',min_value=1,max_value=max(1,len(d)),value=min(10,len(d)),step=1)
  s=s[s[rank_limit].le(limit)]
 count=st.slider('Companies to display',1,max(2,len(d)),min(50,len(d)))
 extra=st.multiselect('Display metrics',METRICS,default=['ROIC','Annual FCF Yield','P/E'])
 out=s.sort_values(sort_by,ascending=ascending if sort_by.endswith('Rank') else not ascending,na_position='last')[cols+extra].head(count)
 with screener_summary:
  a,b,c,e=st.columns(4)
  a.metric('Companies',len(out)); b.metric('Buy signals',int(out.Signal.isin(['Buy','Strong Buy']).sum())); c.metric('Average overall score',f'{out["Overall Score"].mean():.2f}' if out['Overall Score'].notna().any() else 'N/A'); e.metric('Average custom score',f'{out["Custom Score"].mean():.2f}' if out['Custom Score'].notna().any() else 'N/A')
  st.caption(f'Summary of the {len(out)} displayed companies, after all filters and display limits. Buy signals use the current Custom Score; ranks remain relative to the selected ranking basis.')
 st.caption(f'Showing {len(out)} of {len(s)} matching companies. Custom Rank follows the ranking basis and weights selected above.')
 st.dataframe(out,hide_index=True); st.download_button('Export results',out.to_csv(index=False),'screen.csv')
elif page=='Chart Playground':
 options=METRICS+['Overall Score','Overall Rank','Custom Score','Custom Rank','Metric Coverage %']
 pool=scope.copy(); pool[options]=pool[options].replace([np.inf,-np.inf],np.nan)
 with st.expander('Select and filter stocks',expanded=True):
  signals=st.multiselect('Investment signals',sorted(pool.Signal.unique()),default=sorted(pool.Signal.unique()),key='cp_signals'); pool=pool[pool.Signal.isin(signals)]
  chosen=st.multiselect('Individual companies (empty = all eligible)',sorted(pool.Ticker),format_func=lambda t:t+' — '+str(d.loc[d.Ticker.eq(t),'Company'].iloc[0]),key='cp_tickers')
  if chosen: pool=pool[pool.Ticker.isin(chosen)]
  for metric in st.multiselect('Financial criteria',options,key='cp_filters'):
   a,b,c=st.columns(3); op=a.selectbox(metric+' condition',['At least','At most','Between'],key='cp_op'+metric); valid=scope[metric].replace([np.inf,-np.inf],np.nan).dropna()
   if valid.empty: st.caption('No data for '+metric); pool=pool.iloc[:0]; continue
   value=b.number_input(metric+' threshold',value=float(valid.median()),format='%.6f',key='cp_val'+metric)
   if op=='Between':
    upper=c.number_input(metric+' upper bound',value=float(valid.max()),format='%.6f',key='cp_upper'+metric); pool=pool[pool[metric].between(value,upper)]
   elif op=='At least': pool=pool[pool[metric]>=value]
   else: pool=pool[pool[metric]<=value]
  a,b=st.columns(2); order=a.selectbox('Select stocks by',options,index=options.index('Custom Score'),key='cp_order'); direction=b.selectbox('Selection order',['Highest values','Lowest values'],index=int(order.endswith('Rank')),key='cp_direction_'+order)
  n=st.slider('Companies to display',1,max(2,len(scope)),min(15,len(scope)),key='cp_n')
 selected=pool.dropna(subset=[order]).sort_values([order,'Ticker'],ascending=[direction=='Lowest values',True]).head(n)
 st.caption(f'{len(selected)} stocks selected from {len(pool)} matching companies. Missing selection metrics are excluded. Ratios use their stored units (e.g. 0.15 = 15% for ROIC).')
 if selected.empty: st.warning('No stocks match your selection. Adjust the filters.'); st.stop()
 mode=st.radio('Chart type',['Bar','Scatter','Historical returns','Correlation','Radar','Histogram','Box plot'],horizontal=True,key='cp_mode')
 if mode in ['Bar','Scatter','Histogram','Box plot']:
  x=st.selectbox('Financial metric',options,index=options.index('Custom Score'),key='cp_x'); color=st.selectbox('Colour by',['Sector','Ticker','Signal','None'],key='cp_color'); color=None if color=='None' else color
  plot=selected.dropna(subset=[x]).copy()
  if mode=='Scatter':
   y=st.selectbox('Y-axis metric',options,index=options.index('ROIC'),key='cp_y'); plot=plot.dropna(subset=[y]); size=st.selectbox('Bubble size',['None']+options,key='cp_size'); size=None if size=='None' else size
   if size: plot=plot.dropna(subset=[size]); plot=plot.assign(BubbleSize=plot[size].abs()); size='BubbleSize' if plot.BubbleSize.max()>0 else None
   fig=px.scatter(plot,x=x,y=y,color=color,color_discrete_map=SIGNAL_COLORS if color=='Signal' else None,size=size,hover_name='Ticker',hover_data=['Company','Overall Score','Custom Score'],title=f'{x} vs {y}')
  elif mode=='Bar': fig=px.bar(plot,x=x,y='Ticker',color=color,color_discrete_map=SIGNAL_COLORS if color=='Signal' else None,orientation='h',hover_name='Company',title=x+' by company'); fig.update_yaxes(categoryorder='array',categoryarray=plot.Ticker.tolist()[::-1]); fig.update_layout(height=max(400,22*len(plot)))
  elif mode=='Histogram': fig=px.histogram(plot,x=x,color=color,color_discrete_map=SIGNAL_COLORS if color=='Signal' else None,nbins=st.slider('Bins',5,50,20,key='cp_bins'))
  else: fig=px.box(plot,x='Sector',y=x,color=color,color_discrete_map=SIGNAL_COLORS if color=='Signal' else None,points='all',hover_name='Ticker')
  if plot.empty: st.info('No selected stocks have all required chart metrics.')
  else: chart(fig)
  st.caption(f'{len(plot)} of {len(selected)} selected stocks have the required chart data.')
 elif mode in ['Historical returns','Correlation']:
  kind=st.radio('Correlation data',['Financial metrics','Stock returns'],key='cp_corr_kind') if mode=='Correlation' else 'Stock returns'
  if kind=='Financial metrics':
   ms=st.multiselect('Correlation metrics',options,default=['ROIC','P/E','Overall Score','Custom Score'],key='cp_corr_metrics'); method=st.radio('Correlation method',['pearson','spearman'],horizontal=True,key='cp_corr_method')
   if len(ms)>1 and len(selected)>1: chart(px.imshow(selected[ms].corr(method=method,min_periods=2),zmin=-1,zmax=1,text_auto='.2f',color_continuous_scale='RdBu_r'))
   else: st.info('Select at least two stocks and two metrics.')
  else:
   years=st.slider('Price history (years)',1,5,3,key='cp_years'); p=prices(); p=p[p.Ticker.isin(selected.Ticker)].pivot_table(index='Date',columns='Ticker',values='Adj Close').sort_index(); p=p[p.index>=p.index.max()-pd.DateOffset(years=years)].where(lambda a:a>0)
   if mode=='Historical returns':
    first=p.apply(lambda s:s.dropna().iloc[0] if s.notna().any() else np.nan); chart(px.line((p/first-1)*100,labels={'value':'Cumulative return (%)','variable':'Ticker'},title='Historical adjusted-price returns')); st.caption('Each stock starts at its first available price in the selected period; returns are in local trading currency.')
   elif p.shape[1]>1: chart(px.imshow(p.pct_change(fill_method=None).corr(min_periods=20),zmin=-1,zmax=1,text_auto='.2f',color_continuous_scale='RdBu_r'))
   else: st.info('Select at least two stocks with price history.')
 else:
  basis=st.radio('Factor score basis',['Overall','Custom'],horizontal=True,key='cp_radar_basis'); factor=base_scores if basis=='Overall' else scores; radar=factor.loc[selected.index].assign(Ticker=selected.Ticker).melt(id_vars='Ticker',var_name='Factor',value_name='Score'); chart(px.line_polar(radar,r='Score',theta='Factor',color='Ticker',line_close=True,range_r=[0,100])); st.caption('Factor scores are percentiles, not raw financial ratios.')
 st.subheader('Selected companies')
 extra=st.multiselect('Additional table metrics',METRICS,default=['ROIC','P/E','Annual FCF Yield'],key='cp_table'); out=selected[cols+extra]; st.dataframe(out,hide_index=True); st.download_button('Export selected companies',out.to_csv(index=False),'chart_selection.csv',key='cp_export')
elif page=='Company Analysis':
 t=choose(); r=d[d.Ticker.eq(t)].iloc[0]; st.subheader(r.Company); st.write(r.Signal, ' | ',r.Sector)
 a,b,c,e=st.columns(4); a.metric('Overall Score',f'{r["Overall Score"]:.2f}'); b.metric('Overall Rank',f'{r["Overall Rank"]:.0f}' if pd.notna(r['Overall Rank']) else 'N/A'); c.metric('Custom Score',f'{r["Custom Score"]:.2f}'); e.metric('Custom Rank',f'{r["Custom Rank"]:.0f}' if pd.notna(r['Custom Rank']) else 'N/A')
 st.caption('Overall ranks use the full universe; custom ranks follow the selected ranking basis.')
 percentile=r['Custom Percentile']; signal=r['Signal']; strong_threshold=max(80,threshold)
 if pd.isna(percentile):
  st.info('**Insufficient data.** A valid custom ranking could not be calculated with the selected weights and available financial data.')
 else:
  reason=f'The company falls in the {signal} Custom Score band under the selected thresholds. This is a relative screening signal, not a forecast or short recommendation.'
  active_scores=scores.loc[r.name].where(pd.Series(weights).gt(0)).dropna().sort_values(ascending=False)
  detail=''
  if len(active_scores):
   detail=' Highest active factor scores: '+', '.join(f'{g} ({v:.1f}/100)' for g,v in active_scores.head(2).items())+'.'
   if len(active_scores)>2: detail+=f' Lowest active factor score: {active_scores.index[-1]} ({active_scores.iloc[-1]:.1f}/100).'
  message=f'**{signal}.** Custom score: {r["Custom Score"]:.2f}/100; custom percentile: {percentile:.1f}/100 (score-based Buy cutoff {threshold}; Sell cutoff {sell_threshold}; {relative.lower()}). {reason}{detail}'
  if signal in ['Strong Buy','Buy']: st.success(message)
  elif signal in ['Sell','Strong Sell']: st.warning(message)
  else: st.info(message)

 b,c=st.columns(2); b.metric('Price',f'{r["Stock Price"]:.2f} {r.Currency}'); c.metric('ROIC',f'{r.ROIC:.2%}')
 st.subheader('Financial factor scores')
 chart(px.bar(x=list(GROUPS),y=scores.loc[r.name].values,labels={'x':'Factor','y':'Score'},range_y=[0,100]))
 st.subheader('Financial ratio profile')
 st.caption('Select financial metrics to compare. Raw values may have different units and scales; percentile scores provide a common 0–100 scale.')
 profile_metrics=st.multiselect('Financial metrics',METRICS,default=['STA','SNOA','B/M','GPA','Altman Z'],key='company_profile_metrics')
 profile_mode=st.radio('Display values',['Raw financial values','Overall percentiles','Custom ranking basis percentiles'],horizontal=True,key='company_profile_mode')
 profile_suffix='' if profile_mode=='Raw financial values' else (' Percentile' if profile_mode=='Overall percentiles' else suffix)
 profile=pd.DataFrame({'Metric':profile_metrics,'Value':[r.get(m+profile_suffix,np.nan) for m in profile_metrics]})
 profile['Value']=pd.to_numeric(profile['Value'],errors='coerce').replace([np.inf,-np.inf],np.nan)
 missing=profile.loc[profile.Value.isna(),'Metric'].tolist(); profile=profile.dropna(subset=['Value'])
 if not profile.empty:
  fig=px.bar(profile,x='Metric',y='Value',color='Metric',text='Value',labels={'Value':'Value' if not profile_suffix else 'Percentile score'})
  fig.update_traces(texttemplate='%{y:.3f}',textposition='auto'); fig.update_layout(showlegend=False)
  if profile_suffix: fig.update_yaxes(range=[0,105])
  chart(fig)
 else: st.info('Select metrics with available data to display the profile.')
 if missing: st.caption('Unavailable values: '+', '.join(missing))
 p=prices(); p=p[p.Ticker.eq(t)].sort_values('Date'); years=st.selectbox('Price history (years)',[1,2,3,4,5],index=4); p=p[p.Date>=p.Date.max()-pd.DateOffset(years=years)]; chart(px.line(p,x='Date',y='Adj Close',title='Adjusted price history'))
 f=load('historical_financials_repaired.csv'); f=f[f.Ticker.eq(t)]; freq=st.radio('Financial frequency',['yearly','quarterly']); statement=st.selectbox('Statement',f.Statement.unique()); f=f[(f.Frequency==freq)&(f.Statement==statement)].sort_values('Date'); numeric=f.select_dtypes('number').dropna(axis=1,how='all').columns.tolist(); m=st.selectbox('Financial line item',numeric) if numeric else None
 if m: chart(px.bar(f,x='Date',y=m,title=m+' (reporting currency)'))
 st.dataframe(pd.DataFrame({'Metric':METRICS,'Value':[r[m] for m in METRICS]}),hide_index=True)
elif page=='Peer Comparison':
 ts=st.multiselect('Companies',sorted(scope.Ticker),default=scope.sort_values('Custom Score',ascending=False).Ticker.head(3).tolist(),format_func=lambda t:t+' — '+str(d.loc[d.Ticker.eq(t),'Company'].iloc[0]))
 rows=d[d.Ticker.isin(ts)].copy()
 if rows.empty: st.info('Select companies to compare.'); st.stop()
 st.dataframe(rows[['Ticker','Signal','Custom Percentile']],hide_index=True)
 mode=st.selectbox('Comparison chart',['Grouped bar chart','Radar chart','Financial heatmap','Historical returns','Ranking comparison','Peer benchmark chart','Historical financial trends'])
 if mode in ['Grouped bar chart','Financial heatmap','Peer benchmark chart']:
  ms=st.multiselect('Financial metrics',METRICS,default=['ROIC','GPA','Annual FCF Yield'])
  basis=st.radio('Display values',['Overall percentiles','Manufacturing group percentiles','Raw values'],horizontal=True,index=0)
  suf={'Overall percentiles':' Percentile','Manufacturing group percentiles':' Industry Percentile','Raw values':''}[basis]
  if ms:
   vals=rows.set_index('Ticker')[[m+suf for m in ms]].copy(); vals.columns=ms
   vals=vals.replace([np.inf,-np.inf],np.nan)
   if not suf: st.caption('Raw metrics may have different units and scales. Use percentiles for a common scale.')
   if mode=='Financial heatmap':
    chart(px.imshow(vals,text_auto='.2f',aspect='auto',**({'zmin':0,'zmax':100} if suf else {})))
   elif mode=='Grouped bar chart':
    chart(px.bar(vals.reset_index().melt(id_vars='Ticker',var_name='Metric',value_name='Value'),x='Metric',y='Value',color='Ticker',barmode='group'))
   else:
    m=st.selectbox('Benchmark metric',ms); benchmark=rows[['Ticker','Sector']].copy(); benchmark['Company value']=rows[m+suf]; benchmark['Group median']=rows.Sector.map(d.groupby('Sector')[m+suf].median()); chart(px.bar(benchmark,x='Ticker',y=['Company value','Group median'],barmode='group',title=m+' versus manufacturing group median')); st.caption('Group medians use the full saved manufacturing universe.')
  else: st.info('Select at least one financial metric.')
 elif mode=='Radar chart':
  factor_basis=st.radio('Factor scores',['Custom','Overall'],horizontal=True); fs=scores if factor_basis=='Custom' else base_scores
  chart(px.line_polar(fs.loc[rows.index].assign(Ticker=rows.Ticker).melt(id_vars='Ticker',var_name='Factor',value_name='Score'),r='Score',theta='Factor',color='Ticker',line_close=True,range_r=[0,100]))
 elif mode=='Ranking comparison':
  kind=st.radio('Compare',['Scores','Ranks'],horizontal=True); fields=['Overall Score','Custom Score'] if kind=='Scores' else ['Overall Rank','Custom Rank']; chart(px.bar(rows,x='Ticker',y=fields,barmode='group')); st.caption('Lower ranks are better. Custom ranks may be within separate manufacturing groups depending on the ranking basis.')
 elif mode=='Historical returns':
  years=st.slider('History (years)',1,5,3); p=prices(); p=p[p.Ticker.isin(ts)].pivot_table(index='Date',columns='Ticker',values='Adj Close').sort_index(); p=p.loc[p.index>=p.index.max()-pd.DateOffset(years=years)].dropna()
  if len(p)>1: chart(px.line((p/p.iloc[0]-1)*100,labels={'value':'Cumulative return (%)','variable':'Ticker'},title='Adjusted price returns from common start')); st.caption('Returns use local trading currencies, without currency conversion, and common available trading dates.')
  else: st.info('Insufficient common price history.')
 else:
  f=load('historical_financials_repaired.csv'); f=f[f.Ticker.isin(ts)]; freq=st.radio('Financial frequency',['yearly','quarterly']); f=f[f.Frequency.eq(freq)]; statements=sorted(f.Statement.dropna().unique())
  if statements:
   statement=st.selectbox('Statement',statements); f=f[f.Statement.eq(statement)].copy(); numeric=f.select_dtypes('number').dropna(axis=1,how='all').columns.tolist()
   if numeric:
    m=st.selectbox('Financial line item',numeric,index=numeric.index('TotalRevenue') if 'TotalRevenue' in numeric else 0); f['Date']=pd.to_datetime(f.Date); chart(px.line(f.sort_values('Date'),x='Date',y=m,color='Ticker',markers=True)); st.caption('Values are in each company’s reporting currency; no currency conversion is applied.')
   else: st.info('No numeric financial data available.')
  else: st.info('No financial statements available for this selection.')
 st.subheader('Peer comparison table')
 display=st.multiselect('Table metrics',METRICS,default=METRICS); st.dataframe(rows[['Ticker','Sector','Overall Score','Overall Rank','Custom Score','Custom Rank']+display],hide_index=True)

elif page=='Portfolio Builder':
 from scipy.optimize import minimize
 st.subheader('1. Select your investments')
 eligible=scope[scope.Currency.eq('USD')].copy()
 st.caption('USD-listed stocks only, so returns can be compared with SPY and XLI without currency conversion.')
 if eligible.empty: st.info('Select a manufacturing group containing USD-listed stocks.'); st.stop()
 selection=st.radio('Stock selection',['Manual','By ranking or financial metric'],horizontal=True)
 if selection=='Manual':
  ts=st.multiselect('Portfolio stocks',sorted(eligible.Ticker),default=eligible.sort_values('Custom Score',ascending=False).Ticker.head(3).tolist(),format_func=lambda t:t+' — '+str(eligible.set_index('Ticker').loc[t,'Company']))
 else:
  metric=st.selectbox('Selection metric',['Custom Rank','Overall Rank','Custom Score','Overall Score']+METRICS)
  direction=st.radio('Selection order',['Lowest values','Highest values'],index=0 if metric.endswith('Rank') else 1,horizontal=True)
  count=st.number_input('Number of stocks',1,len(eligible),min(10,len(eligible)))
  ts=eligible.dropna(subset=[metric]).sort_values(metric,ascending=direction=='Lowest values').Ticker.head(count).tolist()
 if not ts: st.info('Select at least one stock.'); st.stop()
 st.subheader('2. Investment assumptions')
 a,b,c=st.columns(3); capital=a.number_input('Initial investment ($)',100.,1e9,10000.,step=1000.); years=b.slider('History (years)',1,5,3); rf=c.number_input('Annual risk-free rate (%)',0.,20.,3.)/100
 market=st.number_input('Expected annual market return (%)',-20.,50.,8.)/100
 method=st.selectbox('Allocation method',['Equal weighting','Manual weighting','Score weighting','Minimum variance','Maximum Sharpe'])
 rebalance=st.selectbox('Rebalancing',['Buy and hold','Monthly','Quarterly','Annually','Daily'])
 p=prices(); p=p[p.Ticker.isin(ts)].pivot_table(index='Date',columns='Ticker',values='Adj Close').sort_index().reindex(columns=ts)
 bench=pd.read_csv(ROOT/'benchmark_prices.csv',parse_dates=['Date']).pivot_table(index='Date',columns='Ticker',values='Adj Close').sort_index()[['SPY','XLI']]
 p=p.join(bench,how='inner'); p=p.loc[p.index>=p.index.max()-pd.DateOffset(years=years)].where(lambda x:x>0).dropna()
 if len(p)<30: st.warning('Insufficient common price history. Choose fewer stocks or a longer period.'); st.stop()
 ret=p.pct_change().dropna(); r=ret[ts]; mu=r.mean().to_numpy()*252; cov=r.cov().to_numpy()*252; n=len(ts); equal=np.ones(n)/n
 def risk(w): return float(np.sqrt(max(w@cov@w,0)))
 def sharpe(w): return (float(w@mu)-rf)/max(risk(w),1e-12)
 def optimize(fun,extra=()):
  if n==1: return equal.copy()
  res=minimize(fun,equal,method='SLSQP',bounds=[(0.,1.)]*n,constraints=[{'type':'eq','fun':lambda w:w.sum()-1},*extra],options={'maxiter':300,'ftol':1e-10})
  if not res.success or not np.isfinite(res.x).all() or abs(res.x.sum()-1)>1e-5 or any(abs(con['fun'](res.x))>1e-5 for con in extra): return None
  w=np.clip(res.x,0,1); return w/w.sum()
 minimum=optimize(lambda w:float(w@cov@w)); maximum=optimize(lambda w:-sharpe(w))
 if method=='Manual weighting':
  inputs=st.columns(min(n,4)); w=np.array([inputs[i%len(inputs)].number_input(t+' weight',0.,100.,100./n,key='pb_weight_'+t) for i,t in enumerate(ts)])
 elif method=='Score weighting':
  score=st.radio('Weight using',['Custom Score','Overall Score'],horizontal=True); w=eligible.set_index('Ticker').loc[ts,score].fillna(0).clip(lower=0).to_numpy()
 elif method=='Minimum variance': w=minimum
 elif method=='Maximum Sharpe': w=maximum
 else: w=equal.copy()
 if w is None: st.error('Optimization did not converge. Try another allocation method.'); st.stop()
 if w.sum()<=0: st.warning('Choose positive allocation weights.'); st.stop()
 w=w/w.sum()
 st.caption(f'Common price history: {p.index[0].date()} to {p.index[-1].date()} ({len(r)} daily returns). Long-only, fully invested; no leverage.')
 beta=r.apply(lambda x:x.cov(ret.SPY)/ret.SPY.var()) if ret.SPY.var()>0 else pd.Series(np.nan,index=ts)
 capm=rf+beta*(market-rf)
 alloc=pd.DataFrame({'Ticker':ts,'Weight (%)':w*100,'Initial allocation ($)':w*capital,'Historical annual mean (%)':mu*100,'Beta vs SPY':beta.to_numpy(),'CAPM expected return (%)':capm.to_numpy()*100})
 st.subheader('3. Portfolio allocation'); st.dataframe(alloc.round(3),hide_index=True); chart(px.pie(alloc,names='Ticker',values='Weight (%)',title='Target allocations'))
 units=capital*w/p[ts].iloc[0].to_numpy(); values=[capital]; last=p.index[0]
 def period(day): return (day.year,day.month) if rebalance=='Monthly' else (day.year,(day.month-1)//3) if rebalance=='Quarterly' else day.year if rebalance=='Annually' else day
 for day,row in p[ts].iloc[1:].iterrows():
  quote=row.to_numpy(); value=float(units@quote); values.append(value)
  if rebalance!='Buy and hold' and period(day)!=period(last): units=value*w/quote
  last=day
 comp=p[['SPY','XLI']].div(p[['SPY','XLI']].iloc[0])*capital; comp.insert(0,'Portfolio',values)
 st.subheader('4. Historical performance'); chart(px.line(comp,labels={'value':'Investment value ($)','variable':'Investment'},title='Portfolio versus benchmarks'))
 stats=[]; elapsed=(p.index[-1]-p.index[0]).days/365.25
 for name,s in comp.items():
  dr=s.pct_change().dropna(); vol=dr.std()*np.sqrt(252); stats.append({'Investment':name,'Final value ($)':s.iloc[-1],'Total return (%)':100*(s.iloc[-1]/capital-1),'CAGR (%)':100*((s.iloc[-1]/capital)**(1/elapsed)-1),'Volatility (%)':100*vol,'Sharpe Ratio':(dr.mean()*252-rf)/vol if vol else np.nan})
 perf=pd.DataFrame(stats); st.dataframe(perf.round(3),hide_index=True)
 st.caption('Retrospective performance of today’s selected stocks and allocations; no fees or taxes. Optimized weights use the same historical sample, so this is not an out-of-sample strategy test.')
 st.subheader('5. Portfolio theory and diversification')
 a,b,c,e=st.columns(4); a.metric('Historical annual mean',f'{w@mu:.2%}'); b.metric('Estimated volatility',f'{risk(w):.2%}'); c.metric('Portfolio beta',f'{w@beta.to_numpy():.2f}'); e.metric('CAPM expected return',f'{w@capm.to_numpy():.2%}')
 st.markdown('Portfolio expected return is the weighted average of individual expected returns. Portfolio variance uses weights and the covariance matrix. CAPM uses the selected risk-free rate, market return and historical beta relative to SPY.')
 st.write(f'Weighted average individual volatility: {w@np.sqrt(np.maximum(np.diag(cov),0)):.2%} · Portfolio volatility: {risk(w):.2%}')
 chart(px.imshow(r.corr(),text_auto='.2f',zmin=-1,zmax=1,title='Stock return correlations'))
 st.subheader('6. Efficient frontier')
 if n<2 or minimum is None: st.info('Select at least two stocks with a solvable covariance model to display the frontier.')
 else:
  import plotly.graph_objects as go
  rng=np.random.default_rng(42); samples=rng.dirichlet(np.ones(n),size=1500); vols=np.sqrt(np.maximum(np.einsum('ij,jk,ik->i',samples,cov,samples),0)); means=samples@mu
  fig=go.Figure(go.Scatter(x=vols*100,y=means*100,mode='markers',name='Sample portfolios',marker={'size':4,'opacity':.35}))
  frontier=[]
  for target in np.linspace(float(minimum@mu),float(mu.max()),30):
   fw=optimize(lambda x:float(x@cov@x),[{'type':'eq','fun':lambda x,t=target:float(x@mu-t)}])
   if fw is not None: frontier.append((risk(fw)*100,float(fw@mu)*100))
  if frontier: fig.add_scatter(x=[x[0] for x in frontier],y=[x[1] for x in frontier],mode='lines',name='Efficient frontier')
  for label,ww in [('Your portfolio',w),('Minimum variance',minimum),('Maximum Sharpe',maximum)]:
   if ww is not None: fig.add_scatter(x=[risk(ww)*100],y=[float(ww@mu)*100],mode='markers',name=label,marker={'size':12})
  fig.update_layout(xaxis_title='Estimated annual volatility (%)',yaxis_title='Historical annual mean return (%)'); chart(fig)
 st.caption('The frontier uses historical arithmetic mean returns and annualized covariance, not CAPM forecasts. Optimization is numerical and sensitive to the selected sample; maximum Sharpe is a numerical estimate.')
 st.download_button('Download portfolio allocations',alloc.to_csv(index=False),'portfolio_allocations.csv'); st.download_button('Download historical performance',comp.to_csv(),'portfolio_performance.csv')
elif page=='Factor Intelligence':
 from research_labs import conviction
 conviction(d,scope,base_scores,PRESETS,threshold,sell_threshold)
elif page=='Backtesting Lab':
 from backtest_ui import show
 show()
else:
 st.subheader('Research approach')
 st.markdown('This platform identifies potential long investments in industrial manufacturing using financial ratios, relative rankings, portfolio analysis and historical strategy testing. Data come from Yahoo Finance via yfinance and are stored in CSV snapshots, rather than a live feed.')
 st.caption(f'{len(d)} companies in the research universe. Historical returns use adjusted closing prices.')
 with st.expander('Financial metrics and formulas',expanded=True):
  st.caption('Choose a category to explore the metrics. Higher or lower indicates the preferred ranking direction. Definitions are standard references; some stored provider ratios and preprocessing conventions have not been independently verified.')
  definitions=[
   ('Valuation','B/M','Book equity / market capitalization','Higher','More book equity per dollar of market value.'),
   ('Valuation','P/E','Price / trailing earnings per share','Lower','Less paid per dollar of positive earnings.'),
   ('Valuation','Forward P/E','Price / forecast earnings per share','Lower','Valuation relative to expected earnings.'),
   ('Valuation','EV/EBITDA','Enterprise value / EBITDA','Lower','Enterprise valuation relative to operating earnings.'),
   ('Valuation','Annual FCF Yield','Annual free cash flow / market capitalization','Higher','Cash generation relative to equity value.'),
   ('Profitability','GPA','Gross profit / total assets','Higher','Gross profitability of the asset base.'),
   ('Profitability','ROIC','NOPAT / invested capital','Higher','Operating return on invested capital.'),
   ('Profitability','ROE','Net income / shareholders equity','Higher','Profitability relative to equity.'),
   ('Profitability','ROA','Net income / total assets','Higher','Profitability relative to assets.'),
   ('Profitability','Annual Gross Margin','Annual gross profit / annual revenue','Higher','Revenue retained after direct costs.'),
   ('Profitability','Operating Margin','Operating income / revenue','Higher','Operating profitability.'),
   ('Profitability','Net Profit Margin','Net income / revenue','Higher','Revenue retained as net income.'),
   ('Earnings Quality','STA','(Net income - operating cash flow) / total assets','Lower','Lower accruals indicate stronger cash backing, other things equal.'),
   ('Earnings Quality','SNOA','(Operating assets - operating liabilities) / total assets','Lower','Lower net operating asset intensity.'),
   ('Earnings Quality','Cash Conversion','Operating cash flow / net income (standard convention)','Higher','Cash backing of reported earnings.'),
   ('Earnings Quality','GMgeo','Geometric gross-margin measure; see upstream data construction','Higher','Historical gross-margin quality measure.'),
   ('Growth','Annual Revenue Growth','Current annual revenue / prior annual revenue - 1','Higher','Year-over-year sales growth.'),
   ('Growth','Revenue CAGR','(Ending revenue / beginning revenue)^(1 / years) - 1','Higher','Compounded revenue growth.'),
   ('Growth','FCF Growth','Current FCF / prior FCF - 1','Higher','Growth in free cash flow.'),
   ('Financial Health','Altman Z','0.012 × X1 + 0.014 × X2 + 0.033 × X3 + 0.006 × X4 + 0.999 × X5','Higher','Manufacturing distress-risk indicator, not a default probability.'),
   ('Financial Health','Interest Coverage','EBIT / interest expense','Higher','Ability to service interest.'),
   ('Financial Health','Debt/Equity','Total debt / book equity','Lower','Financial leverage relative to equity.'),
   ('Financial Health','Net Debt/EBITDA','(Debt - cash) / EBITDA','Lower','Debt burden relative to operating earnings.'),
   ('Momentum','3M Return','Adjusted price / adjusted price approximately 3 months earlier - 1','Higher','Recent price performance.'),
   ('Momentum','6M Return','Adjusted price / adjusted price approximately 6 months earlier - 1','Higher','Intermediate price performance.'),
   ('Momentum','12M Return','Adjusted price / adjusted price approximately 12 months earlier - 1','Higher','Longer-term price performance.'),
   ('Risk','Volatility','Daily return standard deviation × sqrt(252)','Lower','Annualized return variability.'),
   ('Risk','Sharpe Ratio','(Annualized arithmetic return - risk-free rate) / annualized volatility','Higher','Excess return per unit of total risk.')]
  md=pd.DataFrame(definitions,columns=['Factor','Metric','Formula / definition','Preferred direction','Interpretation'])
  selected=st.selectbox('Metric category',list(GROUPS)+['All'],key='method_category')
  st.dataframe((md if selected=='All' else md[md.Factor.eq(selected)])[['Factor','Metric','Formula / definition','Preferred direction']].rename(columns={'Factor':'Category'}),hide_index=True,use_container_width=True)
  st.download_button('Download metric reference',md[['Factor','Metric','Formula / definition','Preferred direction']].rename(columns={'Factor':'Category'}).to_csv(index=False),'metric_reference.csv')
  if selected in ['Financial Health','All']:
   st.markdown('**Altman Z-Score**')
   st.latex(r'Z=0.012X_1+0.014X_2+0.033X_3+0.006X_4+0.999X_5')
   st.table(pd.DataFrame([['X1','Working capital / total assets × 100'],['X2','Retained earnings / total assets × 100'],['X3','EBIT / total assets × 100'],['X4','Market value of equity / book value of total liabilities × 100'],['X5','Sales / total assets']],columns=['Variable','Definition']))
   st.caption('X1–X4 use percentage-point inputs; X5 is a decimal ratio. Higher Z generally indicates lower distress risk.')
 with st.expander('Ranking system'):
  st.markdown('Each metric is ranked by percentile, with higher percentiles indicating more attractive values. Overall Score uses fixed Balanced weights; Custom Score uses your selected weights and ranking basis. Rank 1 is the highest score.')
  st.table(pd.DataFrame({'Factor':list(GROUPS),'Balanced weight (%)':PRESETS['Balanced']}))
  st.markdown(f'Signals are based on Custom Score, not rank percentile. **Strong Buy:** ≥ {max(80,threshold)}; **Buy:** ≥ {threshold} but below Strong Buy; **Neutral:** between {sell_threshold} and {threshold}; **Sell:** ≤ {sell_threshold} but above Strong Sell; **Strong Sell:** ≤ {min(20,sell_threshold)}. Missing scores are Insufficient Data. Signals are relative screening classifications, not trading recommendations.')
  st.caption('Missing metrics are excluded and available weights are renormalized. A factor needs 60% metric-weight coverage and a score needs 80% factor-weight coverage.')
 with st.expander('Portfolio and backtesting methodology'):
  st.markdown('**Portfolio Builder:** Compare allocations using historical returns, volatility, Sharpe ratio, beta and CAPM. Minimum variance minimizes portfolio risk; maximum Sharpe seeks the highest historical excess return per unit of risk. The efficient frontier illustrates the risk-return trade-off.')
  st.markdown('**Backtesting Lab:** Test ranked portfolios or selected stocks using buy and hold, financial scores, custom financial criteria or momentum. Historical financial statements are assumed available 90 days after fiscal year-end. Signals use information available before execution; qualifying stocks are equally weighted in rule-based strategies. Trading costs are estimated from allocation changes. Cash earns no interest.')
  st.caption('Historical rankings omit valuation because point-in-time valuation data are unavailable. SPY represents the S&P 500; XLI represents the broader industrial sector. CAGR measures compounded annual return; volatility measures return variability; Sharpe measures excess return per unit of risk.')
 with st.expander('Research limitations'):
  st.markdown("""- **Survivorship bias:** the current stock universe may exclude historical failures or delistings.
- **Look-ahead risk:** reporting dates are estimated and statements may be restated.
- **Overfitting:** strategies and portfolio weights chosen using historical results may not perform similarly in the future. Portfolio optimization is in-sample.
- **Data and execution:** missing data, stale prices, reporting currencies and simplified trading costs may affect results. Taxes, spreads and market impact are excluded.

This platform is for educational research. Historical performance does not guarantee future results.""")
