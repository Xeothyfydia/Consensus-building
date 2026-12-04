"""Teacher judgments for news-claim questions with 2+ in-window claims.
Written from the claims alone (no outcomes, no crowd prices). Claim ids follow the
order of each question's claims in news_notes.jsonl."""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from runtime import parse

def A(shift, ev, cp, why):
    j = 'crowd_too_low' if shift > 0 else 'crowd_too_high' if shift < 0 else 'no_change'
    return dict(judgment=j, evidence=ev, counterpoint=cp, rationale=why, log_odds_shift=shift)

LABELS = {
 'kalshi:KXCBDECISIONCANADA-26APR-H0': A(0, [2], [1], 'Claim 2 says the Bank of Canada was expected to hold and to look through the oil shock, but claim 1 shows inflation rising to 2.4%, which adds some hike risk. The two roughly offset, so the crowd forecast stands.'),
 'kalshi:KXCBDECISIONCANADA-26MAR-H0': A(0.1, [1, 2], [], 'A preview called a hold highly likely and a Reuters poll found all 33 economists expecting the rate to stay at 2.25%. Unanimous expectations published after the snapshot support a slightly higher probability of no change.'),
 'kalshi:KXCBDECISIONKOREA-26AUG26-H25': A(0.1, [1], [2], 'The senior deputy governor said further hikes were highly possible absent a shock, a direct signal for the August meeting. The survey in claim 2 names inflation as a key variable but gives no clear call, so the shift stays small.'),
 'kalshi:KXAAAGASM-26AUG31-4.10': A(-0.1, [1, 2], [], 'AAA put the national average at $4.06 and then $4.07 in mid-August, below the $4.10 threshold, after dipping to $4.00. With crude around $70, prices sitting under the line make a month-end reading above $4.10 slightly less likely.'),
 'kalshi:KXARMOMINF-26NOV12-T2.0': A(0, [1, 2], [], 'Private consultancies estimated October inflation at 1.8% to 2.1%, and the highest single estimate was 2.1%. The range straddles the 2.0% threshold, so the claims do not justify moving the crowd.'),
 'kalshi:KXCBDECISIONAUSTRALIA-26SEP28-H25': A(0.1, [1, 2], [], 'Two major bank economics teams, CBA and Westpac, switched to forecasting a 25 basis point hike at the September meeting a week before it. This new consensus shift supports a higher hike probability.'),
 'polymarket:0x502a94e5c525766d5ee7f16c6568131ba1b2cbadb69c703af05a6ef00336ed64': A(0.1, [1, 2], [], 'The July 2 VTsIOM figures put every rival party between about 6% and 12%: Communists 10.7%, LDPR 9.4%, New People about 12%. No challenger is close enough to threaten United Russia, so the claims slightly support it finishing first.'),
 'polymarket:0x94ffc785f73c9d70c0c9550b2412842d025d20d02f9e9e20a18cc4598944cbc5': A(0.1, [1, 2], [], 'The July 2 VTsIOM figures put every rival party between about 6% and 12%: Communists 10.7%, LDPR 9.4%, New People about 12%. No challenger is close enough to threaten United Russia, so the claims slightly support it finishing first.'),
 'polymarket:0x8c48f3acf4177b5ceb012a8a2dc7a9c219eeae4a032d6ddcbc3c2ffab907439a': A(-0.1, [1], [2], 'VTsIOM had LDPR at 9.4% in early July, behind the Communists at 10.7% and New People at about 12%. A party polling third among the challengers is very unlikely to win the most seats.'),
 'polymarket:0xc9615bb82d6535d630ff98e8094060bc767d8b9446516e98f84d2001a35e50e7': A(-0.1, [2], [1], 'VTsIOM had New People at about 12%, the highest of the challengers but far from a level that could win the most seats. The claims give no sign of a surge large enough to change that.'),
 'polymarket:0x6c3f1009a0c91ba9f7aae44aeadf86863b0d433b60f7a090fd00c945019aa32f': A(-0.1, [1, 2], [], 'AFP said the diplomatic push from the Alaska summit had fizzled and fighting had escalated, and Lavrov said Russia would not accept an immediate ceasefire without a long-term settlement. Both point away from a ceasefire agreement by October 31.'),
}

if __name__ == '__main__':
    notes = {r['event_key']: r for r in map(json.loads, open(HERE / 'news_notes.jsonl'))}
    with open(HERE / 'news_labels.jsonl', 'w') as f:
        for k, a in LABELS.items():
            claims = notes[k]['claims']
            assert len(claims) >= 2
            parse(json.dumps(a), {'evidence': claims}, legacy=True)
            f.write(json.dumps(dict(event_key=k, answer=a)) + '\n')
    print(len(LABELS), 'labels valid')
