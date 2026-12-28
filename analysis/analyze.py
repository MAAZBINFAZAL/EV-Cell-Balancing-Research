"""Recompute the report metrics and a paired leave-one-scenario-out sensitivity check."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

root = Path(__file__).resolve().parents[1]
data = root/'data'
figs = root/'figures'
figs.mkdir(exist_ok=True)
with (data/'cases.csv').open() as f:
    rows = list(csv.DictReader(f))
with (data/'reference.csv').open() as f:
    ref = list(csv.DictReader(f))
ids = [r['id'] for r in ref]
labels = [r['condition'] for r in rows[:13]]
assert len(set(ids)) == 15 and len(rows) == 195 and ids[0]=='NB'
assert [(r['id'], int(r['scenario']), r['condition']) for r in rows] == [
    (c,j+1,name) for c in ids for j,name in enumerate(labels)]
energy, spread, switches = (np.array([float(r[k]) for r in rows]).reshape(15,13)
                            for k in ['energy_Wh','spread_pp','pair_changes'])
assert (energy>0).all() and (spread>=0).all() and (switches>=0).all()
assert not switches[0].any() and np.all(switches == np.floor(switches))
gain = 100*(energy/energy[0]-1)
primary = [0,1,2,3,4,5,6,7,12]
stats = np.column_stack([gain[:,primary].mean(1), gain.mean(1), gain[:,8:12].min(1),
                         spread.mean(1),switches.mean(1)])
expected = np.array([list(map(float,list(r.values())[1:])) for r in ref])
# Table 14 rounds pair counts to at most one decimal for large values.
# Appendix B rounds energy to 0.00001 Wh and SOC spread to 0.0001 pp.
errors = abs(stats-expected)
print('Largest absolute deviations from Table 14:',errors.max(0))
assert np.all(errors <= [0.0001,0.0001,0.0001,0.00006,0.051])
def save(name, header, records):
    with (data/name).open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(records)
save('summary.csv',ref[0].keys(),([c]+[round(v,7) for v in row] for c,row in zip(ids,stats)))
bs,dc = map(ids.index,['BS','DC'])
def contrast(mask):
    gap = (gain[bs,mask]-gain[dc,mask]).mean()
    reduction = 100*(1-switches[dc,mask].sum()/switches[bs,mask].sum())
    return [round(gap,7),round(reduction,7)]
loo = np.array([contrast(np.arange(13)!=i) for i in range(13)])
print('All, low and high:',contrast(slice(None)),loo.min(0),loo.max(0))
save('sensitivity.csv',['omitted','BS_minus_DC_gain_pp','pair_reduction_pct'],
     [['None']+contrast(slice(None))]+[[k]+list(v) for k,v in zip(labels,loo)])
print('DC fewer changes:',sum(switches[dc]<switches[bs]),'of 13')
ink,teal,blue,gray='#142e47','#00796c','#395ab0','#53697c'
plt.rcParams.update({'text.color':ink,'axes.labelcolor':ink,'xtick.color':gray,
                     'ytick.color':ink,'font.size':11,'axes.spines.top':False,
                     'axes.spines.bottom':False,'axes.spines.left':False,
                     'axes.spines.right':False})
def layout(title,subtitle,height,left):
    fig,ax=plt.subplots(figsize=(11,height))
    fig.subplots_adjust(left=left,right=.93,bottom=.12,top=.82)
    fig.text(.035,.93,title,weight='bold',fontsize=18)
    fig.text(.035,.87,subtitle,fontsize=11,color=gray)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dae4eb',linewidth=.8)
    ax.tick_params(length=0,pad=7)
    return fig,ax

fig,ax=layout('Energy gain across 13 operating conditions',
              'Each bar averages the percent gain over the unbalanced pack in the same scenario.',7,.32)
names=['No balancing','Pair retention','Fixed threshold','On/off hysteresis','Charge reserve',
       'Max-min SOC','SOC spread','Beam search','Dwell constrained','Expanded beam','High penalty',
       'QP tracking','QP max-min','QP spread','QP reserve']
order=np.argsort(stats[:,1])[1:]
for y,i in enumerate(order):
    color=teal if i==dc else blue if i==bs else '#9aafc1'
    ax.barh(y,stats[i,1],color=color,height=.65)
    ax.text(stats[i,1]+.05,y,f'{stats[i,1]:.3f}%',va='center',fontsize=10,weight='bold')
ax.set_yticks(range(len(order)),[names[i]+'  /  '+ids[i] for i in order])
ax.set_xlim(0,4.45)
ax.set_ylim(-.6,13.6)
ax.set_xlabel('Mean delivered-energy gain (%)',labelpad=10)
fig.savefig(figs/'energy.png',dpi=160)
plt.close(fig)

fig,ax=layout('Dwell control reduces pair changes in every scenario',
              'Counts include transitions to and from OFF. Each line connects two runs under the same load.',7,.25)
y=np.arange(13)
ax.hlines(y,switches[dc],switches[bs],color='#a8bdc8',lw=2)
for i,color,label,sign in [(dc,teal,'Dwell constrained',-1),(bs,blue,'Beam search',1)]:
    ax.scatter(switches[i],y,s=58,color=color,label=label,zorder=3)
    for j,x in enumerate(switches[i]):
        ax.text(x+sign*13,j,str(int(x)),ha='left' if sign==1 else 'right',va='center',fontsize=10,color=color)
ax.set_yticks(y,labels)
ax.set_ylim(12.6,-.6)
ax.set_xlim(-20,790)
ax.legend(loc='upper right',frameon=False)
ax.set_xlabel('Donor–receiver pair changes per run',labelpad=10)
fig.savefig(figs/'pairs.png',dpi=160)
plt.close(fig)

fig,ax=layout('Does one scenario drive the result?',
              'Each dot shows the reduction after omitting the named scenario. The dashed line uses all 13.',7,.25)
full=contrast(slice(None))[1]
ax.axvline(full,ls='--',lw=1.5,color=blue)
ax.hlines(y,full,loo[:,1],color='#a8bdc8',lw=2)
ax.scatter(loo[:,1],y,s=65,color=teal,zorder=3)
for j,x in enumerate(loo[:,1]):
    ax.text(x+(.32 if x>=full else -.32),j,f'{x:.2f}%',va='center',ha='left' if x>=full else 'right',fontsize=10)
ax.set_yticks(y,labels)
ax.set_ylim(12.6,-.6)
ax.set_xlim(43,61)
ax.xaxis.set_major_locator(MultipleLocator(2))
ax.set_xlabel('Reduction in total pair changes relative to beam search (%)',labelpad=10)
fig.savefig(figs/'sensitivity.png',dpi=160)
