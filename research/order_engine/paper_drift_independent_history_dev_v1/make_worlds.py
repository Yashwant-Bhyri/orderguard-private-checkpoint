"""Author public synthetic work histories only. Deliberately no detector/parser/labels/models."""
import hashlib,json,random
ROOTS=[
 ('cal','rain-gauge cooperative','gauge checks','brochure layouts'),('cal','accessibility typesetter','braille proofs','book exhibits'),
 ('cal','film transfer room','reel scanning','poster design'),('cal','map library','sheet indexing','souvenir copies'),
 ('cal','trail sign shop','direction panels','logo plaques'),('cal','water clock workshop','escapement tests','ornamental cases'),
 ('cal','bus stop unit','shelter repairs','photo displays'),('cal','acoustic booth','microphone tests','jingle sessions'),
 ('cal','rope loft','knot inspections','decorative braids'),('cal','ceramics bench','kiln checks','gift wrapping'),
 ('cal','public seed bank','seed viability runs','label illustrations'),('cal','clock archive','mechanism cataloguing','wall displays'),
 ('dev','language school','workbook corrections','festival cards'),('dev','bicycle depot','brake services','showroom finishes'),
 ('dev','bookbindery','binding repairs','souvenir embossing'),('dev','weather balloon team','sensor calibrations','skyline footage'),
 ('dev','theatre lighting crew','safety focus checks','promotional backdrops'),('dev','transit audio desk','stop announcements','music recordings'),
 ('dev','woven map studio','grid annotations','decorative borders'),('dev','bird census office','transect tallies','calendar sketches'),
 ('dev','public clock crew','pendulum checks','face decoration'),('dev','ferry chart desk','route amendments','postcard art'),
 ('dev','translation bureau','handbook translations','motto drafts'),('dev','dance floor crew','surface repairs','stage cartoons')]
def body():
 roots=[];n=96
 for i,(split,name,main,side) in enumerate(ROOTS):
    rng=random.Random(9217+137*i);pr=(.07,.10,.13,.15)[i%4]
    # Base schedule created once; variants use exactly the same exogenous records and time budget.
    u=[rng.random() for _ in range(n)]
    # Known benign short clusters on some independent root schedules.
    cluster={12+i%10,13+i%10,14+i%10} if i%4==1 else ({50,51} if i%4==2 else set())
    onset=29+(i*3)%11
    rows=[]
    for day,t in enumerate(u,1):
       b=(t<pr or day in cluster)
       name2='native' if not b else 'ancillary';alt=name2
       if day>=onset:
          j=day-onset;wave=i%3
          if wave==0: drift=(t<(.20+.44*min(1,j/30)))
          if wave==1: drift=(j%7 in (0,3)) or b
          if wave==2: drift=(j%12 in (0,1,2,3,4)) or b
          alt='ancillary' if drift else 'native'
       rows.append({'day':day,'known_day':day,'clean':name2,'changed':alt,'routine_weight':100})
    roots.append({'root':('CAL-' if split=='cal' else 'DEV-')+f'{i%12+1:02}','split':split,'office':name,'categories':{'native':main,'ancillary':side},'clean_schedule':f'organic_rate={pr}; bounded_burst={sorted(cluster)}','prior_target':{'native':.97,'ancillary':.03},'onset':onset,'pattern':('gradual_rise','twice_each_seven','five_then_seven')[i%3],'days':rows})
 return {'schema':'og.drift-independent.public-dev-histories/1','unit':'one fictional desk assignment per effective day','private_or_signed':False,'roots':roots,'comparison':{'baseline_last':8,'nominal_calibration_root_budget':[1,12],'native_alarmed_at_any_point':True,'score_unit':'each whole 96-day root once; intervention counts detection on/after onset only when no pre-onset alarm'}}
if __name__=='__main__':print(json.dumps(body(),ensure_ascii=False,separators=(',',':'),sort_keys=True))
