"""Reusable static figures; all displays use source-observation units."""
from __future__ import annotations
from pathlib import Path
import matplotlib.pyplot as plt


def plot_cost_distributions(frame, output):
    fig,axes=plt.subplots(1,3,figsize=(13,4))
    for ax,col in zip(axes,['fee_pct','fx_margin_pct','total_cost_pct']):
        x=frame[col].dropna()
        lo,hi=x.quantile([.01,.99])
        ax.hist(x.clip(lower=lo,upper=hi),bins=30)
        ax.set_title(col); ax.set_xlabel('Percentage points')
    fig.tight_layout()
    fig.savefig(output,dpi=160)
    plt.close(fig)


def plot_k_selection(scores, selected_k, output):
    fig,axs=plt.subplots(1,2,figsize=(11,4))
    axs[0].plot(scores.k,scores.silhouette,'o-')
    axs[0].set(xlabel='k',ylabel='Silhouette score',title='Separation')
    axs[1].plot(scores.k,scores.inertia,'o-')
    axs[1].set(xlabel='k',ylabel='Within-cluster SSE',title='Elbow')
    for ax in axs:ax.axvline(selected_k,ls='--',color='gray')
    fig.tight_layout();fig.savefig(output,dpi=160);plt.close(fig)
