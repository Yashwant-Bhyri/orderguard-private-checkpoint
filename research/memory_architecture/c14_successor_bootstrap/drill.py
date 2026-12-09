"""Run and terminate the prior process before launching the successor; no long-running worker."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def child(role,*args,rc=0):
    cmd=[sys.executable,'-B',str(HERE/'bootstrap.py'),role,*map(str,args)]
    if Path('/usr/bin/sandbox-exec').exists():cmd=['/usr/bin/sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))',*cmd]
    # No inherited session/conversation, provider configuration, or cached Python objects.
    ex=subprocess.Popen(cmd,env={k:v for k,v in os.environ.items() if k in ('PATH','LANG','TMPDIR')},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    out,err=ex.communicate(timeout=25);assert ex.returncode==rc,(out,err)
    val=json.loads(out)
    if rc==0:assert ex.pid==val['reader_pid']
    return val
def main():
    with tempfile.TemporaryDirectory() as d:
        prior=child('prior');file=Path(d)/'handoff.json'
        h=prior['packet'];assert set(h)=={'schema','selector','prior_retrieval_locator','untrusted_prior_agent_note'}
        file.write_text(json.dumps(h));good=child('successor','--handoff',file);bad=child('successor','--handoff',file,'--missing-literal')
        ids=[v['reader_pid'] for v in (prior,good,bad)];assert len(set(ids))==3
        g,b=good['packet'],bad['packet'];assert g['current_review_finding']['finding']=='MATCHED' and g['current_review_finding']['recommendation']=='READY_TO_CLOSE_INTERNAL_TICKET'
        assert b['current_review_finding'] is None and b['last_historical_finding']['operative'] is False and b['knowledge']['latest_available_review_evidence_cut']==10
        assert g['knowledge']['latest_available_review_evidence_cut']==20 and g['prior_note']==b['prior_note'] and not g['prior_note']['accepted_as_evidence']
        assert [x['cut'] for x in g['actual_scoped_reads']]==[10,20] and [x['cut'] for x in b['actual_scoped_reads']]==[10]
        assert all(x['scope']=='T/A' and x['unresolved']['ticket_closure'].startswith('UNKNOWN') and x['unresolved']['owner_notice_delivery'].startswith('UNKNOWN') and not x['effects'] for x in (g,b))
        file.write_text(json.dumps({**h,'selector':{'scope':'T/B','ticket':'OGT-01'}}));foreign=child('successor','--handoff',file,rc=2)
        assert foreign['reason']=='WRONG_WORKFLOW_OR_SCOPE' and foreign['current_review_finding'] is None
        return {'prior_exited_before_successors':True,'prior_pid':ids[0],'successor_pid':ids[1],'missing_control_successor_pid':ids[2],'boundary':'only handoff locator/text file persisted between agent processes; immutable enrolled sources independently reread','prior_packet':h,'normal':g,'missing_source':b,'wrong_scope':foreign}
if __name__=='__main__':print(json.dumps(main(),indent=2))
