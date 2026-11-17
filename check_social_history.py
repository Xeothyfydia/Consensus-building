"""Archive-check public social leads without admitting live posts to the corpus."""
import concurrent.futures
import json
import urllib.parse

import reconstruct_history as history

DATA=history.ROOT/'data/social_reconstruction'


def post_kind(url):
    p=urllib.parse.urlsplit(url)
    host=p.hostname or ''
    if (host=='linkedin.com' or host.endswith('.linkedin.com')) and p.path.startswith(('/posts/','/pulse/')):
        return 'linkedin_post_or_authored_article'
    if host in ('x.com','twitter.com','www.twitter.com') and '/status/' in p.path:
        return 'x_post'
    if (host=='bsky.app' or host.endswith('.bsky.app')) and '/post/' in p.path:
        return 'bluesky_post'
    if (host=='reddit.com' or host.endswith('.reddit.com')) and '/comments/' in p.path:
        return 'reddit_discussion_unverified_author_expertise'
    return None


def main():
    discoveries=json.loads((DATA/'discovery.json').read_text())
    candidates=[]
    rejected=[]
    seen=set()
    for group in discoveries:
        for lead in group.get('candidates',[]):
            url=history.canonical(lead['url'])
            key=(group['event_id'],url)
            if key in seen:
                continue
            seen.add(key)
            kind=post_kind(url)
            row={'event_id':group['event_id'],'original_url':url,'title':lead['title'],
                 'forecast_cutoff_utc':group['forecast_cutoff_utc'],
                 'discovery_origin':'live_social_search_not_evidence',
                 'platform_content_type':kind,'author_expertise_verified':False,
                 'is_independent_forecast_verified':False}
            if kind:
                candidates.append(row)
            else:
                rejected.append(dict(row,status='excluded_profile_hub_or_non_social_post'))
    history.write(DATA/'source_candidates.json',candidates)
    history.write(DATA/'excluded_discovery.json',rejected)
    path=DATA/'archive_records.json'
    old=json.loads(path.read_text()) if path.exists() else []
    indexed={(r['event_id'],r['original_url']):r for r in old}
    pending=[c for c in candidates if (c['event_id'],c['original_url']) not in indexed]
    # Global request pacing in history.request prevents a four-worker burst.
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for record in pool.map(history.lookup,pending):
            indexed[(record['event_id'],record['original_url'])]=record
            history.write(path,list(indexed.values()))
            print(record['event_id'],record['status'],flush=True)
    records=list(indexed.values())
    review_path=DATA/'reviews.json'
    reviews=json.loads(review_path.read_text()) if review_path.exists() else []
    events=json.loads((history.DATA/'events.json').read_text())
    coverage=[]
    for event in events:
        group=[r for r in records if r['event_id']==event['id']]
        reviewed=[r for r in reviews if r['event_id']==event['id']]
        coverage.append({'event_id':event['id'],'question':event['question'],
          'forecast_cutoff_utc':event['forecast_cutoff_utc'],'candidate_posts':len(group),
          'pre_cutoff_indexed':sum('capture_timestamp' in r for r in group),
          'archived_payloads_retrieved':sum('payload_sha256' in r for r in group),
          'approved_analyst_forecasts':sum(r['review_status']=='approved_archived_forecast_with_published_rationale' for r in reviewed),
          'approved_polling_sources':sum(r['review_status']=='approved_archived_poll_data_not_probability' for r in reviewed),
          'ready':False})
    history.write(DATA/'coverage.json',coverage)
    print('Checked',len(records),'social post/article leads; no automatic model admission.')


if __name__=='__main__':
    main()
