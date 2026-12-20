import plistlib as p, uuid, re, pathlib, copy, sys
from contextlib import contextmanager
root=pathlib.Path(__file__).resolve().parent
w=p.loads((root/'extracted/Shortcut.wflow').read_bytes())
old=w['WFWorkflowActions']
A=copy.deepcopy(old[:6]+old[10:34])
# Preserve tested text/URL input, clipboard fallback, regex and API actions.
for a in A:
 q=a['WFWorkflowActionParameters']
 if q.get('WFTextActionText')=='X Video Downloader':q['WFTextActionText']='X Capture v1.0'
 if q.get('WFTextActionText')=='Paste the link of an X (Twitter) post with a video':q['WFTextActionText']='请粘贴 X 帖子的分享链接'
 if q.get('WFTextActionText')=='That is not a valid X (Twitter) post link.':q['WFTextActionText']='未识别到有效 X 帖子链接，请从 X 分享帖子或复制链接后再运行。'
def uid():return str(uuid.uuid4()).upper()
def add(kind,**q):
 q.setdefault('UUID',uid())
 A.append(dict(WFWorkflowActionIdentifier='is.workflow.actions.'+kind,WFWorkflowActionParameters=q))
 return q['UUID']
def vr(name):return {'Type':'Variable','VariableName':name}
def out(id,name):return {'Type':'ActionOutput','OutputUUID':id,'OutputName':name}
def attach(v):return {'Value':vr(v) if isinstance(v,str) else v,'WFSerializationType':'WFTextTokenAttachment'}
def tok(*parts):
 s='';r={}
 for x in parts:
  if isinstance(x,dict):
   r['{%d, 1}'%(len(s.encode('utf-16-le'))//2)]=x;s+='\ufffc'
  else:s+=x
 return {'Value':{'string':s,'attachmentsByRange':r},'WFSerializationType':'WFTextTokenString'} if r else s
def put(name,ref):add('setvariable',WFInput=attach(ref),WFVariableName=name)
def tx(name,*parts):
 x=add('gettext',WFTextActionText=tok(*parts))
 if name:put(name,out(x,'Text'))
 return out(x,'Text')
def dv(src,key,dest=None,allkeys=False):
 q=dict(WFInput=attach(src),WFGetDictionaryValueType='All Keys' if allkeys else 'Value')
 if not allkeys:q['WFDictionaryKey']=key
 x=add('getvalueforkey',**q)
 v=out(x,'Dictionary Value')
 if dest:put(dest,v)
 return v
@contextmanager
def cond(name,condition='Has Any Value',strval=None):
 g=uid();params=dict(WFInput={'Type':'Variable','Variable':attach(name)},WFControlFlowMode=0,GroupingIdentifier=g,WFCondition=condition)
 if strval is not None:params['WFConditionalActionString']=strval
 add('conditional',**params)
 yield g
 add('conditional',WFControlFlowMode=2,GroupingIdentifier=g)
def alert(msg):add('alert',WFAlertActionTitle='X Capture',WFAlertActionMessage=msg,WFAlertActionCancelButtonShown=False)
def stop():add('exit')
def keys(src,dest):
 v=dv(src,'',allkeys=True)
 x=add('text.combine',text=attach(v),WFTextSeparator='New Lines')
 put(dest,out(x,'Combined Text'))
@contextmanager
def haskey(kvar,key):
 x=add('text.match',WFMatchTextPattern='(?m)^'+re.escape(key)+'$',WFMatchTextCaseSensitive=True,text=tok(vr(kvar)))
 put('key_match',out(x,'Matches'))
 with cond('key_match'):yield
@contextmanager
def loop(src):
 g=uid();add('repeat.each',GroupingIdentifier=g,WFControlFlowMode=0,WFInput=attach(src))
 yield
 add('repeat.each',GroupingIdentifier=g,WFControlFlowMode=2)
def extend_md(*parts):tx('md',vr('md'),*parts)
def append(name,ref):add('appendvariable',WFInput=attach(ref),WFVariableName=name)
