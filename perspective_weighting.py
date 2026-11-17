"""Explicit experimental opinion weighting; facts are not votes.
No coefficients are learned from outcomes. Missing exact-target expert odds yield null.
"""
import math
from collections import defaultdict

POLICY={'verified_relevant_expert':3.0,'institutional_specialist':2.0,'unclassified_analyst':1.0,'unverified_commentator':1.0,'public_maximum_probability_share':0.2,'validated_on_heldout_events':False,'facts_are_probability_votes':False}

def opinion_weight(source):
    if source.get('source_class')=='factual_context':return 0.0
    return POLICY.get(source.get('commentator_tier'),1.0)

def weighted_probability(estimates):
    """Only audited explicit predictions of the same event can enter the pool.
    Reposts contribute at most one group mean, regardless of their volume.
    Anonymous mixed human/bot market aggregates are excluded from person weighting.
    """
    experts=defaultdict(list);public=defaultdict(list)
    for row in estimates:
        p=row.get('probability')
        if type(p) not in (int,float) or not math.isfinite(p) or not 0<=p<=1:continue
        if not all(row.get(k) is True for k in ['exact_event_match_verified','probability_quote_verified','temporal_verified','human_authorship_verified']):continue
        group=row.get('independence_group')
        if not group:continue
        if row.get('commentator_tier')=='verified_relevant_expert':experts[group].append(float(p))
        elif row.get('commentator_tier')=='unverified_commentator':public[group].append(float(p))
    # A public repost of an expert prediction is not another independent opinion.
    public={k:v for k,v in public.items() if k not in experts}
    if len(experts)<2:return {'probability':None,'reason':'Need at least two independent, audited, exact-target expert probabilities.','expert_groups':len(experts),'public_groups':len(public),'public_share':0.0,'experimental':True}
    expert_mean=sum(sum(v)/len(v) for v in experts.values())/len(experts)
    share=min(.2,len(public)/(3*len(experts)+len(public))) if public else 0.0
    public_mean=sum(sum(v)/len(v) for v in public.values())/len(public) if public else None
    return {'probability':expert_mean*(1-share)+(public_mean or 0)*share,'expert_probability':expert_mean,'public_probability':public_mean,'expert_groups':len(experts),'public_groups':len(public),'public_share':share,'experimental':True}
