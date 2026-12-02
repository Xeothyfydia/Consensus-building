import re
# (pattern on title, used family it aliases)
RULES=[
 (r"senate winner|house winner|house race|house of representatives|house majority|house district|superintendent|actblue|outperform the polls|underperform|statewide|won outright|ad spend|political ads|cash on hand|nrsc|dccc|house election|house seat|senate (race|election|seat|control|majority|minority|leader)|governor|gubernatorial|midterm|balance of power|attorney general|\b(blue|red) (wave|tsunami)|control (the )?(house|senate)|congressional|\b[A-Z]{2}-\d{1,2}\b|state treasurer|secretary of state|lieutenant governor|state legislat|speaker of the house|majority leader|minority leader|whip|house minority|senate primary|house primary|primary (winner|election)|runoff", 'us-midterms-2026'),
 (r"\biran|israel|hormuz|houthi|yemen|lebanon|hezbollah|gaza|hamas|netanyahu|khamenei|bab el|red sea|tehran|idf\b|west bank|syria", 'us-iran-israel-2026 / israel-legislative-election-2026'),
 (r"russia|ukrain|putin|zelensk|kremlin|crimea|donbas|kyiv|moscow|nato", 'russia-ukraine-2026'),
 (r"taiwan|taipei|kaohsiung|taichung|tainan|xi jinping|\bxi\b|china invade|cross-strait|kmt|\bdpp\b", 'china-taiwan-2026 / taiwan-local-elections-2026'),
 (r"\bfed\b|fomc|federal reserve|interest rate|rate (cut|hike|decision)|bps|powell|warsh|central bank|\becb\b|bank of (england|canada|japan|korea|israel|thailand)|\brba\b|\brbnz\b|banxico|copom|riksbank|\bboj\b|\bboe\b|\bpboc\b|\brbi\b|bank indonesia|reserve bank", 'monetary-policy families'),
 (r"brazil|lula|bolsonaro|tarc[ií]sio|haddad", 'brazil-elections-2026'),
 (r"spain|spanish|s[aá]nchez|feij[oó]o|\bpsoe\b|\bvox\b", 'spain-general-election-2026'),
 (r"new zealand|\bnz\b", 'new-zealand-general-election-2026'),
 (r"swed", 'sweden-elections-2026'), (r"bulgar", 'bulgaria-presidential-election-2026'),
 (r"colombi|petro\b", 'colombia-presidential-election-2026'), (r"\bperu|lima\b", 'peru-elections-2026'),
 (r"korea", 'korea-elections-2026'), (r"latvia", 'latvia-elections-2026'), (r"serbi", 'serbia-elections-2026'),
 (r"bosnia|republika srpska|dodik", 'bosnia families'), (r"canad|carney|poilievre|alberta|ontario|british columbia|quebec", 'canada-elections-2026 and provincial families'),
 (r"german|berlin|afd\b|merz", 'german-elections-2026'), (r"\buk\b|britain|british|starmer|reform uk|farage|labour|tory|conservative party|scotland|scottish|wales|welsh", 'uk-politics-2026'),
 (r"estonia", 'estonia-presidential-election-2026'), (r"cape verde", 'cape-verde-presidential-election-2026'), (r"czech|prague|babi[sš]", 'czech/prague families'),
 (r"venice|yokohama|johannesburg|hannover|ljubljana|victoria state|grenada|malacca|isle of man|navajo|tasmania|huon|bangsamoro|winnipeg|waitaki", 'local-election families'),
 (r"supreme court|scotus|alito|thomas retire|roberts\b", 'us-scotus-2026'), (r"cabinet|hegseth|kash patel|\bfbi director|secretary of (defense|state|homeland|commerce|labor|treasury)|bessent|lutnick|rubio|noem|mullin|bondi|press secretary|leavitt|chief of staff|wiles", 'us-cabinet-2026 / departure families'),
 (r"gemini|lmarena|best ai model|top ai model|claude|anthropic|openai|chatgpt|gpt-?\d|grok|\bxai\b|mythos|deepseek|openrouter|humanity'?s last exam|metr\b|gpqa", 'AI model/lab families'),
 (r"spacex|starship|starlink|tesla|rivian|\bapple\b|iphone|wwdc|nvidia|jensen huang|coreweave|boeing|uber|spotify|reddit|amazon|lemonade|virgin galactic|rocket lab|instructure|bloom energy", 'company families'),
 (r"measles|epstein|denaturaliz|usmca|tariff|trade (deal|agreement)|santos|massie|omar|machado|venezuela|maduro|le pen|pope|leo xiv|vatican|nobel peace|ice (removals|deport)|deport|national emergency|census|reflecting pool|doge|insurrection|marine le pen|romania|albania|erdo[gğ]an|turkey|turkish|philippines|duterte|haiti|ecuador|noboa|zambia|morocco|iceland|switzerland|swiss|coup|north korea|nuclear test|reconciliation|mcconnell|schumer|tucker carlson|musk|trillionaire|mamdani|ramp ai|ballon|bachelorette|dancing with the stars|james bond|grammy|bonnaroo|sexiest man|streamer awards|starbucks|rav4|bourbon|cyclospor|bpc-157|van gogh|baconator|subway ridership|ism manufacturing|kai cenat|gta|billboard|hot 100|carey|tech layoffs|plague|horse carriage|state of emergency|thc|executive orders|data center", 'other used families (handoff list and 2 Dec screen)'),
 (r"\bcpi\b|inflation|\bpce\b|payroll|jobs report|unemployment|jobless|gdp|retail sales|housing starts|home sales|jolts|\bppi\b|mortgage|gas prices|diesel|\baaa\b|strategic petroleum|\bspr\b|tsa|challenger|household debt|employment cost|leading (economic )?index|\blei\b|nfci|freddie mac|electricity price|chicken wings|mba (weekly|applications)|active listings|data center construction|manufacturing output|brent|wti|crude|oil|gold|silver", 'US macro / commodity families'),
]
RULES+=[
 (r"mecklenburg|sachsen|saxony|thuringia|th[uü]ringen|brandenburg|bundestag|ministerpr[aä]sident|\bcdu\b|\bspd\b|\bbsw\b|gr[uü]ne", 'german-elections-2026 (state elections alias, as for berlin-state-election-2026)'),
 (r"clacton|makerfield|greater manchester|burnham|police and crime commissioner|by-election.*(uk|england)|reform\b", 'uk-politics-2026'),
 (r"daegu|incheon|busan|seoul|daejeon|gwangju|jeonnam|ulsan|gyeonggi", 'korea-elections-2026'),
 (r"taoyuan|chiayi|keelung|hsinchu|changhua|pingtung|yilan|hualien|kinmen", 'taiwan-local-elections-2026'),
 (r"regional board chair|sk[aå]ne|g[aä]vleborg|norrbotten|v[aä]rmland|blekinge|[oö]sterg[oö]tland|kalmar", 'sweden-elections-2026'),
 (r"saanich|kamloops|oshawa|markham|vaughan|chicoutimi|hamilton east|scarborough|cornwall-meadowbank|\bpei\b|\b(on|bc|ab|qc)\b mayoral|kildonan|port moody|provincial by-election", 'canadian provincial/municipal (canada-elections-2026, ontario/bc families)'),
 (r"\bla mayor|los angeles mayor|spencer pratt|nithya raman|karen bass", 'target:9d7af0dbc5a303b0 (LA mayoral)'),
 (r"huancayo|piura|arequipa|trujillo|cusco", 'peru-elections-2026'),
 (r"johor|negeri sembilan|sabah|sarawak|selangor|penang|perak|kedah|malaysia", 'malacca-state-election-2026 (Malaysian state elections)'),
 (r"australia|victoria parliamentary|secret harbour|clarence|nsw|queensland|tasmania", 'victoria-state-election-2026 / tasmania families'),
 (r"\bflips\b|concede|house favorite|control favorite|odds (leader|hit|on)|nomination odds|presidential odds|sanders endorsees|platner", 'us-midterms-2026 (race-derived)'),
 (r"ai lab|ai model|ai agent|ai company|arena|text-to-|image edit|coding ai|math ai|kimi|moonshot|muse spark|fable model|gpt|watermelon|ai czar|review of ai", 'AI model/lab families (lmarena, gemini, claude, openai)'),
]
NOISE2=re.compile(r"netflix|# posts|truth social|white house # |publicly (insult|praise)|speak to|meet with|talk to|earthquake|named storm|hurricane|precipitation|hottest|fear & greed|gpu rental|treasury yield|closes above|finish week|\bhit\b.*\b(20\d\d|week)|\(higher|\(lower|\(even higher|\(tighter|weekend box office(?!.*opening)|2nd weekend|3rd weekend|4th weekend|5th weekend|rotten tomatoes|vote (share|%)|over/under|turnout|# of seats|monthly listeners|first week (streams|album)|joe rogan|full lid|\$laptop|nothing ever happens|valuation hit|largest private|private compan|smile in his mugshot|pregnant|baby|divorce|kamikaze dolphins|ufo|aliens", re.I)
CRE=[(re.compile(p,re.I),f) for p,f in RULES]
def alias(title):
    for c,f in CRE:
        if c.search(title): return f
    return None
