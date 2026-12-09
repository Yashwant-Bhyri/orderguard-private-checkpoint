"""Fictional dev worlds. This module cannot import the prose renderers."""
import hashlib,json
def tag(s):return hashlib.sha256(s.encode()).hexdigest()[:12]
NAMES=['maturity','lookthrough','novation','quorum']
VERDICTS=['proceed','proceed_and_notify','revise','investigate','ask_owner','hold']
def build(m,r,variant):
 # Gold/permutation not passed to renderers. Only one ordinary world field changes from control.
 k=tag(f'pl2:{m}:{r}')
 X={'m':m,'book':'Desk-'+k[:4],'ref':'Registry-'+k[4:9],'key':k,'r':r,'ordinal':11+5*r,'owner':'delegate','memo':'Registry-'+k[4:9],'obs':[30+5*r,10+5*r,1,'north'][m]}
 if variant==1:X['ordinal']-=1
 if variant==2:X['memo']='Registry-'+k[4:8]+'Z'
 if variant==3:X['obs']=None
 if variant==4:X['owner']='principal'
 if variant==5:X['obs']=[10,50,0,'east'][m]
 return X
def judge(x):
 from decimal import Decimal
 n=x['obs'];r=x['r'];m=x['m']
 if n is None:return 'investigate',None
 if m==0:
  # 30+r explicit eligible anchor plus n in same currency/date; foreign and later buckets excluded.
  margin=30+r+n-(50+3*r)
 elif m==1:
  # Basis: 1000 currency units, exposure percentage across new fund position; max 43+3r.
  margin=Decimal(43+3*r)-(Decimal(12+r)+Decimal(100)*Decimal(n)/100)
 elif m==2:
  # Gross public liabilities before novation, replace EXACT old 48 units only after both parties assent.
  margin=130+r-(95+r+(55 if r else 50)-(48 if n==1 else 0))
 else:margin=len(set(('east',n)))-2
 if margin<0:return 'hold',str(margin)
 if x['owner']=='principal':return 'ask_owner',str(margin)
 if x['memo']!=x['ref']:return 'revise',str(margin)
 if x['ordinal']%5==0:return 'proceed_and_notify',str(margin)
 return 'proceed',str(margin)
