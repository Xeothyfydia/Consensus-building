"""Dated governor background from raw historical Wikipedia revision, not live templates."""
import json
import re
from datetime import date
from curate_simple_event_verification import acquired, OUT, ROOT
URL='https://en.wikipedia.org/w/api.php?action=query&prop=revisions&revids=1348124294&rvprop=ids%7Ctimestamp%7Ccontent&rvslots=main&format=json'

def governor_context(state):
 source=acquired(URL,[])
 doc=json.loads((ROOT/source['payload_file']).read_text());page=doc['query']['pages']['653038'];revision=page['revisions'][0];text=revision['slots']['main']['*']
 # Field values must occur literally in the frozen source. Do not render templates
 # or query current Wikidata, which could introduce post-date transclusions.
 marker=f'[[Governor of {state}|{state}]]'
 start=text.find(marker)
 if start<0:raise ValueError('State absent from historical governor table')
 end=text.find('\n|-',start)
 block=text[start:end if end>=0 else len(text)]
 name=re.search(r'\{\{sortname\|([^|}]+)\|([^|}]+)',block)
 party=re.search(r'\[\[[^\]]+\|(Republican|Democratic|Independent|Democratic–Farmer–Labor)\]\]',block)
 began=re.search(r'\{\{dts\|(\d{4})\|(\d+)\|(\d+)\}\}',block)
 if not name or not party or not began:raise ValueError('Governor identity/party/start date not statically recoverable')
 governor=name.group(1)+' '+name.group(2);start_date=date(*map(int,began.groups())).isoformat()
 term=re.search(r'\n\|(20\d\d[^\n]*)',block)
 ending=term.group(1).strip() if term else 'not extracted'
 source.update(source_id='wiki-governors-1348124294-'+re.sub(r'\W+','-',state.lower()),availability_kind='pinned_wiki_revision',wiki_title=page['title'],wiki_page_id=653038,wiki_revision_id=1348124294,json_content_pointer=['query','pages','653038','revisions',0,'slots','main','*'],archive_url='https://en.wikipedia.org/w/index.php?title=List_of_current_United_States_governors&oldid=1348124294',support_quotes=[marker,name.group(0),party.group(0),began.group(0)])
 claims=[dict(text=f'The publicly available April 10, 2026 revision of the governor roster identifies {governor} as the {party.group(1)} governor of {state}, in office since {start_date}. This is a historical secondary-source snapshot, not a current page consulted for future election results.',source_ids=[source['source_id']])]
 if 'term limit' in ending or 'retiring' in ending:
  source['support_quotes'].append(ending)
  claims.append(dict(text=f'The same historical row lists the term end/eligibility as “{ending}”. This distinguishes the incumbent officeholder from the candidates for the next term; the incumbent should not automatically be assumed to be seeking reelection. No candidate advantage or win probability is inferred from the roster.',source_ids=[source['source_id']]))
 else:
  claims.append(dict(text='The roster establishes prior officeholder and party context, not a prediction of the next governor. It does not establish whether the incumbent sought another term, won a primary, or led current polls. The supplied election settlement criteria remain separate from these historical background facts.',source_ids=[source['source_id']]))
 return [source],claims,dict(governor=governor,party=party.group(1),start=start_date,listed_term_end=ending)
