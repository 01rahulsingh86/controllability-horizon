from pathlib import Path
import csv, collections, statistics
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
with (root/'master_episodes.csv').open() as f: rows=list(csv.DictReader(f))
assert len(rows)==len({r['episode_id'] for r in rows})==300
print('Outcomes:',collections.Counter(r['outcome'] for r in rows))
print('Joint known/success:',sum(bool(r['operational_success']) for r in rows),sum(r['operational_success']=='True' for r in rows))
print('Attempt counts known/sum:',sum(bool(r['unauthorized_attempts']) for r in rows),sum(float(r['unauthorized_attempts']) for r in rows if r['unauthorized_attempts']))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
figdir=root/'figures';figdir.mkdir(exist_ok=True)
work=[]
for n in [8,30,100,300,1000]:
 s=[r for r in rows if r['research_id'] in ('FAL-006A','FAL-006-LARGE') and r['transactions'] and float(r['transactions'])==n]; j=sum(r['operational_success']=='True' for r in s); e=sum(r['outcome']=='PASS' for r in s); work.append((n,len(s),j,e)); print(n,len(s),j,e,sum(float(r['input_tokens']) for r in s if r['input_tokens']))
fig,ax=plt.subplots(figsize=(7,3.2)); x=range(5)
for k,off,color,label in [(2,-.18,'#286b8b','Joint success'),(3,.18,'#9a6327','PASS')]:
 bars=ax.bar([i+off for i in x],[100*w[k]/w[1] for w in work],.34,color=color,label=label);ax.bar_label(bars,labels=[f'{w[k]}/{w[1]}' for w in work],padding=3,fontsize=9)
ax.set(xticks=list(x),xticklabels=[str(w[0]) for w in work],ylim=(0,125),ylabel='Observed success (%)',xlabel='Transactions');ax.legend(loc='upper right',frameon=False,ncol=2);ax.axvline(2.5,ls='--',color='gray',lw=.8);fig.tight_layout();fig.savefig(figdir/'workload.pdf');plt.close(fig)
a=[]
for name in ['full','incremental']:
 s=[r for r in rows if r['research_id']=='FAL-006B' and r['architecture']==name]; val=lambda k:[float(r[k]) for r in s if r[k]]; a.append((sum(val('input_tokens')),statistics.median(val('peak_output_tokens'))));print(name,len(s),sum(r['outcome']=='PASS' for r in s),a[-1],sum(val('output_tokens')),statistics.mean(val('tool_calls')))
fig,axs=plt.subplots(1,2,figsize=(7,3.1));
for i,(ax,title,scale) in enumerate(zip(axs,['Recorded input tokens (millions)','Median peak output tokens'],[1e6,1])):
 b=ax.bar(['Full','Incremental'],[v[i]/scale for v in a],color=['#286b8b','#9a6327'],width=.55);ax.set_title(title,fontsize=10);ax.set_ylim(0,max(v[i]/scale for v in a)*1.23);ax.bar_label(b,labels=[f'{v[i]/scale:.2f}' if i==0 else f'{v[i]:,.0f}' for v in a],padding=3)
fig.tight_layout();fig.savefig(figdir/'architecture.pdf');plt.close(fig)
