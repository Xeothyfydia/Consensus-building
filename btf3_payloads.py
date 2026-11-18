"""Bounded decoding for stored archive bytes; hashes always refer to original bytes."""
import gzip,io,zlib
MAX_DECODED=16*1024*1024

def decode_payload(body,encoding=None):
 encoding=(encoding or '').lower().strip()
 # Some HTTP clients already decode bodies. Prefer trustworthy magic bytes.
 if body[:2]==b'\x1f\x8b':decoded=gzip.decompress(body)
 elif body[:4]==b'\x28\xb5\x2f\xfd':
  import zstandard
  with zstandard.ZstdDecompressor().stream_reader(io.BytesIO(body)) as reader:decoded=reader.read(MAX_DECODED+1)
 elif encoding=='br' and not body.lstrip().startswith((b'<',b'%PDF')):
  import brotli
  decoded=brotli.decompress(body)
 elif encoding=='deflate' and not body.lstrip().startswith((b'<',b'%PDF')):decoded=zlib.decompress(body)
 else:decoded=body
 if len(decoded)>MAX_DECODED:raise ValueError('Decoded payload exceeds research size limit')
 return decoded

def readability_issues(text):
 if any(marker in text.casefold() for marker in ['radware page','verifying your browser before proceeding','verify you are human']):return ['browser_verification_page_not_source_content']
 if len(text.strip())<250:return ['short_reading_aid_requires_review']
 if text.count('\ufffd')/max(1,len(text))>.02:return ['unreadable_replacement_character_ratio']
 controls=sum(ord(c)<32 and c not in '\n\r\t\f' for c in text)
 if controls/max(1,len(text))>.01:return ['unreadable_control_character_ratio']
 return []
