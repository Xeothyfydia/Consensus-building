"""Targeted historical sources for the two least-documented cohort events."""
import concurrent.futures
import json
from pathlib import Path
import reconstruct_history as h
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data'
LEADS=[('40701','2026-08-02','https://s3.amazonaws.com/bulletins.billboard.com/country/country_update_2025_1205.pdf'),('40701','2026-08-02','https://abcnews.com/culture/story/ai-generated-country-song-topping-billboards-country-digital-127445549'),('40701','2026-08-02','https://news.ohio.edu/news/2025/07/your-new-favorite-band-may-be-ai-artists-protest-ai-generated-music-navigate-ai-music'),('40701','2026-08-02','https://www.whiskeyriff.com/2025/11/08/an-ai-generated-country-song-is-topping-a-billboard-chart-and-that-should-infuriate-us-all/'),('40701','2026-08-02','https://www.vpm.org/npr-news/2025-11-10/breaking-rust-is-a-hot-new-country-act-on-the-billboard-charts-its-powered-by-ai/'),('43494','2026-08-09','https://kpmg.com/ie/en/insights/energy-utilities-telecoms/irelands-data-centre-policy-reset.html')]
def main():
    path=DATA/'perspective_gap_acquisition.json';results=json.loads(path.read_text()) if path.exists() else []
    done={(r['event_id'],r['original_url']) for r in results}
    queue=[{'event_id':id,'original_url':url,'forecast_cutoff_utc':cutoff+'T00:00:00+00:00','discovery_origin':'targeted_remaining_coverage_gaps'} for id,cutoff,url in LEADS if (id,url) not in done]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r in pool.map(h.lookup,queue):
            results.append(r);h.write(path,results);print(r['event_id'],r['status'],r.get('review_payload_file'),flush=True)
if __name__=='__main__':main()
