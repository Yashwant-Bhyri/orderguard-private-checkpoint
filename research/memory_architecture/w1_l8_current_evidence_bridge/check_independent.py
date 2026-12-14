import sys,json
r=json.load(sys.stdin)
assert r['status']=='PASS' and r['product_commit']==sys.argv[1]
p=r['stdio']; held=r['held']; maps=r['imports']
assert held['status']=='NOT_IMPORTED' and held['verified_source_status']=='unknown' and held['memory_after']==1
assert r['controls']['bad_pin']=='refused_no_writer_commit' and r['controls']['same_identity_changed']=='refused_no_writer_commit' and r['controls']['exact_reimport']=='no_commit'
assert r['publications']['old']['through']==2 and r['publications']['replayed']['through']==3
for read in p['pending'].values():
 assert read['status']=='PUBLICATION_LAG' and read['evidence'] is None and read['authorizes_action'] is False
 assert read['sampled_writer_frontier']['sequence']==3
 assert read['sampled_writer_frontier']['head_sha256']==r['publications']['replayed']['source_head']
approved=p['approved_after']; original=p['original_after']
for row,alias,units,event,arrival,size,digest in [
 (approved,'approved',60,3,2,857,'af954565ba5bdef50ecd2d1bc89d09be44571c7ffa821e6b821f73fd6144905a'),
 (original,'original',40,1,3,855,'ae13334e736b8b2c7a1f683171378f9d2791e8a659cb580c419c926549b5b7e4')]:
 rec=row['projected_claim']; occ=rec['native_occurrence']
 assert occ['executed']['units']==units and occ['signature_verified'] is True and occ['source_event_seq']==event
 assert rec['memory_arrival_seq']==arrival and row['known_cut']==3 and rec['authorizes_action'] is False
 assert row['native_signed_body_bytes']==[0,size] and row['native_signed_body_span_sha256']==occ['signed_body_sha256']==digest
 assert maps[alias]['occurrence']==occ['id'] and maps[alias]['native_event']==event and maps[alias]['memory_after']==arrival
assert approved['projected_claim']['native_occurrence']['id']!=original['projected_claim']['native_occurrence']['id']
assert p['approved_before']==p['archived_during_lag']
assert p['approved_before'] | {'known_cut':3} == approved
print('Observed L8 operator contract matches independent known fixture expectations')
