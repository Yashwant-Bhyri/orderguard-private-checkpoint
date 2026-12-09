"""Bounded research caller, not an OpenCode hook. Never puts source text in system control."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
import hashlib,json
HERE=Path(__file__).resolve().parent
FIX=HERE.parent/'w1_historical_evidence_read'/'fixture'
sha=lambda b:hashlib.sha256(b).hexdigest()
@dataclass(frozen=True)
class Enrollment:
    revision:str;scope:str;enrolled_at:int;last_valid:int;through:int;head:str;seen:str;logical_id:str;item:str
    db:Path;db_pin:str;policy:Path;policy_pin:str
V1=Enrollment('v1','A',100,110,25,'35a6c4f881bd4b1d2442797732b20ffb6a598b3133238df7ba2c113048868d64','2026-03-02T00:00:00Z','covenant-status','covenant-notice',FIX/'before.sqlite','3d287b797985190bb4fea82d6bbf8aa72d606c24b98ea80f928a2345665459df',FIX/'caller-pin.json','82d6467a54233ca7fb62c7e3e4f6bbd66d057e42679d824bf924f21dd904ee30')
V2=Enrollment('v2','A',120,130,26,'74c838473941741096b6730c4d87c12209aade1e3fb8f942ef829841d38dd468','2026-03-02T00:02:00Z','covenant-status','covenant-confirmed-notice',HERE/'source/v2.sqlite','2ac3a97919cbb3dfd7c72e4131aefb56a363fada1d9c880899e75e1a6eb31b83',HERE/'source/v2-policy.json','151b0129dfe1ad567d15455d236562950895b79d5a98fabeff59227affc208cc')
@dataclass(frozen=True)
class Binding:
    session:str;book:str;head:str;through:int;item:str;digest:str;bytes:int;native_call:str;native_part:str
def current_at(t:int)->Enrollment|None:
    # External trusted selection in this toy: fixed operator schedule, NOT a model/request choice;
    # UTC source time, native commit, and this hypothetical test clock are distinct.
    if type(t) is not int or t<100:return None
    return V1 if t<120 else V2
def source_wire(e,row):
    if not (row.get('status')=='reported_evidence' and row.get('scope')==e.scope and row.get('known_prefix')=={'seq':e.through,'hash':e.head} and row.get('seen_through')==e.seen and row.get('may_act') is False and len(row.get('items',[]))==1 and row['items'][0].get('id')==e.item):
        return None
    body=row['items'][0]['shown']
    return json.dumps(dict(kind='archived_source',id=e.item,scope=e.scope,known_through=e.through,head=e.head,may_act=False,display=body),ensure_ascii=False,separators=(',',':')).encode()

def pre_resume(*, stored:Binding, requested_book:str, tick:int, packet_budget:int,
               read:Callable, read_bound_native:Callable, launch:Callable):
    """No fallback to old pins, recency inference or truncation. Callbacks separate observation from dispatch."""
    e=current_at(tick)
    def result(status,**facts):return {'status':status,'tick':tick,'current_enrollment':e.revision if e else None,**facts}
    if not e or not (e.enrolled_at<=tick<=e.last_valid):return result('held_clock_not_current')
    if stored.book!=requested_book or requested_book!=e.scope:return result('held_wrong_book')
    if type(packet_budget) is not int or not 1<=packet_budget<=1024:return result('held_invalid_budget')
    code,data=read(e,requested_book);wire=source_wire(e,data) if code==0 else None
    if wire is None:return result('held_current_source_unavailable')
    facts={'current_head':e.head,'current_item':e.item,'current_wire_sha256':sha(wire),'current_wire_bytes':len(wire)}
    if len(wire)>packet_budget:return result('held_packet_overflow',budget=packet_budget,**facts)
    if (stored.head,stored.through,stored.item,stored.digest,stored.bytes)!=(e.head,e.through,e.item,sha(wire),len(wire)):
        return result('held_rebind_required',**facts)
    if not read_bound_native(stored):return result('held_native_session_evidence_unavailable',**facts)
    return result('resumed_exact_bound_session',actual_process=launch(stored.session),**facts)
