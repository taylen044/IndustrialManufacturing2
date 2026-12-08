import numpy as np
import pandas as pd
from pathlib import Path
ROOT=Path(__file__).parent
GROUPS={'Profitability':{'GPA':1,'ROA':1,'ROE':1,'Gross Margin':1,'EBIT Margin':1},'Earnings Quality':{'STA':-1,'SNOA':-1,'Cash Conversion':1,'FCF/Assets':1},'Growth':{'Revenue Growth':1,'Net Income Growth':1,'FCF Growth':1},'Financial Health':{'Debt/Equity':-1,'Net Debt/EBITDA':-1},'Momentum':{'3M Return':1,'6M Return':1,'12M Return':1},'Risk':{'Volatility':-1,'Sharpe Ratio':1}}
PRESETS=dict(zip(['Balanced','Quality','Growth','Momentum','Low Risk','Fundamental'],[[25,20,15,15,15,10],[40,35,5,15,0,5],[20,10,45,10,10,5],[0,0,0,0,100,0],[15,10,0,35,0,40],[30,25,20,25,0,0]]))
def prepare():
 p=pd.read_csv(ROOT/'historical_prices.csv',usecols=['Date','Ticker','Adj Close'],parse_dates=['Date']); u=pd.read_csv(ROOT/'universe_scored.csv',usecols=['Ticker','Currency']); p=p[p.Ticker.isin(u.loc[u.Currency.eq('USD'),'Ticker']) & ~p.Ticker.isin(['EXPE','COST'])]; p=p.pivot_table(index='Date',columns='Ticker',values='Adj Close').sort_index(); b=pd.read_csv(ROOT/'benchmark_prices.csv',parse_dates=['Date']).pivot_table(index='Date',columns='Ticker',values='Adj Close').sort_index(); p=p.reindex(b.index).where(lambda x:x>0); f=pd.read_csv(ROOT/'historical_factors.csv',parse_dates=['Fiscal Date','Available Date']).sort_values('Available Date'); r=p.pct_change(fill_method=None); vol=r.rolling(252,min_periods=252).std()*np.sqrt(252); signals={f'{m}M Return':p/p.shift(n)-1 for m,n in [(3,63),(6,126),(12,252)]}; signals.update({'Volatility':vol,'Sharpe Ratio':(r.rolling(252).mean()*252-.03)/vol.replace(0,np.nan)}); return p,b,f,signals

def rank(date,prepared,weights,metric_weights):
 p,b,f,signals=prepared; x=f[f['Available Date'].le(date)&f['Fiscal Date'].ge(date-pd.Timedelta(days=550))].drop_duplicates('Ticker',keep='last').set_index('Ticker').reindex(p.columns); 
 for k,v in signals.items(): x[k]=v.loc[date]
 x=x.replace([np.inf,-np.inf],np.nan).loc[p.loc[date].notna()]; scores={}
 for g,ms in GROUPS.items():
  w=pd.Series({m:metric_weights.get(m,1) for m in ms},dtype=float); w=w[w>0]
  if w.empty: continue
  a=pd.DataFrame({m:x[m].rank(pct=True,ascending=ms[m]>0)*100 for m in w.index}); den=a.notna().mul(w).sum(axis=1); scores[g]=(a.fillna(0).mul(w).sum(axis=1)/den.replace(0,np.nan)).where(den>=.6*w.sum())
 a=pd.DataFrame(scores,index=x.index); w=pd.Series(weights,dtype=float).reindex(a.columns).fillna(0); total=sum(weights.values()); den=a.notna().mul(w).sum(axis=1); return (a.fillna(0).mul(w).sum(axis=1)/den.replace(0,np.nan)).where(den>=.8*total).dropna().sort_values(ascending=False,kind='stable')

def run(prepared,start,end,capital,top_n,frequency,cost,weights,metric_weights=None):
 p,b,_,_=prepared; dates=p.index[(p.index>=pd.Timestamp(start))&(p.index<=pd.Timestamp(end))]; metric_weights=metric_weights or {}; marks=p.ffill(); cash=float(capital); units=pd.Series(dtype=float); rows=[]; trades=[]; skipped=[]; last=None
 if len(dates)<2 or sum(weights.values())<=0: raise ValueError('Choose a valid period and positive factor weights.')
 for day in dates:
  quote=p.loc[day]; mark=marks.loc[day]; old=units*mark.reindex(units.index); value=cash+old.sum(); period=(day.year, (day.month-1)//{'Monthly':1,'Quarterly':3,'Semi-annually':6,'Annually':12}[frequency]); missing=int(quote.reindex(units.index).isna().sum())
  if period!=last:
   last=period; pos=p.index.get_loc(day)
   if pos>0:
    signal=p.index[pos-1]; selected=rank(signal,prepared,weights,metric_weights).head(top_n).index
    if len(selected)==top_n and not missing and quote.reindex(selected).notna().all():
     idx=units.index.union(selected); current=old.reindex(idx,fill_value=0); target=pd.Series(0.,index=idx); target.loc[selected]=value/top_n; fee=float((target-current).abs().sum()*cost); target.loc[selected]=(value-fee)/top_n; units=target.loc[selected]/quote.loc[selected]; cash=0.; value-=fee; trades.append({'Date':day,'Signal Date':signal,'Holdings':', '.join(selected),'Transaction Cost':fee,'Turnover':float((target-current).abs().sum()/max(value,1))})
    else: skipped.append({'Date':day,'Reason':'Insufficient eligible stocks or missing trade quote','Eligible selected':len(selected)})
  rows.append({'Date':day,'Strategy':value,'Cash':cash,'Missing Holding Prices':missing})
 h=pd.DataFrame(rows).set_index('Date'); comp=h[['Strategy']].join(b.reindex(dates));
 for k in ['SPY','XLI']: comp[k]=comp[k]/comp[k].iloc[0]*capital
 return h,comp,pd.DataFrame(trades),pd.DataFrame(skipped)

def metrics(comp,capital):
 out={}
 for k,s in comp.items():
  s=s.dropna(); r=s.pct_change().dropna(); r=pd.concat([pd.Series([s.iloc[0]/capital-1]),r],ignore_index=True); vol=r.std()*np.sqrt(252); years=(s.index[-1]-s.index[0]).days/365.25; out[k]={'Final Value ($)':s.iloc[-1],'Total Return (%)':100*(s.iloc[-1]/capital-1),'CAGR (%)':100*((s.iloc[-1]/capital)**(1/years)-1) if years else np.nan,'Volatility (%)':100*vol,'Sharpe Ratio':(r.mean()*252-.03)/vol if vol else np.nan,'Max Drawdown (%)':100*(s/s.cummax().clip(lower=capital)-1).min()}
 return pd.DataFrame(out).T
