"""Bounded stderr stage observer; no raw diagnostic storage, file writes, sockets or action execution."""
import os,re,secrets,selectors,subprocess,time
from types import SimpleNamespace
STAGES=('guest_python_entered','boundary_started','boundary_passed','app_pins_checked','runtime_check_enter','runtime_check_return','asset_check_enter',*(f'asset_{i:02d}_ok' for i in range(1,10)),'assets_verified','import_entrypoint','torch_import_enter','torch_import_return','transformers_import_enter','transformers_import_return','device_check_enter','device_check_return','tokenizer_load_enter','tokenizer_load_return','tokenization_enter','tokenization_return','model_load_enter','model_load_return','generate_enter','generate_return','decode_enter','decode_return','model_helper_return','postcheck_passed','stdout_flushed')
HINTS=((b'Thread creation failed','native_thread_create_failed'),(b'std::bad_alloc','native_bad_alloc'),(b'std::length_error','native_length_error'),(b'Cannot allocate memory','allocator_error_text'),(b'Illegal instruction','illegal_instruction_text'),(b'Resource temporarily unavailable','temporarily_unavailable_text'),(b'Aborted','abort_text'))
def fresh():return secrets.token_hex(16)
class Stages:
    def __init__(self,nonce):
        if not re.fullmatch('[a-f0-9]{32}',nonce):raise ValueError('invalid stage binding')
        self.prefix=('OG_DEV_STAGE:'+nonce+':').encode();self.next=1;self.rows=[];self.hints=set();self.pending=b'';self.skip=False;self.gap=False;self.total=0
    def line(self,x):
        if x.startswith(self.prefix):
            a=x[len(self.prefix):].split(b':')
            if len(a)!=2 or not re.fullmatch(rb'[1-9][0-9]?',a[0]):return
            try:name=a[1].decode('ascii')
            except UnicodeError:return
            if name not in STAGES:return
            if int(a[0])!=self.next:self.gap=True;return
            if self.gap:return
            if name in self.rows or (self.rows and STAGES.index(name)<=STAGES.index(self.rows[-1])) or (not self.rows and name!=STAGES[0]):self.gap=True;return
            self.next+=1;self.rows.append(name);return
        for sig,kind in HINTS:
            if sig in x:self.hints.add(kind)
    def feed(self,raw):
        self.total+=len(raw)
        for i,part in enumerate(raw.split(b'\n')):
            if i:
                if not self.skip:self.line(self.pending)
                self.pending=b'';self.skip=False
            if not self.skip:
                if len(self.pending)+len(part)<=512:self.pending+=part
                else:self.pending=b'';self.skip=True
    def summary(self):
        return {'kind':'bounded_stage_observation_only','stages':self.rows,'last_stage':self.rows[-1] if self.rows else None,'sequence_invalid':self.gap,'stderr_bytes_discarded_after_parsing':self.total,'fixed_native_hint_classes':sorted(self.hints),'label':'A trusted marker indicates a point reached, not a successful model answer or the reason for a native abort.'}
def observe(cmd,*,nonce,timeout,pass_fds=(),env=None):
    w=Stages(nonce);out=bytearray();count=0;over=False;timed=False
    p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=pass_fds,env=env)
    sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,'out');sel.register(p.stderr,selectors.EVENT_READ,'err');deadline=time.monotonic()+timeout
    try:
        while sel.get_map():
            rem=deadline-time.monotonic()
            if rem<=0:
                if timed:break
                timed=True;p.kill();deadline=time.monotonic()+2;continue
            for key,_ in sel.select(min(rem,0.5)):
                chunk=os.read(key.fd,8192)
                if not chunk:sel.unregister(key.fileobj);continue
                if key.data=='err':w.feed(chunk)
                else:
                    count+=len(chunk)
                    if count>40000:over=True;out.clear()
                    elif not over:out.extend(chunk)
        try:rc=p.wait(timeout=max(0.1,deadline-time.monotonic()))
        except subprocess.TimeoutExpired:
            timed=True;p.kill();rc=p.wait(timeout=2)
        # Reject stderr's final incomplete line rather than treating a torn marker as complete.
        trace=w.summary();trace.update(stdout_bytes_observed=count,stdout_oversize_discarded=over,timed_out=timed,returncode=rc)
        return SimpleNamespace(returncode=rc,stdout=bytes(out) if not (rc or timed or over) else b'',trace=trace)
    finally:
        if p.poll() is None:p.kill();p.wait(timeout=2)
        sel.close();p.stdout.close();p.stderr.close()
