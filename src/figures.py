"""Engineering plots for the packaged samples."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.font_manager import FontProperties,fontManager
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path
import numpy as np,csv
from twin import ROOT,OUT
DST=ROOT/'fea'
font=next((p.name for n in ['Noto Sans CJK SC','Noto Sans CJK JP','Microsoft YaHei','PingFang SC','SimHei'] for p in fontManager.ttflist if p.name==n),'DejaVu Sans')
plt.rcParams.update({'font.family':font,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#506376','axes.edgecolor':'#b2c3cd','xtick.color':'#506376','ytick.color':'#506376','text.color':'#112b40','font.size':10})
cm=LinearSegmentedColormap.from_list('load',['#182f54','#2368a0','#19a79d','#90d393','#ffda71','#fc8145','#ae3f39'])
fig,axs=plt.subplots(2,2,figsize=(12,6.1),gridspec_kw={'height_ratios':[1,.88]},layout='constrained')
for ax,tag,title in zip(axs[0],('base','light'),('基准指体   /   8 mm','轻量指体   /   6 mm')):
    a=np.load(DST/(tag+'.npz')); xyz=a['xyz'][a['cells']];vm=a['vm']
    # True front layer, mapped with the free end to the right.
    keep=np.isclose(xyz[:,0,1],xyz[:,0,1].min())&(a['mat']==0)
    p=xyz[keep][:,[0,1,5,4]][:,:,[2,0]]*[-1,1]
    art=PolyCollection(p,array=vm[keep],cmap=cm,linewidths=.10,edgecolors=(1,1,1,.1),clim=(0,.7))
    ax.add_collection(art);ax.set_aspect('equal');ax.set(xlim=(-.1,52.1),ylim=(-5,5),yticks=[],xlabel='距固定端的距离   /   mm')
    ax.set_title(title+'      %.3f MPa'%vm.max(),loc='left',fontsize=13,fontweight='bold',pad=14)
    fig.colorbar(art,ax=ax,orientation='horizontal',shrink=.97,pad=.08,aspect=42,label='铝指体表层单元中心 von Mises 应力   /   MPa')
for ax,tag,title in zip(axs[1],('flat','R45'),('平面接触','圆柱面接触   /   R45 mm')):
    a=np.loadtxt(DST/('base_'+tag+'.csv'),delimiter=',',skiprows=1)
    grid=a[:,-1].reshape(19,29)
    art=ax.imshow(grid,origin='lower',cmap=cm,extent=(-14.5,14.5,-9.5,9.5),aspect='equal',interpolation='nearest',vmin=0)
    ax.set_title(title,fontsize=12,loc='left',fontweight='bold')
    ax.set(xlabel='指腹高度方向   /   mm',ylabel='宽度方向   /   mm')
    fig.colorbar(art,ax=ax,shrink=.91,label='节点压力   /   kPa')
fig.savefig(DST/'summary.png',dpi=160);plt.close(fig)
fig,axs=plt.subplots(3,2,figsize=(11.5,7.6),layout='constrained')
for i,(name,title) in enumerate([('five_aligned','DexHand021   ·   原生触觉'),('twin','P2   ·   双指力反馈'),('slip','300 g   ·   目标 2.50 N'),('rescue','300 g   ·   目标 4.41 N'),('five_demo','官方轨迹   ·   30 g'),('five_article','文章近似工况   ·   200 g')]):
    ax=axs.flat[i];b=ax.twinx()
    a=np.loadtxt(OUT/(name+'.csv'),skiprows=1,delimiter=',');hand=name.startswith('five')
    t=a[:,0];ax.plot(t,a[:,5 if hand else 1],lw=2,color='#13898c',label='拇指或左指')
    ax.plot(t,a[:,6 if hand else 2],lw=1.3,ls='--',color='#d27332',label='食指或右指')
    b.plot(t,a[:,9 if hand else 3],lw=1.3,color='#425dba',label='方盒竖直位移')
    ax.grid(axis='y',color='#e3eaee');ax.set(xlim=(0,t[-1]),ylabel='法向力 / N',xlabel='时间 / s');b.set_ylabel('位移 / mm',color='#425dba')
    if i<4:b.set_ylim(-3,48);ax.set_ylim(-.1,5.5)
    ax.set_title(title,loc='left',fontsize=11,fontweight='bold')
fig.suptitle('夹持力与方盒位移     绿色实线为拇指或左指，橙色虚线为食指或右指，蓝线为位移',fontsize=13)
fig.savefig(OUT/'traces.png',dpi=160)
