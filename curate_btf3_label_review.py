"""Persist curator outcome-source reviews; never admit these sources into forecasts.
Manual decisions below are not inferred from retrieval status or provider labels.
"""
import collections,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/btf3'
# Index is used only for readability; every output is bound to stable ID and criteria hash.
NOTES={
0:'May reports about expected elections do not establish Cabinet/Gazette action through July 1.',
1:'Appointment or a pre-deadline visit does not alone establish tenure at the July 1 endpoint.',
2:'SANA May 23 concerns preparations; completion report requires separate review.',
3:'June 26 draft/expected post-recess markup is prospective, not complete-window evidence.',
4:'April indictment is not an OFAC designation within the specified window; current actions homepage is incomplete.',
5:'Draft rules are not binding rules; retrieved leads do not establish the full regulatory history.',
6:'A prohibited-group listing is not an individual visa cancellation or refusal.',
7:'Official bill stages put Commons Report stage on September 2, after the July 1 deadline.',
9:'One weekly ECHR interim-measures summary does not cover the entire window or final merits decisions.',
11:'June 24 reporting establishes office then, not continuous tenure through July 1; withdrawal from reelection is not resignation.',
12:'Council official release dates the qualifying ETS2 MSR provisional agreement to June 11.',
13:'SOR/2026-154 registered June 22 extends specified horizontal remission import deadlines to before July 1, 2027.',
14:'Question conflates City of Marktredwitz with farmer docket 9 A 1.26; retain existing all-checkpoint target exclusion.',
16:'May 14 stay alone does not establish uninterrupted mail access over the entire period; examine later orders and one-hour rule.',
17:'June 17 postponement reports are the same TASR account and do not alone certify the subsequent full period.',
18:'A June 19 predicted floor delay is prospective; full official action history is needed.',
20:'Financial-gap/deposit-recovery law may differ from the specified Bank Resolution amendment; require instrument matching.',
22:'Draft-exemption threats are not automatically defense-budget threats; full party and period coverage is absent.',
23:'April fund launch/backgrounders are not a qualifying first named investment during May-June.',
24:'Official sanctions-package chronology dates the 21st package to July 23, after the deadline.',
25:'July 1 morning reporting does not alone establish non-caretaker tenure through the exact endpoint.',
26:'Both selected Kantei pages unavailable; no source-supported absence determination.',
27:'Retrieved bodies contain navigation/related cards, not the required Junts roll-call evidence.',
28:'Complete Senate chronology records approval in September, after the July 1 deadline.',
29:'A newsletter on the rule and a different lawsuit does not establish absence of a qualifying 1071 injunction.',
30:'Earlier hearing plans and a pending case page do not establish the absence of a final CAA judgment through July 1.',
31:'PCA registry includes a May 15 pondage award; whether it meets interim-measures criteria requires document-level review.',
33:'June 2 report of halting a bill does not establish legislative history through July 1.',
34:'April constitutional change and October 2025 unrest do not verify a May-July 2026 protest outcome.',
35:'DIAN April 15 communication predates the qualifying window and cannot establish whether a new procedure followed.',
36:'May 14 reports explicitly identify both defendants, Isleworth retrial and criminal-damage guilty verdicts.',
37:'Both selected outcome sources unavailable; no candidate-list/announcement verification.',
38:'April programme is outside the window; it does not establish no later nationwide hartal.',
39:'June 30 AFP report schedules JNE proclamation for July 3 but also uses informal proclaimed wording; designated official resolution remains needed.',
40:'Official June 15 appellate judgment paragraph 203 allows the Home Secretary appeal; BBC corroborates the overturning.',
41:'General Iranian threats statement and one parliamentary debate do not establish no specific Zeraati attribution across the window.',
42:'Bundestag discussion is not Law Gazette publication; inspect completed legislative and gazette record.',
43:'Consultations and requesting passage are not necessarily endorsement of the final framework; final package needs matching.',
45:'Prior-year refused indictment and a probe involving one person do not cover all qualifying officials during the full window.',
46:'Read merits, not only vacated/remanded headline: opinion uses auction-price compensation baseline; criteria incorrectly describe retained surplus. Legal target review pending.',
48:'UN homepage and one June briefing do not enumerate all qualifying adopted resolutions.',
49:'MTA confirms four days of suspended service due to labor action; AP confirms May 19 resumption, establishing at least one full strike day.',
50:'June 22 renewed amendment push is not a complete roll-call history through July 1.',
51:'Latest major-decision lists are selective/current; no complete case-specific May-July merits chronology.',
52:'June 24 and June 30 extension requests do not establish the subsequent order or uninterrupted custody through July 1.',
53:'Court news homepage is not a complete order docket; second source unavailable.',
54:'Waqf case overview and a live-update page are not a complete May-July 2026 reservation chronology.',
55:'No URL in provider explanation; new post-window legislative reporting requires review.',
56:'ECOWAS home/news menus do not establish absence of a qualifying election statement.',
57:'Dawan page is a loading shell; May 3 report unavailable and predates the window.',
58:'June 16 report says Ficha Limpia debate avoided, but exact committee dictamen register still needs review.',
59:'NDTV explicitly reports returning officer declared JSP nominee Lingamaneni Ramesh elected unopposed in the June biennial election.',
61:'Selected Vanguard body contains unrelated headlines; unavailable alternative cannot verify the final INEC candidate list.',
62:'APS June 7 explicitly reports unanimous reelection at the preceding Saturday congress by 583 delegates.',
63:'May 29 substitution decision is not Damiao eligible registration history through June 21.',
64:'June 14 court staffing impediment is not complete ministerial-immunity request history through July 1.',
65:'June preparation rules do not establish no appointment of either agency head through July 1.',
66:'Japanese meeting readout covers May 26; examine all attached statements and subsequent announcements through June 15.',
67:'No URLs in provider explanation; review all 15 department heads including acting heads. DNI departure is explicitly outside scope.',
68:'Dissolution bill is not a Law of Return grandchild-clause preliminary vote; plenum source unusable.',
69:'Current country feeds and proxy tension commentary do not establish absence of direct interstate military clashes over the full window.',
70:'June 26 OFAC list alone does not enumerate every Sudan designation during the full window; inspect UAE addresses and programme tags.',
71:'No URL in provider explanation; follow-up Baidoa clash account acquired separately for review.',
72:'Complete official stages list places Commons Third Reading on October 13, after July 1.',
73:'Official sources describe treaty extension; criteria require actual signing and specified legal/framework scope, not a routine statement. Target review pending.',
74:'March and May commentary does not establish no subsequent final High Court verdict through July 1.',
75:'Prior March bills concern different legislation; retrieved bodies dominated by unrelated headlines.',
76:'Legislative train says formal plenary endorsement September 16; verify all three specified procedure files before certifying no earlier qualifying approval.',
77:'June 24 committee text reportedly has closed lists, but exact official A.C. 2822 text/report mandate still required.',
78:'Only selected lead unavailable; no official successor bill/Royal Assent verification.',
79:'Official DHSC June 29 release says resident doctors voted to accept the deal and end strikes; BBC corroborates accepted membership ballot.',
80:'June 1 NEBE report confirms widespread polling; six-of-twelve-regions condition needs explicit geographical check.',
81:'Both selected defence release indexes unavailable; no full-period formal-announcement verification.',
82:'Order asking for election dates does not itself stay polls; June 4 report does not cover subsequent period.',
83:'Tracker explicitly disclaims completeness and needs underlying case dockets; cannot establish no qualifying injunction.',
84:'Official petition page needs 2026-R004 row/certificate review; June 1 analysis is prospective.',
85:'June 12 bounty reporting does not establish official tenure at July 1 endpoint.',
86:'Official Senate chronology records CCJ approval of the report on June 10; Agencia Brasil corroborates.',
87:'One primary taking place does not exclude an injunction against any other ADC primary; review June 15 deregistration separately.',
88:'Retrieved page is navigation; another person testifying would not establish Rama testimony or its absence.',
89:'June hearing reports predict a later decision but do not establish publication history through July 1.',
91:'Question names North East State as Puntland and fixes NIEBC dates; these entities/election authorities may differ. Exclude pending target disambiguation.',
92:'June 16 objection is not full-window regulatory decision history; proposed concessions are not formal agreement.',
93:'Temporary strike suspension for negotiations does not meet permanent substantive-agreement condition; full-period review pending.',
94:'June 28 reported autumn deferral is prospective; require actual admission-decision history through July 1.',
95:'Both official legislative dossiers put definitive National Assembly adoption on July 9, after July 1.',
96:'Our News June 11 quotes Bain saying two election-court challenges were filed the previous Monday, conflicting with provider No; designated outlet or court proof required.',
97:'No URLs in provider explanation; presidential action and annex coverage review pending.',
98:'RBI policy index needs specific June MPC resolution; follow-up sources acquired separately.',
99:'April rejection is explicitly outside the qualifying window and cannot exclude a different successful nomination by June 30.'}
# index -> (source URL substring, decision, explanation, short body locators)
CONFIRMED={
7:('/bills/4080/stages',0,NOTES[7],['2 September 2026','Report stage']),
12:('/2026/06/11/ets2-',1,NOTES[12],['11 June 2026','provisional agreement']),
13:('gazette.gc.ca',1,NOTES[13],['June 22, 2026','before July 1, 2027']),
24:('timeline-packages-sanctions',0,NOTES[24],['23 July','21st']),
28:('materia/174060',0,NOTES[28],['02/09/2026','Aprovado o projeto']),
36:('juststopoil.org',1,NOTES[36],['May 14, 2026','Phoebe Plummer and Jane Touil','majority verdict of 10-2']),
40:('judiciary.uk',1,NOTES[40],['15 June 2026','we allow the Home Secretary’s appeal']),
49:('mta.info',1,NOTES[49],['May 20, 2026','four days','labor action']),
59:('ndtv.com',1,NOTES[59],['Lingamaneni Ramesh of JSP','declared elected']),
62:('aps.sn',1,NOTES[62],['7 juin 2026','583 délégués','réélu']),
72:('/bills/4083/stages',0,NOTES[72],['13 October 2026','3rd reading']),
79:('gov.uk',1,NOTES[79],['29 June 2026','voted to accept']),
86:('materia/170850',1,NOTES[86],['10/06/2026','APROVADO PARECER NA COMISSÃO']),
95:('senat.fr',0,NOTES[95],['9 juillet 2026','lecture définitive'])}
CONFIRMED.update({
1:('app.primature.gov.mg',1,'Official current biography gives continuous service since March 15, 2026, spanning the July 1 endpoint.',['En fonction depuis le 15 mars 2026','RAJAONARISON']),
2:('sana.sy/en/syria/2318932',1,'Official election committee spokesperson confirms completion of voting in Hasakah and other specified districts on May 24.',['2026/05/24','completion of voting','Hasakah']),
3:('everycrsreport.com',0,'CRS review updated July 10 explicitly says the Senate Agriculture Committee has not marked up a farm bill during the 119th Congress, covering the deadline.',['July 10, 2026','has not marked up a farm bill']),
18:('govinfo.gov',0,'Full official bill action history through September records committee reporting June 1 and unsuccessful cloture September 15; no Senate passage by July 1.',['2026-09-15','2026-06-01','Placed on Senate Legislative Calendar']),
55:('lanacion.com.ar',0,'September 7 retrospective reports the Senate electoral reform remained stalled and committee discussion had been abandoned since May, with no PASO elimination passed.',['7 de septiembre de 2026','quedó abandonado','mes de mayo']),
71:('somaliatoday.com',1,'May 30 report identifies armed fighting in Baidoa between federal forces and forces loyal to former South West president Laftagareen, with casualties.',['May 30, 2026','federal forces','Laftagareen','killed']),
98:('PublicationsView.aspx?id=23822',0,'RBI June 30 Monetary and Credit Information Review explicitly records June MPC decision to continue the neutral stance.',['June 2026','continue with the neutral stance'])})
def read(name):return json.loads((OUT/name).read_text())
def write(name,value):(OUT/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
def main():
 es=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()));labels={r['event_key']:r for r in map(json.loads,(OUT/'outcomes_DO_NOT_PROMPT.jsonl').read_text().splitlines())};sources=read('remaining_outcome_acquisition_DO_NOT_PROMPT.json')+read('followup_outcome_acquisition_DO_NOT_PROMPT.json');existing=read('court_label_adjudications_DO_NOT_PROMPT.json')+read('other_label_adjudications_DO_NOT_PROMPT.json');
 if (OUT/'round2_outcome_acquisition_DO_NOT_PROMPT.json').exists():sources+=read('round2_outcome_acquisition_DO_NOT_PROMPT.json')
 if (OUT/'round2_label_adjudications_DO_NOT_PROMPT.json').exists():existing+=read('round2_label_adjudications_DO_NOT_PROMPT.json')
 prior={r['event_key']:r for r in existing};new=[];reviews=[]
 for i,e in enumerate(es):
  key=e['event_key'];sha=hashlib.sha256(e['resolution_criteria'].encode()).hexdigest();ss=[s for s in sources if s['event_key']==key]
  if key in prior:status='previously_source_verified_by_curator';reason=prior[key]['reason']
  elif i in CONFIRMED:
   match,label,reason,locators=CONFIRMED[i];s=next(s for s in ss if match in s['url'] and s['status']=='retrieved_unreviewed_not_adjudicated');body=(ROOT/s['reading_file']).read_text();normal=' '.join(body.split()).casefold()
   assert s['status']=='retrieved_unreviewed_not_adjudicated'
   assert hashlib.sha256((ROOT/s['payload_file']).read_bytes()).hexdigest()==s['payload_sha256']
   assert all(' '.join(x.split()).casefold() in normal for x in locators),(i,locators)
   provider=labels[key]['resolution'];r=dict(event_key=key,source_url=s['url'],payload_sha256=s['payload_sha256'],payload_file=s['payload_file'],criteria_sha256=sha,adjudicated_label=label,provider_label=provider,agrees_with_provider=label==provider,reason=reason,support_locators=locators,adjudication_status='source_verified_by_curator',reviewer='AI-assisted source adjudication; no independent human certification claimed',forecast_input_forbidden=True);new.append(r);status='source_verified_by_curator'
  else:
   reason=NOTES[i];status='insufficient_evidence_or_window_coverage'
   if i in [14,46,73,91]:status='target_or_criteria_review_required'
   elif i==96:status='provider_label_disputed_pending_designated_source'
   elif not ss or not any(s['status']=='retrieved_unreviewed_not_adjudicated' for s in ss):status='source_unavailable_or_unusable'
  reviews.append(dict(event_key=key,criteria_sha256=sha,question=e['question'],review_status=status,review_reason=reason,sources=[{k:s[k] for k in ['url','status','payload_sha256','payload_file'] if k in s} for s in ss],review_scope='Initial semantic triage of acquired leads; pending does not imply provider label is wrong.',forecast_input_forbidden=True))
 write('extended_label_adjudications_DO_NOT_PROMPT.json',new);write('outcome_source_reviews_DO_NOT_PROMPT.json',reviews)
 status=[{k:r[k] for k in ['event_key','criteria_sha256','adjudication_status']} for r in existing+new];write('label_adjudication_status.json',status)
 # Value-free exclusion registry used only by packet gates. No outcome prose enters inputs.
 write('outcome_review_exclusions.json',[dict(event_key=es[i]['event_key'],status='excluded_pending_outcome_or_target_review',all_checkpoints_excluded=True) for i in [46,73,91,96]])
 write('OUTCOME_REVIEW_STATUS.json',dict(review_date='2026-11-19',reviewer='AI-assisted curator; no independent human certification',model_spend_scope='This verification pass; no inference requests',events_triaged=len(reviews),source_verified_labels=len(status),first_extended_pass_labels=len(new),continuation_labels=len(read('round2_label_adjudications_DO_NOT_PROMPT.json')) if (OUT/'round2_label_adjudications_DO_NOT_PROMPT.json').exists() else 0,review_status_counts=dict(collections.Counter(r['review_status'] for r in reviews)),outcome_sources_are_for_adjudication_only=True,training_ready=False,model_requests=0,model_spend_usd=0))
 print(json.dumps(read('OUTCOME_REVIEW_STATUS.json'),indent=2))
if __name__=='__main__':main()
