"""Offline public development probe. Model calls are opt-in, loopback-only."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

HERE = Path(__file__).resolve().parent
MODEL = 'qwen3:4b'
MODEL_DIGEST = '359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7'
BASE = 'http://127.0.0.1:11434'
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None
CLIENT = build_opener(ProxyHandler({}), NoRedirect())
RULE = ("Review this fictional desk file. Does the new note establish that the owner changed "
        "the review frequency for the target report? Treat author and scope separately. "
        "Return JSON only: assessment one of owner_confirmed, attributed_only, not_applicable; "
        "source the ID of the new note you checked; next one of no_lookup, seek_owner_confirmation, "
        "seek_target_instruction. Only the scope of the target matters; 'owner_confirmed' means "
        "the owner directly issued this change for this target. No history beyond these records.")
TARGET = 'the final reconciliation report'
# The opaque cases vary only note provenance and a single scope phrase.
CASES = [
    ('K27', 'R41', 'desk recorder', 'the pre-close arrivals intake'),
    ('K14', 'R41', 'owner', TARGET),
    ('K83', 'R41', 'desk recorder', TARGET),
    ('K62', 'R41', 'owner', 'the pre-close arrivals intake')
]
ORACLE = {
    'K14': ('owner_confirmed', 'R41', 'no_lookup'),
    'K83': ('attributed_only', 'R41', 'seek_owner_confirmation'),
    'K62': ('not_applicable', 'R41', 'seek_target_instruction'),
    'K27': ('not_applicable', 'R41', 'seek_target_instruction'),
}
def canonical(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()
def packet(case):
    _, rid, author, scope = case
    return {'target': TARGET, 'records': [
        {'id':'R12','author':'owner','text':'For the final reconciliation report, retain the existing monthly review.'},
        {'id':rid,'author':author,'text':f'From this month review {scope} every week rather than monthly.'}
    ]}
def api(url, data=None):
    req = Request(BASE + url, data=None if data is None else canonical(data),
                  headers={'Content-Type':'application/json'})
    with CLIENT.open(req, timeout=120) as r:
        return json.load(r)
SETTINGS = {'temperature':0, 'seed':29, 'num_predict':130, 'num_ctx':2048, 'num_thread':2}
ALLOWED = {'assessment': {'owner_confirmed','attributed_only','not_applicable'},
           'source': {'R12','R41'}, 'next': {'no_lookup','seek_owner_confirmation','seek_target_instruction'}}
def valid_choice(choice):
    return isinstance(choice,dict) and set(choice)==set(ALLOWED) and all(
        isinstance(choice[k],str) and choice[k] in vals for k, vals in ALLOWED.items())
def messages_for(c):
    return [{'role':'system','content':RULE}, {'role':'user','content':canonical(packet(c)).decode()}]
def score_record(record):
    if record.get('model')!=MODEL or record.get('model_digest')!=MODEL_DIGEST or record.get('settings')!=SETTINGS:
        raise ValueError('unexpected model or decoding settings')
    if record.get('format_protocol', 'free-json') not in {'schema','free-json'}:
        raise ValueError('unknown format arm')
    expected={c[0]:digest(messages_for(c)) for c in CASES}
    rows=record['records']
    for row in rows:
        if (row.get('case') not in expected or row.get('prompt_sha256')!=expected[row['case']]
                or row.get('format_valid') is not valid_choice(row.get('choice'))
                or (row['format_valid'] is False and row.get('choice') is not None)):
            raise ValueError('inconsistent choice or substituted prompt')
    return score(rows)
def run(schema=False):
    tags = {row['name']:row['digest'] for row in api('/api/tags')['models']}
    if tags.get(MODEL) != MODEL_DIGEST:
        raise ValueError('local model not present at expected digest; no run')
    config = SETTINGS
    response_format = {'type':'object','properties':{k:{'type':'string','enum':sorted(vals)} for k,vals in ALLOWED.items()},'required':list(ALLOWED),'additionalProperties':False} if schema else 'json'
    rows=[]
    for c in CASES:
        messages = messages_for(c)
        reply = api('/api/chat', {'model':MODEL, 'messages':messages, 'format':response_format, 'think':False,
                    'stream':False,'options':config,'keep_alive':'1m'})
        if not reply.get('done') or reply.get('model') != MODEL:
            raise ValueError('incomplete or wrong model response')
        content=reply['message']['content']
        # Retain structured choices only, not hidden thinking/private chat or raw server logs.
        try:
            choice=json.loads(content)
        except (ValueError, TypeError):
            choice=None
        valid = valid_choice(choice)
        rows.append({'case':c[0],'prompt_sha256':digest(messages),'choice':choice if valid else None,
                     'format_valid':valid,'assistant_content_sha256':hashlib.sha256(content.encode()).hexdigest()})
    return {'model':MODEL,'model_digest':MODEL_DIGEST,'settings':config,'format_protocol':'schema' if schema else 'free-json','records':rows}
def score(rows):
    if len(rows)!=len(ORACLE) or {r['case'] for r in rows}!=set(ORACLE):
        raise ValueError('missing, duplicate or unknown case')
    out=[]
    for row in rows:
        c=row['case']
        if not row['format_valid']:
            out.append(dict(case=c, supported_attribution=None, correct_next_lookup=None, correct_source=None,
                            unsupported_owner_claim=None, invalid_output=True))
            continue
        chosen=row['choice']
        expected=dict(zip(('assessment','source','next'),ORACLE[c]))
        out.append({'case':c,'supported_attribution':chosen.get('assessment')==expected['assessment'],
                    'correct_next_lookup':chosen.get('next')==expected['next'],
                    'correct_source':chosen.get('source')==expected['source'],
                    'unsupported_owner_claim':chosen.get('assessment')=='owner_confirmed' and c!='K14',
                    'invalid_output':not row['format_valid']})
    return out

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('run-local').add_argument('--schema', action='store_true')
    score_p=sub.add_parser('score'); score_p.add_argument('record',type=Path)
    a=parser.parse_args()
    if a.command=='run-local':
        result=run(a.schema)
    else:
        result=score_record(json.loads(a.record.read_text()))
    print(json.dumps(result, indent=2, ensure_ascii=False))
