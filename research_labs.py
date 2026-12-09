import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


SIGNAL_COLORS={'Strong Buy':'#176B45','Buy':'#42966D','Neutral':'#929BA3','Sell':'#C46A60','Strong Sell':'#A82D35','Insufficient Data':'#64748B'}

def classify(percentile, buy, sell):
    return np.select([pd.isna(percentile),percentile>=max(90,buy),percentile>=buy,percentile<=min(10,sell),percentile<=sell],['Insufficient Data','Strong Buy','Buy','Strong Sell','Sell'],default='Neutral')


def scenario_ranks(scores, weights):
    a=scores.to_numpy(float); w=np.asarray(weights,float)
    valid=np.isfinite(a); den=valid.astype(float)@w.T
    num=np.nan_to_num(a,nan=0)@w.T
    result=np.divide(num,den,out=np.full_like(num,np.nan),where=(den>0)&(den>=.8*w.sum(axis=1)))
    return pd.DataFrame(result,index=scores.index).rank(ascending=False,method='min')


def conviction(d, scope, scores, presets, threshold, sell_threshold):
    st.subheader('Does your investment thesis survive changing priorities?')
    st.write('The Conviction Lab tests whether a company remains an attractive Buy candidate when investment priorities change. A company that ranks well under many different factor weights is less dependent on one particular investment philosophy. This is a test of ranking stability, not a historical backtest.')
    st.caption('Full-universe ranks using fixed factor scores and equal metric weights within each factor. Sidebar custom weights do not affect this experiment; group filters only control which companies you can select.')
    ticker=st.selectbox('Company',sorted(scope.Ticker),format_func=lambda t:t+' - '+str(d.loc[d.Ticker.eq(t),'Company'].iloc[0]),key='conv_ticker')
    idx=d.index[d.Ticker.eq(ticker)][0]
    presets={**presets,'Momentum':[0,0,0,0,0,100,0]}
    st.markdown('**1. Compare investment philosophies**')
    st.write('Each philosophy emphasizes different financial characteristics. A lower numerical rank is better; rank 1 is the highest-ranked company.')
    ranks=scenario_ranks(scores,list(presets.values()))
    r=pd.DataFrame({'Investment philosophy':list(presets),'Rank':ranks.loc[idx].values})
    st.plotly_chart(px.bar(r.dropna(),x='Rank',y='Investment philosophy',orientation='h',text='Rank',title='Rank by investment philosophy (lower is better)').update_xaxes(range=[0,len(d)+1]),theme=None,use_container_width=True)
    st.caption('Missing bars mean insufficient factor coverage under that philosophy.')
    st.markdown('**2. Test different factor weights**')
    st.write('Each weight combination is a new allocation of importance across the seven factor categories. All weights add to 100%. For example, one combination may emphasize valuation while another emphasizes profitability. More combinations give a more detailed picture of ranking sensitivity, not more historical evidence.')
    a,b,c=st.columns(3)
    n=a.selectbox('Weight combinations',[250,1000,2500],index=1,help='Number of alternative factor-weight allocations to test.')
    spread=b.selectbox('Weight variation',['Near balanced','Broad variation','Extreme variation'],help='Controls how far sampled weights tend to move away from Balanced weights.')
    top=c.slider('Top rank cutoff',1,len(d),min(20,len(d)),help='Measures how often the company ranks at or above this position; separate from the Buy percentile threshold.')
    st.caption({'Near balanced':'Near balanced: weights generally stay close to the original Balanced strategy.','Broad variation':'Broad variation: weights can differ substantially, testing a wider range of priorities.','Extreme variation':'Extreme variation: combinations often concentrate heavily on a small number of factors.'}[spread])
    rng=np.random.default_rng(42); alpha={'Near balanced':40,'Broad variation':7,'Extreme variation':1}[spread]
    w=rng.dirichlet(np.asarray(presets['Balanced'])/100*alpha,size=n)
    rr=scenario_ranks(scores,w); row=rr.loc[idx]; eligible=row.notna(); qualified=(row<=top)&eligible
    # Candidate percentile follows the main app's average-tie percentile convention.
    counts=rr.notna().sum(axis=0)
    # Average tied ranks can be recovered by ranking the minimum ranks again.
    avg=rr.rank(axis=0,ascending=True,method='average')
    percentile=(counts-avg.loc[idx])/(counts-1).replace(0,np.nan)*100
    percentile=percentile.where(counts.ne(1),50).where(eligible)
    signals=classify(percentile,threshold,sell_threshold)
    robust=np.isin(signals,['Buy','Strong Buy']).mean()*100
    st.markdown('**3. Understand your results**')
    st.write('The FORGE Robustness Score is the percentage of all tested combinations in which the company receives a Buy or Strong Buy signal. For example, qualifying in 800 of 1,000 combinations gives a score of 80%. Scenarios with insufficient data count as nonqualifying.')
    a,b,c,e=st.columns(4); a.metric('FORGE Robustness Score',f'{robust:.1f}%'); b.metric(f'Top {top} frequency',f'{qualified.mean()*100:.1f}%'); c.metric('Median eligible rank',f'{row.median():.1f}' if eligible.any() else 'N/A'); e.metric('Eligible scenarios',f'{eligible.mean()*100:.1f}%')
    st.write(f'{ticker} receives a Buy or Strong Buy signal in {robust:.1f}% of all sampled weight combinations at the sidebar Buy threshold of {threshold}. Ineligible scenarios count as failures. This measures sensitivity to preferences, not probability of future returns.')
    st.caption('Top rank frequency measures how often the company reaches your chosen rank cutoff. Median eligible rank is its typical rank when enough data exist. Eligible scenarios measures how often sufficient financial data are available.')
    breakdown=pd.Series(signals).value_counts().reindex(list(SIGNAL_COLORS),fill_value=0).rename_axis('Signal').reset_index(name='Combinations')
    breakdown['Frequency (%)']=breakdown['Combinations']/n*100
    st.plotly_chart(px.bar(breakdown,x='Signal',y='Frequency (%)',color='Signal',color_discrete_map=SIGNAL_COLORS,text_auto='.1f',title='Investment signal frequency across all combinations').update_layout(showlegend=False).update_yaxes(range=[0,100]),theme=None,use_container_width=True)
    st.caption(f'Buy cutoff: {threshold}; Sell cutoff: {sell_threshold}. Strong Buy and Strong Sell use the same rules as the main screener. Missing scenarios remain visible and count against robustness.')
    if eligible.any():
        st.plotly_chart(px.histogram(pd.DataFrame({'Rank':row.dropna()}),x='Rank',nbins=20,title='Distribution of eligible ranks').update_xaxes(range=[0,len(d)+1]),theme=None,use_container_width=True)
        st.caption('A narrow distribution indicates a more stable rank; a wide distribution indicates sensitivity to weighting choices.')
    st.subheader('Investment Signal Drivers')
    st.write('Explore the exact factor weights that produced each investment signal for the selected company. These are the same simulated combinations used to calculate its Robustness Score.')
    combinations=pd.DataFrame(w*100,columns=list(scores.columns))
    factors=list(scores.columns)
    combinations.insert(0,'Combination',np.arange(1,n+1))
    combinations['Rank']=row.to_numpy()
    combinations['Percentile']=percentile.to_numpy()
    a_scores=scores.loc[idx].to_numpy(float)
    valid=np.isfinite(a_scores)
    denom=w@valid.astype(float)
    combinations['Score']=np.divide(w@np.where(valid,a_scores,0),denom,out=np.full(n,np.nan),where=(denom>0)&(denom>=.8*w.sum(axis=1)))
    combinations['Signal']=signals
    present=[label for label in SIGNAL_COLORS if label in set(signals)]
    st.markdown('**Average factor weights by signal**')
    st.write('Compare the average allocation to each factor among combinations producing different signals. The number of combinations in each group is shown in the legend.')
    defaults=[x for x in ['Strong Buy','Buy','Sell','Strong Sell'] if x in present] or present
    chosen=st.multiselect('Signals to compare',present,default=defaults,key='conv_driver_signals')
    if chosen:
        means=combinations[combinations.Signal.isin(chosen)].groupby('Signal')[factors].mean().reset_index().melt(id_vars='Signal',var_name='Factor',value_name='Average weight (%)')
        means['Signal group']=means.Signal.map(lambda x:f'{x} (n={(combinations.Signal==x).sum()})')
        colors={f'{x} (n={(combinations.Signal==x).sum()})':SIGNAL_COLORS[x] for x in chosen}
        st.plotly_chart(px.bar(means,x='Factor',y='Average weight (%)',color='Signal group',barmode='group',color_discrete_map=colors,category_orders={'Factor':factors,'Signal group':list(colors)},title='Average factor allocation by investment signal').update_layout(legend_title_text='Signal and sample size'),theme=None,use_container_width=True)
    else: st.info('Select at least one signal to compare.')
    positive=combinations.Signal.isin(['Strong Buy','Buy']); negative=combinations.Signal.isin(['Sell','Strong Sell'])
    if positive.any() and negative.any():
        pos=combinations.loc[positive,factors].mean(); neg=combinations.loc[negative,factors].mean(); diff=pos-neg
        hi=diff.idxmax(); lo=diff.idxmin()
        st.write(f'**What drives {ticker}’s signals?** Among the sampled combinations, {hi} has the largest increase in average weight for Buy/Strong Buy versus Sell/Strong Sell ({pos[hi]:.1f}% versus {neg[hi]:.1f}%). {lo} has the largest decrease ({pos[lo]:.1f}% versus {neg[lo]:.1f}%). This compares {positive.sum():,} positive and {negative.sum():,} negative combinations.')
    elif positive.any():
        pos=combinations.loc[positive,factors].mean(); hi=pos.idxmax()
        st.write(f'Among {positive.sum():,} Buy or Strong Buy combinations, {hi} has the highest average weight ({pos[hi]:.1f}%). No Sell or Strong Sell combinations were observed, so a positive-versus-negative comparison is unavailable.')
    else: st.info('No Buy or Strong Buy combinations were observed under these settings. Try a different variation level or company to explore positive signals.')
    st.caption('These are descriptive associations, not independent causal effects. Factor weights sum to 100%, so increasing one changes the allocation to others.')
    st.markdown('**Factor weight versus ranking**')
    factor=st.selectbox('Factor to investigate',factors,key='conv_driver_factor')
    plotted=combinations.dropna(subset=['Rank'])
    if not plotted.empty:
        fig=px.scatter(plotted,x=factor,y='Rank',color='Signal',color_discrete_map=SIGNAL_COLORS,category_orders={'Signal':list(SIGNAL_COLORS)},hover_data=['Combination','Score','Percentile'],labels={factor:f'{factor} weight (%)'},title=f'{factor} weight versus company rank')
        fig.update_yaxes(autorange='reversed'); fig.update_traces(marker={'size':6,'opacity':.65})
        st.plotly_chart(fig,theme=None,use_container_width=True)
        st.caption('Each dot is one eligible combination. Rank 1 is best and appears at the top. Other factor weights also vary across dots.')
    else: st.info('No eligible rankings to plot.')
    st.markdown('**Weight Combination Explorer**')
    st.write('Filter by investment signal to inspect the exact allocations, resulting score, percentile and rank. Click a column heading to sort the table.')
    selected=st.multiselect('Filter combinations by signal',present,default=[x for x in ['Strong Buy','Buy'] if x in present] or present,key='conv_explorer_signals')
    filtered=combinations[combinations.Signal.isin(selected)].sort_values(['Rank','Score'],ascending=[True,False])
    display=filtered[['Combination','Signal','Rank','Score','Percentile']+factors].rename(columns={f:f+' (%)' for f in factors})
    st.caption(f'{len(display):,} of {n:,} tested combinations shown. Weights are displayed as percentages; rounding may affect displayed totals.')
    st.dataframe(display.round(2),hide_index=True,use_container_width=True)
    st.download_button('Download selected weight combinations',display.to_csv(index=False),f'{ticker}_weight_combinations.csv',key='conv_driver_download')
    summary=pd.DataFrame({'Ticker':d.Ticker,'Company':d.Company,'Top cutoff frequency (%)':rr.le(top).mean(axis=1)*100,'Median eligible rank':rr.median(axis=1),'Eligible scenarios (%)':rr.notna().mean(axis=1)*100})
    all_pct=avg.rsub(counts,axis=1).div((counts-1).replace(0,np.nan),axis=1)*100
    all_pct=all_pct.mask(rr.notna() & (counts==1),50)
    all_signals=classify(all_pct,threshold,sell_threshold)
    for label in SIGNAL_COLORS:
        summary[label+' frequency (%)']=(all_signals==label).mean(axis=1)*100
    summary['FORGE Robustness Score (%)']=summary['Buy frequency (%)']+summary['Strong Buy frequency (%)']
    st.subheader('Compare ranking stability'); st.dataframe(summary[summary.Ticker.isin(scope.Ticker)].sort_values('Top cutoff frequency (%)',ascending=False),hide_index=True,use_container_width=True)
    st.download_button('Download robustness results',summary.to_csv(index=False),'forge_robustness.csv')
    with st.expander('Method and limitations'):
        st.write('The lab generates random factor weights around the Balanced strategy using Dirichlet sampling. Every combination adds to 100%, and a fixed random seed makes the experiment repeatable. Higher variation allows weights to move further from Balanced.')
        st.write('A factor needs at least 60% of its metrics available. A company needs available factor scores representing at least 80% of the tested weight allocation to receive a ranking. Missing scenarios count against the Robustness Score.')
        st.write('Results depend on the chosen variation, qualification threshold and current financial data. The lab does not test future returns or estimate the probability of investment success.')


def factor_observations(prepared, metric, direction, start, end, horizon, frequency):
    p,b,f,signals=prepared; dates=p.index; records=[]
    months={'Quarterly':3,'Semi-annually':6,'Annually':12}[frequency]
    candidates=dates[(dates>=pd.Timestamp(start))&(dates<=pd.Timestamp(end))]
    periods=pd.Series(candidates,index=candidates).groupby([(candidates.year),((candidates.month-1)//months)]).first()
    for day in periods:
        pos=dates.get_loc(day); finish=pos+horizon
        if pos==0 or finish>=len(dates) or dates[finish]>pd.Timestamp(end): continue
        signal=dates[pos-1]
        if metric in signals: x=signals[metric].loc[signal]
        else: x=f[f['Available Date'].le(signal)&f['Fiscal Date'].ge(signal-pd.Timedelta(days=550))].drop_duplicates('Ticker',keep='last').set_index('Ticker')[metric]
        x=x.reindex(p.columns).replace([np.inf,-np.inf],np.nan).dropna(); x=x[p.loc[signal,x.index].notna() & p.loc[day,x.index].notna()]
        if len(x)<25: continue
        # Keep tied factor values together; omit dates without five distinct groups.
        q=pd.qcut(x*direction,5,labels=False,duplicates='drop')
        if q.nunique()!=5: continue
        ret=p.iloc[finish].reindex(x.index)/p.loc[day,x.index]-1
        for t in x.index:
            records.append({'Date':day,'Signal date':signal,'End date':dates[finish],'Ticker':t,'Factor value':x[t],'Quintile':int(q[t])+1,'Forward return (%)':ret[t]*100})
    return pd.DataFrame(records)


def effectiveness(prepared):
    import backtest as bt
    st.subheader('Which factors have historically separated winners from losers?')
    st.write('Choose a factor. At each review, split eligible stocks into five groups from least to most desirable, then measure their subsequent returns. This is a historical association study, not a trading simulation.')
    directions={m:v for group in bt.GROUPS.values() for m,v in group.items()}
    a,b,c=st.columns(3); metric=a.selectbox('Historical factor',list(directions),key='eff_metric'); horizon=b.selectbox('Forward return period',[63,126,252],format_func=lambda x:f'{x//21} months (~{x} trading days)'); frequency=c.selectbox('Review frequency',['Quarterly','Semi-annually','Annually'])
    p=prepared[0]; a,b=st.columns(2); start=a.date_input('Study start',max(p.index[0],pd.Timestamp('2023-01-01')).date(),min_value=p.index[0].date(),max_value=p.index[-1].date(),key='eff_start'); end=b.date_input('Study end',p.index[-1].date(),min_value=p.index[0].date(),max_value=p.index[-1].date(),key='eff_end')
    if start>=end: st.warning('Choose an end date after the start.'); return
    if st.button('Run factor study',type='primary'):
        with st.spinner('Testing historical factor groups...'):
            st.session_state['eff_result']=(metric,horizon,frequency,start,end,factor_observations(prepared,metric,directions[metric],start,end,horizon,frequency))
    result=st.session_state.get('eff_result')
    if not result: return
    m,h,fr,s,e,obs=result; st.caption(f'Last completed study: {m} | {h} trading days | {fr} | {s} to {e}. Run again after changing settings.')
    if obs.empty: st.warning('No completed review dates with five eligible groups. Try a longer period or another factor.'); return
    valid=obs.dropna(subset=['Forward return (%)']); means=valid.groupby(['Date','Quintile'])['Forward return (%)'].mean().unstack().reindex(columns=range(1,6)).dropna()
    if means.empty: st.warning('No review dates have usable returns in all five groups.'); return
    avg=means.mean(); spread=means[5]-means[1]; a,b,c=st.columns(3); a.metric('Most desirable group',f'{avg[5]:.2f}%'); b.metric('Q5 minus Q1',f'{spread.mean():+.2f} pp'); c.metric('Reviews with Q5 ahead',f'{(spread>0).mean()*100:.1f}%')
    chart=pd.DataFrame({'Group':['Q1 · Least desirable','Q2','Q3','Q4','Q5 · Most desirable'],'Mean forward return (%)':avg.values})
    st.plotly_chart(px.bar(chart,x='Group',y='Mean forward return (%)',color='Group',color_discrete_sequence=['#A95F56','#B58D78','#8C9CA1','#73A5A5','#397D8C'],title='Average subsequent return by factor group').update_layout(showlegend=False),theme=None,use_container_width=True)
    st.write(f'The most desirable {m} group returned {spread.mean():+.2f} percentage points relative to the least desirable group on average across {len(means)} completed reviews. This is descriptive evidence, not proof of predictive power.')
    st.plotly_chart(px.bar(spread.rename('Q5 minus Q1 (pp)').reset_index(),x='Date',y='Q5 minus Q1 (pp)',title='Did the factor work consistently across review dates?'),theme=None,use_container_width=True)
    st.caption(f'{len(obs):,} stock-review observations; {obs["Forward return (%)"].isna().sum():,} missing endpoint returns excluded. Only dates with returns in all five groups contribute to averages. Each review receives equal weight.')
    st.download_button('Download factor observations',obs.to_csv(index=False),'forge_factor_study.csv')
    with st.expander('Method and limitations'):
        st.write('Uses USD stocks in the current research universe, prior trading-day signals, assumed financial availability dates and adjusted close returns from review day to the specified future trading day. Lower-is-better factors are reversed before grouping. Ties remain together; dates without five groups are skipped. Missing future quotes are excluded, which can bias results. Overlapping return windows are not independent; no significance or causal claims are made. Survivorship bias, restatements and multiple testing remain limitations. No transaction costs are applied because these are group return observations, not a portfolio strategy.')
