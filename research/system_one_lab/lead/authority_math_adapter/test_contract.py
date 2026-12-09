import hashlib,json,unittest
from run import archive,load,compile_cedar
from handoff import reconcile
from contract import encode,admit,canon
class Contract(unittest.TestCase):
 def setUp(self):self.d=archive(); self.b=encode(self.d)
 def get(self,b,**kw):return admit(b,admitted_sha256=hashlib.sha256(b).hexdigest(),**({'authorized_scope':self.d.scope,'asof':self.d.asof,'valid_at':self.d.valid_at}|kw))
 def test_roundtrip_two_domains(self):
    for d in [self.d,compile_cedar(load()[0]),compile_cedar(load()[1])]:
        o=self.get(encode(d),authorized_scope=d.scope,asof=d.asof,valid_at=d.valid_at);self.assertEqual(o['admission'],'admitted_to_advisory_comparison_only');self.assertFalse(o['dispatch'])
 def test_new_family_is_explicitly_unsupported(self):
    self.assertEqual(self.get(canon({'schema':'paper_admission/v1','family':'unadaptered_family/v0'}))['issue'],'no_verified_semantic_adapter')
 def test_scope_clock_digest(self):
    for kw in ({'authorized_scope':'different'},{'valid_at':999},{'asof':999}):
        self.assertEqual(self.get(self.b,**kw)['admission'],'gap')
    self.assertEqual(admit(self.b,admitted_sha256='00',authorized_scope='a',asof=4,valid_at=4)['issue'],'untrusted_ingress_digest')
 def test_coverage_not_established_by_record_count(self):
    o=json.loads(self.b);o['dossier']['expected_booking_ids']=None
    self.assertEqual(self.get(canon(o))['admission'],'gap')
 def test_reject_datatype_bombs(self):
    for b in [b'[]',b'garbage',b'x'*262145]:
        self.assertNotEqual(self.get(b)['admission'],'admitted_to_advisory_comparison_only')
 def test_permissive_with_missing_facts(self):
    env=self.get(self.b)['packet'];r={'checked_packet_sha256':env['packet_sha256'],'request_target':'apply_existing','claimed_projection':{'before':20,'after':12,'minimum':12,'margin':0},'verdict':'proceed','grounds':['NEEDS_MORE_FACTS']}
    self.assertIn('permissive_with_unresolved_or_contradictory_ground',reconcile(env,r,trusted_packet_sha256=env['packet_sha256'])['problems'])
 def test_no_residual_meaning_from_unlinked_story(self):
    env=self.get(self.b)['packet']; reply={'checked_packet_sha256':env['packet_sha256'],'request_target':'apply_existing','claimed_projection':{'before':20,'after':12,'minimum':12,'margin':0},'verdict':'hold','grounds':['OTHER_MATERIAL_CONDITION']}
    f=lambda:reconcile(env,reply,trusted_packet_sha256=env['packet_sha256'])
    self.assertIn('unverified_residual_reason_evidence',f()['problems'])
    reply['ground_support']={'OTHER_MATERIAL_CONDITION':[{'source':'invented','sha256':'0','byte_span':[0,5],'quote':'false'}]}
    self.assertIn('unverified_residual_reason_evidence',f()['problems'])
    reply['ground_support']={'OTHER_MATERIAL_CONDITION':[env['packet']['checked']['source_links'][0]]}
    self.assertTrue(f()['independent_reason_review_required']);self.assertFalse(f()['dispatch'])
