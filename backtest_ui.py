import streamlit as st
import pandas as pd
import plotly.express as px
import backtest as bt

LABELS={'SPY':'SPY — S&P 500','XLI':'XLI — Industrial sector'}
DESCRIPTIONS={'Balanced':'Combines profitability, earnings quality, growth, financial health, momentum and risk.','Quality':'Prioritizes profitability and reliable earnings.','Growth':'Prioritizes growth in revenue, net income and free cash flow.','Momentum':'Prioritizes recent stock returns.','Low Risk':'Prioritizes financial health and lower historical risk.','Fundamental':'Uses financial statement factors without momentum or market risk factors.'}
@st.cache_data
def prepared(): return bt.prepare()
def saved(name):
    d=pd.read_csv(bt.ROOT/name)
    return d.loc[:,~d.columns.str.contains('drawdown',case=False)]
def table(d): st.dataframe(d.round(3),use_container_width=True)
def plot(d,title): st.plotly_chart(px.line(d.rename(columns=LABELS),title=title,labels={'value':'Investment value ($)','variable':'Investment'}),use_container_width=True,theme=None)
def settings(p,key):
    dates=p[0].index
    preset=st.selectbox('Investment strategy',list(bt.PRESETS)+['Custom'],key=key+'preset')
    st.write(DESCRIPTIONS.get(preset,'Build your own strategy from the financial factors below.'))
    base=bt.PRESETS.get(preset,bt.PRESETS['Balanced']); weights={}; mw={}
    with st.expander('Customize financial factor weights',expanded=preset=='Custom'):
        st.caption('Weights are normalized automatically. Historical valuation ratios are unavailable, so they are excluded.')
        cols=st.columns(2)
        for i,(g,ms) in enumerate(bt.GROUPS.items()):
            weights[g]=cols[i%2].slider(g,0,100,base[i],key=key+preset+g)
            if cols[i%2].checkbox('Individual metrics: '+g,key=key+preset+'check'+g):
                for m in ms: mw[m]=cols[i%2].slider(m,0,10,5,key=key+preset+m)
    a,b=st.columns(2)
    start=a.date_input('Starting date',max(dates[1],pd.Timestamp('2023-01-03')).date(),min_value=dates[1].date(),max_value=dates[-1].date(),key=key+'start')
    end=b.date_input('Ending date',dates[-1].date(),min_value=dates[1].date(),max_value=dates[-1].date(),key=key+'end')
    capital=a.number_input('Starting investment ($)',100.,1e9,10000.,step=1000.,key=key+'capital')
    n=b.slider('Number of stocks',5,50,10,key=key+'n',help='Number of highest-ranked eligible companies held at each rebalance.')
    freq=a.selectbox('Rebalancing frequency',['Monthly','Quarterly','Semi-annually','Annually'],index=1,key=key+'freq',help='How often rankings and holdings are updated.')
    cost=b.number_input('Transaction cost (%)',0.,5.,.1,step=.05,key=key+'cost')/100
    st.info(f'From {start} to {end}, the simulation starts with ${capital:,.2f}, attempts to buy the top {n} eligible stocks in equal weights, and updates holdings {freq.lower()}. Trading costs are {cost:.2%} of traded value. If there are insufficient eligible stocks or missing trade quotes, the rebalance is skipped.')
    return start,end,capital,n,freq,cost,weights,mw

def results(run,capital,key):
    h,co,t,sk=run; m=bt.metrics(co,capital); s=m.loc['Strategy']
    a,b,c,d=st.columns(4)
    a.metric('Final value',f'${s["Final Value ($)"]:,.2f}'); b.metric('Total return',f'{s["Total Return (%)"]:.2f}%'); c.metric('Annualized return',f'{s["CAGR (%)"]:.2f}%'); d.metric('Sharpe ratio',f'{s["Sharpe Ratio"]:.2f}')
    st.subheader('What happened?')
    st.write(f'The strategy returned {s["Total Return (%)"]:.2f}% overall, with annualized volatility of {s["Volatility (%)"]:.2f}%.')
    for k in ['SPY','XLI']:
        diff=s['Total Return (%)']-m.loc[k,'Total Return (%)']; sd=s['Sharpe Ratio']-m.loc[k,'Sharpe Ratio']
        st.write(f'Compared with {LABELS[k]}, the strategy returned {diff:+.2f} percentage points more (negative means underperformance). Its Sharpe ratio difference was {sd:+.2f}.')
    plot(co,'Growth of your investment'); table(m.rename(index=LABELS))
    fees=t['Transaction Cost'].sum() if not t.empty else 0
    st.write(f'Completed rebalances: {len(t)} | Trading costs: ${fees:,.2f} | Days fully in cash: {int((h.Cash>=h.Strategy-.01).sum())} | Missing quote days: {int((h["Missing Holding Prices"]>0).sum())}')
    with st.expander('Historical holdings, trades and skipped rebalances'):
        table(t); table(sk)
        st.plotly_chart(px.line(co.rename(columns=LABELS).pct_change(63)*100,title='Rolling 63-trading-day return (%)'),theme=None)
        st.download_button('Download trades',t.to_csv(index=False),key+'_trades.csv',key=key+'trades')
    st.download_button('Download investment history',co.to_csv(),key+'_history.csv',key=key+'history')

def selected_run(p, tickers, start, end, capital, method, freq, cost, threshold, lookback, criteria=None, match="All"):
    prices, benchmarks, financials, signals = p
    dates=prices.index[(prices.index>=pd.Timestamp(start)) & (prices.index<=pd.Timestamp(end))]
    if len(dates)<2 or not tickers: raise ValueError('Select stocks and at least two trading days.')
    quotes=prices[tickers]; marks=quotes.ffill(); cash=float(capital); units=pd.Series(dtype=float); rows=[]; trades=[]; skipped=[]; decisions=[]; last=None
    for day in dates:
        q=quotes.loc[day]; old=units*marks.loc[day].reindex(units.index); value=cash+old.sum(); missing=int(q.reindex(units.index).isna().sum())
        period=(day.year,(day.month-1)//{'Monthly':1,'Quarterly':3,'Semi-annually':6,'Annually':12}[freq])
        if (method=='Buy and Hold' and last is None) or (method!='Buy and Hold' and period!=last):
            last=period; signal=prices.index[prices.index.get_loc(day)-1]
            eligible=[]; review=[]
            if method=='Financial Score Strategy':
                scores=bt.rank(signal,p,dict(zip(bt.GROUPS,bt.PRESETS['Balanced'])),{})
            elif method=='Momentum Strategy': scores=signals[lookback].loc[signal]*100
            elif method=='Financial Criteria Strategy':
                snapshot=financials[financials['Available Date'].le(signal)&financials['Fiscal Date'].ge(signal-pd.Timedelta(days=550))].drop_duplicates('Ticker',keep='last').set_index('Ticker')
            for t in tickers:
                val=float('nan'); reason=''; qualifies=False
                if method=='Buy and Hold': qualifies=True; reason='Initial purchase'
                elif method=='Financial Criteria Strategy':
                    checks=[]; notes=[]
                    for metric,op,limit in criteria or []:
                        v=snapshot[metric].get(t,float('nan'))
                        ok=pd.notna(v) and (v>=limit if op=='>=' else v<=limit)
                        checks.append(ok); notes.append(f'{metric}: {v:.4g} {op} {limit:g} ({"pass" if ok else "missing" if pd.isna(v) else "fail"})')
                    qualifies=bool(checks) and (all(checks) if match=='All' else any(checks)); reason='; '.join(notes)
                else:
                    val=scores.get(t,float('nan')); qualifies=pd.notna(val) and val>=threshold
                    reason='Missing historical signal' if pd.isna(val) else f'{val:.2f} vs minimum {threshold:g}'
                if qualifies: eligible.append(t)
                review.append({'Date':day,'Ticker':t,'Signal value':val,'Threshold':threshold,'Qualified':qualifies,'Reason':reason,'Previously held':t in units.index})
            blocked=bool(missing or q.reindex(eligible).isna().any())
            for item in review:
                item['Decision']='Skipped (missing quote)' if blocked else ('Hold / rebalance' if item['Previously held'] else 'Buy') if item['Qualified'] else ('Sell' if item['Previously held'] else 'Stay in cash / not held')
                decisions.append(item)
            if missing or q.reindex(eligible).isna().any():
                skipped.append({'Date':day,'Reason':'Missing execution quote'})
            else:
                idx=units.index.union(pd.Index(eligible)); current=old.reindex(idx,fill_value=0.); target=pd.Series(0.,index=idx)
                if eligible: target.loc[eligible]=value/len(eligible)
                fee=float((target-current).abs().sum()*cost)
                if eligible: target.loc[eligible]=(value-fee)/len(eligible)
                units=target.loc[eligible]/q.loc[eligible]; cash=0. if eligible else value-fee; value-=fee
                trades.append({'Date':day,'Signal Date':signal if method!='Buy and Hold' else pd.NaT,'Holdings':', '.join(eligible) or 'Cash','Transaction Cost':fee,'Turnover':float((target-current).abs().sum()/max(value,1))})
        rows.append({'Date':day,'Strategy':value,'Cash':cash,'Missing Holding Prices':missing})
    h=pd.DataFrame(rows).set_index('Date'); co=h[['Strategy']].join(benchmarks.reindex(dates))
    for k in ['SPY','XLI']:
        if pd.isna(co[k].iloc[0]) or co[k].iloc[0]<=0: raise ValueError('Benchmark starting price unavailable.')
        co[k]=co[k]/co[k].iloc[0]*capital
    return h,co,pd.DataFrame(trades),pd.DataFrame(skipped),pd.DataFrame(decisions)

def individual():
    p=prepared(); dates=p[0].index
    names=pd.read_csv(bt.ROOT/'universe_scored.csv',usecols=['Ticker','Company']).drop_duplicates('Ticker').set_index('Ticker').Company.to_dict()
    st.subheader('Test selected companies')
    st.write('Choose one or more stocks and test a historical investment rule. Qualifying stocks receive equal allocations at each decision; if none qualify, the strategy holds cash.')
    tickers=st.multiselect('Companies',list(p[0].columns),format_func=lambda t:f'{t} — {names.get(t,t)}')
    method=st.radio('Investment rule',['Buy and Hold','Financial Score Strategy','Financial Criteria Strategy','Momentum Strategy'])
    a,b=st.columns(2)
    start=a.date_input('Starting date',max(dates[1],pd.Timestamp('2023-01-03')).date(),min_value=dates[1].date(),max_value=dates[-1].date(),key='indstart')
    end=b.date_input('Ending date',dates[-1].date(),min_value=dates[1].date(),max_value=dates[-1].date(),key='indend')
    capital=a.number_input('Starting investment ($)',100.,1e9,10000.,step=1000.,key='indcapital'); cost=b.number_input('Transaction cost (%)',0.,5.,.1,step=.05,key='indcost')/100
    freq='Quarterly'; threshold=0.; lookback='6M Return'; criteria=[]; match='All'
    if method!='Buy and Hold': freq=st.selectbox('Review frequency',['Monthly','Quarterly','Semi-annually','Annually'],index=1,key='indfreq')
    if method=='Financial Score Strategy':
        threshold=st.slider('Minimum historical Balanced score (out of 100)',0,100,60,key='indscore'); st.caption('Scores are calculated against the full eligible historical universe, not just selected stocks. This is a score threshold, not a percentile threshold. Historical valuation is excluded.')
    elif method=='Financial Criteria Strategy':
        st.caption('Enter ratios as decimals (15% = 0.15). Missing data never passes a criterion. Only financial statements estimated available at the signal date are used.')
        metrics=[m for g,ms in bt.GROUPS.items() if g not in ['Momentum','Risk'] for m in ms]
        count=st.slider('Number of financial criteria',1,6,2)
        match=st.radio('Require stocks to meet',['All','Any'],horizontal=True)
        defaults={'GPA':.2,'STA':0.,'ROE':.15,'Revenue Growth':.05}
        for i in range(count):
            c1,c2,c3=st.columns(3); m=c1.selectbox('Financial metric',metrics,index=metrics.index(['GPA','STA','ROE','Revenue Growth','ROA','SNOA'][i]),key=f'crit_m{i}')
            op=c2.selectbox('Condition',['>=','<='],index=int(m in ['STA','SNOA','Debt/Equity','Net Debt/EBITDA']),key=f'crit_op{i}_{m}')
            limit=c3.number_input('Threshold',value=float(defaults.get(m,0)),format='%.4f',step=.01,key=f'crit_v{i}_{m}'); criteria.append((m,op,limit))
    elif method=='Momentum Strategy':
        lookback=st.selectbox('Historical return period',['3M Return','6M Return','12M Return'],index=1); threshold=st.number_input('Minimum historical return (%)',-100.,500.,0.,step=5.); st.caption('Uses the previous trading day’s trailing return to decide whether to hold each stock.')
    else: st.caption('Purchases once at the start, with no subsequent rebalancing. Missing initial quotes prevent the purchase.')
    st.info('Signals use the previous trading day; trades execute at the next decision-day adjusted close. Cash earns no interest. Fees are approximate; missing execution quotes cause the entire trade to be skipped.')
    if st.button('Run selected-stock backtest',type='primary'):
        st.session_state.pop('ind_result',None)
        try:
            with st.spinner('Testing selected stocks...'):
                run=selected_run(p,tickers,start,end,capital,method,freq,cost,threshold,lookback,criteria,match)
                baseline=selected_run(p,tickers,start,end,capital,'Buy and Hold',freq,cost,0,lookback)
                if baseline[2].empty: baseline=None
                st.session_state['ind_result']=(run,capital,method,tickers,baseline)
        except ValueError as e: st.error(str(e))
    if 'ind_result' in st.session_state and len(st.session_state['ind_result'])==5:
        run,cap,rule,stocks,baseline=st.session_state['ind_result']; st.caption('Last completed run: '+rule+' — '+', '.join(stocks))
        h,co,tr,sk,dec=run; co=co.copy()
        if baseline is not None: co['Selected stocks — Buy and Hold']=baseline[1]['Strategy']
        else: st.warning('Buy-and-hold comparison unavailable: missing initial execution quotes.')
        results((h,co,tr,sk),cap,'individual')
        st.subheader('Why did the strategy trade or hold cash?')
        cash_pct=h.Cash/h.Strategy*100
        st.plotly_chart(px.line(pd.DataFrame({'Cash (%)':cash_pct,'Invested (%)':100-cash_pct}),title='Cash and invested allocation',labels={'value':'Allocation (%)'}),use_container_width=True,theme=None)
        if cash_pct.ge(99.999).all(): st.warning('No investment was executed. Review the decisions below for unmet thresholds, missing historical signals or missing execution quotes.')
        if not dec.empty:
            if rule in ['Financial Score Strategy','Momentum Strategy']:
                chart=px.line(dec,x='Date',y='Signal value',color='Ticker',markers=True,title='Historical signals at review dates'); chart.add_hline(y=float(dec.Threshold.iloc[0]),line_dash='dash',annotation_text='Minimum required'); st.plotly_chart(chart,use_container_width=True,theme=None)
            table(dec.drop(columns=['Previously held','Signal value','Threshold']) if rule=='Financial Criteria Strategy' else dec)
            st.download_button('Download decision history',dec.to_csv(index=False),'stock_decisions.csv')
        co=run[1]; raw=p[0].reindex(co.index)[stocks]; valid=raw.columns[raw.iloc[0].notna() & raw.iloc[-1].notna()]; raw=raw[valid].ffill()
        if len(valid):
            st.subheader('Individual stock buy-and-hold comparison'); st.caption('Each line starts with the same investment, independently of the strategy, before trading fees. Stocks missing starting or ending quotes are omitted; intermediate missing quotes are carried forward.'); plot(raw/raw.iloc[0]*cap,'Selected stocks individually'); table(bt.metrics(raw/raw.iloc[0]*cap,cap))

def show():
    st.markdown('**How backtesting works:** Rank stocks using information estimated to be available at each historical decision date, buy the leading eligible stocks, and repeat at each rebalance. Compare the resulting investment with two benchmarks.')
    st.caption('SPY tracks the S&P 500 (broad US market). XLI tracks the industrial sector of the S&P 500. The historical model uses USD-listed stocks and is independent of the current screener settings.')
    mode=st.radio('Research section',['Run Your Own Backtest','Compare Strategies','Individual Stock Backtesting','Factor Effectiveness Lab','Advanced Research'],horizontal=True)
    if mode=='Compare Strategies':
        st.subheader('Compare six investment approaches')
        table(pd.DataFrame(list(DESCRIPTIONS.items()),columns=['Strategy','What it prioritizes']))
        s=saved('strategy_comparison.csv').set_index('Date'); s.index=pd.to_datetime(s.index)
        common=st.checkbox('Compare from July 2024 using a common starting value',value=True)
        if common:
            s=s.loc['2024-07-01':]; s=s/s.iloc[0]*10000
        plot(s,'Historical strategy comparison')
        m=bt.metrics(s,10000); table(m.rename(index=LABELS))
        st.plotly_chart(px.bar(m.reset_index(),x='index',y='Total Return (%)',labels={'index':'Strategy'},title='Total return comparison'),theme=None)
        st.caption('Original saved Colab experiments; strategies started investing on different dates. Rebasing compares subsequent performance but does not rerun holdings. Metrics are recalculated for the displayed period.')
        with st.expander('Original experiment statistics and investment dates'):
            table(saved('strategy_summary.csv')); table(saved('execution_check.csv'))
    elif mode=='Run Your Own Backtest':
        p=prepared(); st.subheader('1. Configure your strategy'); args=settings(p,'own')
        if st.button('Run backtest',type='primary'):
            st.session_state.pop('own_result',None)
            try:
                with st.spinner('Simulating historical investment decisions...'): st.session_state['own_result']=(bt.run(p,*args),args[2])
            except ValueError as e: st.error(str(e))
        if 'own_result' in st.session_state:
            st.subheader('2. Understand your results'); st.caption('Last completed simulation. Run again after changing settings.'); results(*st.session_state['own_result'],'own')
    elif mode=='Individual Stock Backtesting':
        individual()
    elif mode=='Factor Effectiveness Lab':
        from research_labs import effectiveness
        effectiveness(prepared())
    else:
        research=st.selectbox('Research question',['Diversification','Rebalancing frequency','Transaction costs','Separate evaluation period'])
        if research=='Diversification': st.write('Does holding more stocks reduce volatility?'); table(saved('diversification_summary.csv'))
        elif research=='Rebalancing frequency': st.write('How does trading frequency affect returns and costs?'); table(saved('rebalance_summary.csv'))
        elif research=='Transaction costs': st.write('How sensitive is performance to trading fees?')
        else: st.write('Compare a development period and a later evaluation period using identical settings. This is retrospective, not a genuinely untouched test.')
        p=prepared(); args=settings(p,'adv'); start,end,capital,n,freq,cost,w,mw=args
        if research=='Separate evaluation period': split=st.date_input('First evaluation date',pd.Timestamp('2025-01-02').date(),min_value=p[0].index[1].date(),max_value=p[0].index[-1].date())
        if st.button('Run research experiment',type='primary'):
            st.session_state.pop('adv_result',None)
            try:
                with st.spinner('Running historical experiments...'):
                    if research=='Separate evaluation period':
                        if not start<split<end: raise ValueError('Evaluation date must fall inside the selected period.')
                        out=[(label,bt.run(p,a,b,capital,n,freq,cost,w,mw)) for label,a,b in [('Development',start,pd.Timestamp(split)-pd.Timedelta(days=1)),('Evaluation',split,end)]]
                    else:
                        vals={'Diversification':[5,10,20,30,50],'Rebalancing frequency':['Monthly','Quarterly','Semi-annually','Annually'],'Transaction costs':[0,.001,.0025,.005]}[research]; rows=[]
                        for v in vals:
                            h,co,t,sk=bt.run(p,start,end,capital,v if research=='Diversification' else n,v if research=='Rebalancing frequency' else freq,v if research=='Transaction costs' else cost,w,mw)
                            rows.append({'Scenario':f'{v:.2%}' if research=='Transaction costs' else str(v),**bt.metrics(co,capital).loc['Strategy'].to_dict(),'Rebalances':len(t),'Trading costs ($)':t['Transaction Cost'].sum() if not t.empty else 0})
                        out=pd.DataFrame(rows)
                    st.session_state['adv_result']=(research,out,capital)
            except ValueError as e: st.error(str(e))
        r=st.session_state.get('adv_result')
        if r and r[0]==research:
            st.caption('Last completed experiment; rerun after changing settings.')
            if isinstance(r[1],pd.DataFrame):
                table(r[1]); metric=st.selectbox('Compare results by',['Total Return (%)','CAGR (%)','Volatility (%)','Sharpe Ratio','Trading costs ($)']); st.plotly_chart(px.bar(r[1],x='Scenario',y=metric),theme=None)
            else:
                for label,run in r[1]: st.subheader(label); results(run,r[2],label)
    with st.expander('Financial terms explained'):
        table(pd.DataFrame([('Final value','Ending investment value'),('Total return','Overall percentage gain or loss'),('CAGR','Equivalent annual compounded return'),('Volatility','Annualized standard deviation of daily returns'),('Sharpe ratio','Annualized arithmetic excess return per unit of volatility; assumes a 3% annual risk-free rate'),('Excess return','Difference in total returns versus a benchmark, in percentage points'),('Transaction costs','Estimated fees on traded value'),('Turnover','Approximate traded value relative to portfolio value')],columns=['Metric','Meaning']))
    st.info('Limitations: current-universe survivorship bias; assumed 90-day financial reporting lag; potentially restated statements; no historical valuation factors; stale quotes carried forward for marking only; approximate fees; no taxes or slippage beyond selected fee. Historical performance is not a forecast.')
