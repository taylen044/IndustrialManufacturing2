import streamlit as st
import pandas as pd
import plotly.express as px
import backtest as bt
@st.cache_data
def prepared(): return bt.prepare()
def show():
 st.header('Backtesting Lab'); st.caption('Historical simulation • independent of current screener weights and filters • USD-listed universe for custom runs')
 mode=st.radio('Research mode',['Custom backtest','Strategy comparison','Diversification & sensitivity','Out-of-sample'],horizontal=True)
 if mode=='Strategy comparison':
  s=pd.read_csv(bt.ROOT/'strategy_comparison.csv',parse_dates=['Date']).set_index('Date'); st.plotly_chart(px.line(s,title='Original Colab strategy experiments'),use_container_width=True); st.dataframe(pd.read_csv(bt.ROOT/'strategy_summary.csv'),hide_index=True); st.dataframe(pd.read_csv(bt.ROOT/'execution_check.csv'),hide_index=True); st.warning('Strategies started investing on different dates. Original experiments are preserved, not recomputed by the custom engine.'); common=s.loc['2024-07-01':]; st.plotly_chart(px.line(common/common.iloc[0]*10000,title='Common-period comparison (rebased)')); return
 p=prepared(); dates=p[0].index; preset=st.selectbox('Historical strategy',list(bt.PRESETS)); weights={}; mw={}
 with st.expander('Historical factor weights',expanded=True):
  cols=st.columns(3)
  for i,(g,ms) in enumerate(bt.GROUPS.items()):
   weights[g]=cols[i%3].slider(g,0,100,bt.PRESETS[preset][i],key='bt'+preset+g)
   if cols[i%3].checkbox('Individual weights: '+g,key='btm'+g):
    for m in ms: mw[m]=cols[i%3].slider(m,0,10,5,key='btmetric'+m)
 a,b,c=st.columns(3); start=a.date_input('Start',pd.Timestamp('2023-01-03').date(),min_value=dates[1].date(),max_value=dates[-1].date()); end=b.date_input('End',dates[-1].date(),min_value=dates[1].date(),max_value=dates[-1].date()); capital=c.number_input('Initial capital ($)',100.,1e9,10000.,step=1000.); n=a.slider('Holdings',5,50,10); freq=b.selectbox('Rebalance',['Monthly','Quarterly','Semi-annually','Annually'],index=1); cost=c.number_input('Cost per traded dollar (%)',0.,5.,.1,step=.05)/100
 if mode=='Out-of-sample': split=st.date_input('First evaluation date',pd.Timestamp('2025-01-02').date(),min_value=dates[1].date(),max_value=dates[-1].date()); st.caption('Freeze weights before evaluating. This split is retrospective, not an untouched prospective test.')
 if mode=='Diversification & sensitivity':
  st.dataframe(pd.read_csv(bt.ROOT/'diversification_summary.csv'),hide_index=True); st.dataframe(pd.read_csv(bt.ROOT/'rebalance_summary.csv'),hide_index=True); dimension=st.selectbox('Custom sensitivity variable',['Holdings','Rebalancing','Transaction costs']); st.caption('Runs the same strategy while changing one variable.')
 if st.button('Run simulation',type='primary'):
  try:
   if mode=='Diversification & sensitivity':
    vals={'Holdings':[5,10,20,30,50],'Rebalancing':['Monthly','Quarterly','Semi-annually','Annually'],'Transaction costs':[0,.001,.0025,.005]}[dimension]; results=[]
    for v in vals:
     h,co,t,sk=bt.run(p,start,end,capital,v if dimension=='Holdings' else n,v if dimension=='Rebalancing' else freq,v if dimension=='Transaction costs' else cost,weights,mw); results.append({'Scenario':str(v),**bt.metrics(co,capital).loc['Strategy'].to_dict(),'Rebalances':len(t)})
    st.session_state['bt_result']=(mode,pd.DataFrame(results));
   elif mode=='Out-of-sample':
    if not start<split<end: raise ValueError('Evaluation date must fall inside selected period.')
    st.session_state['bt_result']=(mode,[(label,bt.run(p,s,e,capital,n,freq,cost,weights,mw)) for label,s,e in [('Development',start,pd.Timestamp(split)-pd.Timedelta(days=1)),('Evaluation',split,end)]],capital)
   else: st.session_state['bt_result']=(mode,[('Custom simulation',bt.run(p,start,end,capital,n,freq,cost,weights,mw))],capital)
  except ValueError as e: st.error(str(e)); return
 result=st.session_state.get('bt_result');
 if result and result[0]==mode:
  st.caption('Showing last completed run; rerun after changing inputs.')
  if mode=='Diversification & sensitivity': st.dataframe(result[1],hide_index=True); st.plotly_chart(px.bar(result[1],x='Scenario',y='Sharpe Ratio')); return
  for label,(h,co,t,sk) in result[1]:
   cap=result[2]; m=bt.metrics(co,cap); st.subheader(label); a,b,c,d=st.columns(4); a.metric('Final value',f'${m.loc["Strategy","Final Value ($)"]:,.2f}'); b.metric('Total return',f'{m.loc["Strategy","Total Return (%)"]:.2f}%'); c.metric('Sharpe',f'{m.loc["Strategy","Sharpe Ratio"]:.2f}'); d.metric('Max drawdown',f'{m.loc["Strategy","Max Drawdown (%)"]:.2f}%'); st.plotly_chart(px.line(co,title='Portfolio growth vs benchmarks')); st.plotly_chart(px.line((co/co.cummax().clip(lower=cap)-1)*100,title='Drawdown (%)')); st.plotly_chart(px.line(co.pct_change(63)*100,title='Rolling 63-trading-day return (%)')); st.dataframe(m.round(3)); st.write('Rebalances:',len(t),'| Days fully in cash:',int((h.Cash>=h.Strategy-.01).sum()),'| Missing quote days:',int((h['Missing Holding Prices']>0).sum())); st.subheader('Historical holdings and trades'); st.dataframe(t,hide_index=True); st.write('Skipped rebalances'); st.dataframe(sk,hide_index=True); st.download_button('Download performance',co.to_csv(),label.lower().replace(' ','_')+'.csv',key='download'+label); st.download_button('Download trades',t.to_csv(index=False),label.lower().replace(' ','_')+'_trades.csv',key='trades'+label)
 st.info('Limitations: current-universe survivorship bias; assumed 90-day financial reporting lag; potentially restated statements; no historical valuation factors; stale quotes carried forward for marking only; approximate fees; no taxes or slippage beyond selected fee. Historical performance is not a forecast.')
