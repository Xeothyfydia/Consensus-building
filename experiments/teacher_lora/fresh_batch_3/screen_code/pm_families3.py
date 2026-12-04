# Batch 3 Polymarket pool: event_id -> family (hand-reviewed 2026-12-03). Every pool event is either mapped here or excluded in EX3 with a reason.
F3={}
def fam(name,*ids):
    for i in ids: F3[str(i)]=name
fam('the-odyssey-2026-box-office',706725,712184); fam('cat-in-the-hat-2026-box-office',1353411); fam('weekend-box-office-number-one-2026',1071370)
fam('highest-grossing-monthly-film-2026',307308,527991)
fam('algeria-parliamentary-election-2026',634287); fam('central-african-republic-legislative-election-2026',95933)
fam('bill-gates-charges-2026',230859); fam('chile-state-of-siege-2026',119760); fam('comey-charges-2026',428384,528487)
fam('trump-impeachment-2026',73042); fam('sudan-rsf-khartoum-2026',118022); fam('mh370-wreckage-search-2026',97243)
fam('jimmy-kimmel-departure-2026',424807); fam('italy-nuclear-power-bill-2026',559852); fam('glencore-rio-tinto-deal-2026',154155)
fam('federal-gas-tax-suspension-2026',477997); fam('faa-nationwide-ground-stop-cause-2026',1382331,1382628,1382398,1382290,1382473)
fam('washington-commanders-stadium-trump-name',78498); fam('us-durable-goods-orders-2026',535607); fam('olivia-rodrigo-album-2026',283618)
fam('white-house-press-access-2026',1044905,1099101)
fam('fda-vepdegestrant-approval',555980); fam('fda-cingulate-ctx-1301-approval',503876); fam('fda-viridian-veligrotug-approval',556116)
fam('trump-election-interference-accusations-2026',703607)
# company families (earnings beat and company KPI questions grouped per company)
for name,ids in {'alphabet':(686423,1200495),'broadcom':(506184,489160),'coca-cola':(708260,),'ebay':(708205,),'gamestop':(538783,511699),'ionq':(741395,),
 'qualcomm':(708160,),'amd':(729841,),'arm':(708178,),'carmax':(555407,),'cigna':(715653,),'datadog':(741293,),'dicks-sporting-goods':(1434836,1194150),
 'eli-lilly':(1200541,452805),'flutter':(741343,),'fox':(741299,),'garmin':(708209,),'grab':(729815,),'home-depot':(798066,),'jpmorgan':(1106015,532846),
 'meta':(708157,1200194),'palo-alto-networks':(506136,),'rh':(538788,),'sonos':(708176,),'under-armour':(744724,),'usa-today-co':(715654,),
 'visa':(708237,1200515,1182680),'walt-disney':(741382,),'yum-brands':(715594,),'allstate':(753266,1194126),'intel':(682148,),'intuitive-surgical':(1159286,),
 'mcdonalds':(1194125,250479),'microsoft':(715892,),'target':(1194142,),'united-airlines':(629859,1159288),'vertiv':(1182699,),'walmart':(1194145,),
 'bank-of-america':(532707,),'citigroup':(532765,),'morgan-stanley':(532854,)}.items(): fam(f'{name}-quarterly-results-2026',*ids)
fam('trump-face-passport-2026',428665); fam('don-lemon-charges-2026',193767); fam('les-wexner-charges-2026',219413); fam('nick-fuentes-legal-2026',485914,485539)
fam('nechirvan-barzani-krg-presidency-2026',250099); fam('south-ossetia-presidential-election-2026',730893); fam('lithuania-northern-nalsia-by-election-2026',1069368)
fam('pluto-planet-reclassification-2026',361798); fam('timothee-chalamet-esdeekid-2026',94347); fam('indiana-escaped-lions-2026',923081)
fam('g7-summit-2026-attendance',574410); fam('sdcc-2026-trailers',703646); fam('somaliland-recognition-2026',330214); fam('ubisoft-bankruptcy-2026',85784)
fam('new-york-immigration-arrests-2026',536194)
def ex(reason,*ids):
    for i in ids: EX3[str(i)]=reason
EX3={}
MRB=[i for i in """813143 918302 928113 1194422 1194438 1357989 1018808 1092100 1098220 1105173 1109306 1116396 942595 999374 1066521 1151141 545549 594183 645137 752058 892348 549670
597889 648088 828267 551803 601771 651593 761510 906890 556342 605746 655264 768108 913371 558794 608700 658910 772552 999372 976554 1131443 1212332 1398982 983312 1056350 1137477
1218728 1403247 1061272 994115 1230669 1417383 1071350 1236433 573193 626960 673993 793710 562337 612686 662679 926238 577414 849490 999373 1066520 1151140 573178 626968 673991
793701 876568 960053 1038330 1100806 1179636 1268688 1357365 1459922 527134 876565 960054 1038622 1100807 1179664 1268689 1357368 1174219 1218727 424896 623496 626976 626977 424974
1114486""".split() if '-' not in i]
ex('noise: video view / subscriber counts (batch 2 Kalshi noise rule "views")',*MRB)
ex('noise: streamer stunts and influencer personal events',813054,818500,813079,882342,812929,882811,818448,1226760,1139838,1134137,145936,464545,259241,475064,95247,434533,1333328,1140336)
ex('noise: mention/post-style questions',623446,778582,715508,700920,691872,528445,580461,878367)
ex('sports or sports business',663550,663808,569739,572993,527894,482436)
ex('weather-driven',797085,772835,881103,828358,833597,976810,1460877)
ex('price/rate ticker',862107,1288801)
ex('us-midterms-2026 alias (3 Nov US race, Senate control or candidate; batch 2 rule)',637202,637404,637213,637192,637320,637151,637321,637175,527505,1197687,1197685,1061784,1069542,1296681,81619,379345)
ex('batch 2 manual exclusion: us-midterms-2026 alias (3 Nov US local race)',637177,637174,637267,637176,637203,766140,826315,631083)
ex('batch 2 manual exclusion: alias of used Tony/Harris/Trump-exit questions',552690,459323,106889,261273,424292,638300,774298,956176)
ex('batch 2 manual exclusion: Suez weekly-transit alias',90394)
ex("used family spider-man-brand-new-day-box-office-2026",735781,1071233,918353,990760)
ex('used family emmys-2026',686150,686149,779099); ex('used family cma-awards-2026',1040526,1040516); ex('used family vma-2026',1045013)
ex('used family nobel-science-and-literature-2026',1142093); ex('used family big-brother-28',850457)
ex('used family taylor-swift-travis-kelce-wedding-2026',563638,651930); ex('used family cloudflare-critical-incident-2026',578354)
ex('used family discord-critical-incident-may-2026',841087); ex('used family us-anti-cartel-operation-abroad-2026',605661,865764)
ex('used family us-bank-failures-mid-2026',654054,528229); ex('used family greenland-us-deal-june-2026',1045363)
ex('used family slovakia-municipal-elections-2026',943065,943079); ex('used family umich-consumer-sentiment (monthly release)',798388,1242771,1106460)
ex('used family ism-services-pmi (monthly release)',688534); ex('used family hondius-hantavirus alias',458833,459188)
ex('used family ethiopia-general-election alias',106955); ex('used family sao-tome-and-principe-presidential-election-2026 alias (same country, same year)',879953)
ex('used family french-socialist-presidential-primary-2026',996252)
ex('used family france-state-of-emergency-2026 / france-foreign-unrest alias',1220816,1220848,1208519,1220812)
ex('used family fy2027-appropriations-bills-2026 alias',580520); ex('us-jobs / unemployment used families alias',1120074)
ex('monetary-policy used families alias (Banxico, PBOC, Fed governor)',314452,431849,812903)
ex('trump-votehub-approval alias',1236994); ex('billboard chart families alias',715527,531114)
ex('AI model/lab families alias',989542,1222025,995426,1025413); ex('senate-banking-clarity-markup alias',1028592)
ex('us-iran-israel-2026 alias (Iran/CENTCOM/Abraham Accords)',1064323,875909,1124924,777468,648738)
ex('us-china-xi-state-visit / US-China used families alias',912823,1360233)
ex('noise: Steam weekly top-seller (batch 2 noise series)',1267695); ex('korea-elections-2026 alias',326580,410995)
ex('china-taiwan-2026 / taiwan-local-elections-2026 alias',848447); ex('canada-elections-2026 and provincial/municipal families alias',826326,905569,812475,659889)
ex('uk-politics-2026 alias (Scottish by-election)',577958); ex('victoria-state-election-2026 / tasmania / NSW local families alias',920856,960903,960893,960993)
ex('German municipal: alias of used goettingen mayoral family',961840,745528); ex('Italian municipal: alias of used venice-mayor family',548887,548897,548914,548929,548954,548962,961201)
ex('South African municipal: alias of used johannesburg-mayor family',870999,871001,871002,871013,871000); ex('czech/prague families alias',943118)
ex('peru-elections-2026 alias',839291,839288); ex('Slovenian municipal: alias of used ljubljana family',1450617); ex('serbia-elections-2026 alias',648775)

# Day-by-day (untagged) Polymarket pull: events not in the tag pull
fam('cornell-president-departure-2026',1110121)
ex('us-midterms-2026 alias (candidate polling, debates, ads)',1111150,1185815,1185817,1230390)
ex('weather-driven or natural hazard (batch 2 noise: earthquake/storm)',1065587,1065589,1065590,1075583,1108663,1115875,1139451,1153946,1185083,1194539,1235727,131420,605838,638214,712753,744056,774208,833603,840763,86426,904671,920821,942003)
ex('crypto (token sales, BTC purchases, coin launches)',1080534,1201516,1272833,1338258,455680,522430,546880,571527,596443,621029,626661,646598,656058,680576,726255,726631,865935,943237,951057,980764,983484)
ex('noise: streamer stunts, influencer legal cases, TV trivia',1195262,511799,85579,950123,950916,953762,957190,957241)
ex('used family ebola-cases-2026',488817)
ex('sports, sports business or esports',101256,1023231,102373,1039068,106917,1075030,1086123,1098462,1123914,1123916,1123921,1123922,1123939,1144193,1159154,116340,1177629,1205809,1218317,1218363,1245659,1288067,1296946,1301918,1301965,1301996,1314912,1321870,1333332,1349940,1387947,147818,149939,200757,204266,212252,235450,241851,241852,304528,336245,336260,351276,352520,352523,352525,357555,357556,357564,359164,359218,359221,359223,431664,435490,459303,466429,466441,475600,475652,498888,499582,502410,514471,514472,514497,528851,541071,548458,548553,548797,552349,557410,557412,563095,563282,576650,577878,584425,598366,598471,608576,615073,622565,648186,648261,648262,660226,660227,660237,660239,660240,673607,699415,699423,715159,715329,715344,715345,715362,741505,741506,747427,773544,777018,781757,812666,815310,815313,816100,816139,836446,836447,836448,836449,836458,853878,868800,890355,912127,927447,927460,927512,956319,990384,991804,991805,991806,991811,994207,994210,994214,994216,994391)
