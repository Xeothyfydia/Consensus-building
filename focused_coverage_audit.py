"""Check audit-only docket evidence; never insert retrospective findings into prompts."""
import datetime as dt
import hashlib
import re
from pathlib import Path
from extract_lifecycle_reading_aids import decode_html
from extract_training_review_text import Text

ROOT=Path(__file__).resolve().parent

def verify_coverage_audit(doc):
 errors=[]
 try:
  raw=(ROOT/doc['payload_file']).read_bytes()
  if hashlib.sha256(raw).hexdigest()!=doc['payload_sha256']:return ['coverage_audit_bytes_changed']
  parser=Text();parser.feed(decode_html(raw));text=' '.join(parser.parts)
  if not all(x in text for x in doc['support_locators']):errors.append('coverage_audit_support_missing')
  if doc['audit_type']!='official_docket_interval_review' or doc.get('forecast_input_forbidden') is not True:errors.append('coverage_audit_type_invalid')
  if not doc.get('reviewer') or not doc.get('limitations'):errors.append('coverage_audit_review_missing')
  dates=sorted({dt.datetime.strptime(x,'%b %d %Y').date() for x in re.findall(r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{2} \d{4}\b',text)})
  start=dt.date.fromisoformat(doc['interval_start_date']);end=dt.date.fromisoformat(doc['interval_end_exclusive_date'])
  if not dates or not any(d<start for d in dates) or not any(d>=end for d in dates):errors.append('coverage_audit_interval_not_bracketed')
  if [d for d in dates if start<=d<end]!=[dt.date.fromisoformat(d) for d in doc['intervening_docket_entry_dates']]:errors.append('coverage_audit_intervening_entries_changed')
 except (OSError,KeyError,ValueError,TypeError):errors.append('coverage_audit_invalid_or_missing')
 return errors
