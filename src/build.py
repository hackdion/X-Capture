"""Three-destination iPhone variant. Load X Video Downloader.wflow; keep its URL, ID, request and dictionary output tokens."""
from pathlib import Path
from contextlib import contextmanager
import sys, re, plistlib as p
base=Path(__file__).with_name('helpers.py').read_text()
exec(base)
A=[]
title='X Capture v1.6'
w.update(WFWorkflowName=title,WFWorkflowTypes=['ActionExtension','WFWorkflowTypeShowInSearch'],WFWorkflowInputContentItemClasses=['WFURLContentItem'],WFWorkflowHasShortcutInputVariables=True)
w['WFWorkflowIcon']['WFWorkflowIconStartColor']=946986751
def action(kind,name,**params):return out(add(kind,**params),name)
def match(src,pattern,dest):
 put(dest,action('text.match','Matches',text=tok(vr(src)),WFMatchTextPattern=pattern,WFMatchTextCaseSensitive=False))
def textof(src,dest): put(dest,action('detect.text','Text',WFInput=attach(src)))
def downloaded(url):return action('downloadurl','Contents of URL',WFHTTPMethod='GET',WFURL=url)
def present(name):return cond(name,100)
def equals(name,value):return cond(name,4,value)
def require(name,msg):
 with cond(name,101):alert(msg);stop()
def asfile(src):
 ref=vr(src) if isinstance(src,str) else dict(src)
 ref['Aggrandizements']=[{'Type':'WFCoercionVariableAggrandizement','CoercionItemClass':'WFGenericFileContentItem'}]
 return ref
def encodefile(source,filename):
 enc=action('base64encode','Base64 Encoded',WFInput=attach(source),WFEncodeMode='Encode',WFBase64LineBreakMode='None')
 dec=action('base64encode','Base64 Encoded',WFInput=attach(enc),WFEncodeMode='Decode')
 return renamed(dec,filename)
def renamed(source,filename):
 return action('setitemname','Renamed Item',WFInput=attach(source),WFName=filename,WFDontIncludeFileExtension=False)
def stage(source,filename):
 return action('documentpicker.save','Saved File',WFInput=attach(asfile(source)),WFFileDestinationPath=tok('XCapture-v16/',vr(filename)),WFAskWhereToSave=False,WFSaveFileOverwrite=True)
def share(ref):
 add('share',WFInput=attach(asfile(ref)));stop()


# Start with the actual user template, omitting video messages and automatic clipboard access.
def original(*ids):
 for i in ids:A.append(copy.deepcopy(old[i]))
def params(i):return A[i]['WFWorkflowActionParameters']
def original_result(i,label):return out(old[i]['WFWorkflowActionParameters']['UUID'],label)
original(0,1,2,3,4,5,10,11,12,21,22)
params(0)['WFTextActionText']=title
params(2)['WFTextActionText']='粘贴一条 X 帖子链接'
params(4)['WFTextActionText']='只接收 X 链接，请勿把已导出的文件再次传入。'
put('source_text','pasted')
original(17)
match('source_text',r'(?i)^\s*https?://(?:(?:www|mobile)\.)?(?:x|twitter|fxtwitter|fixupx|vxtwitter)\.com/(?:[\w-]+/){0,2}status(?:es)?/\d{1,22}(?:[/?#][^\s]*)?\s*$','single_post')
with cond('single_post',101):original(26,27)
original(18,19,30,31)
require('tweet_id','未识别到帖子编号。')
opts=['预览并分享 JSON 给 AI','保存到 Obsidian · 自动命名','保存到文件 App · 单个 MD']
menu=uid()
add('choosefrommenu',GroupingIdentifier=menu,WFControlFlowMode=0,WFMenuItems=opts,WFMenuPrompt=title)
for i,mode in enumerate(['json','obsidian','files']):
 add('choosefrommenu',GroupingIdentifier=menu,WFControlFlowMode=1,WFMenuItemTitle=opts[i])
 tx('mode',mode)
add('choosefrommenu',GroupingIdentifier=menu,WFControlFlowMode=2)
original(32,33,34)
put('main',original_result(34,'Dictionary Value'))
require('main','无法取得公开帖子，请检查链接与网络。')
# Use local capture date and the first visible words of the post (safe for vault and Files).
def replace(src,pattern,sub,dest):
 put(dest,action('text.replace','Updated Text',WFInput=tok(vr(src)),WFReplaceTextFind=pattern,WFReplaceTextReplace=sub,WFReplaceTextRegularExpression=True,WFReplaceTextCaseSensitive=False))
dv('main','text','source_title')
replace('source_title',r'https?://\S+|[^\p{L}\p{N}]+','_','sane')
replace('sane',r'^_+|_+$','','plain')
match('plain',r'^[\p{L}\p{N}_]{1,24}','headline')
with cond('headline',101):tx('headline','X')
put('today',action('format.date','Formatted Date',WFDate=tok({'Type':'CurrentDate'}),WFDateFormatStyle='Custom',WFDateFormat='Custom',WFDateFormatString='yyyy-MM-dd',WFTimeFormatStyle='None'))
match('today',r'^\d{4}-\d{2}-\d{2}$','date_stamp')
with cond('date_stamp',101):
 dv('main','created_at','published')
 match('published',r'\d{4}$','pubyear')
 match('published',r'(?<=^\w{3} )\w{3} \d{1,2}','rawday')
 replace('rawday',r'\s+','-','pubday')
 tx('date_stamp',vr('pubyear'),'-',vr('pubday'))
tx('stem',vr('date_stamp'),'_',vr('headline'),'_',vr('tweet_id'))
with equals('mode','json'):
 textof(original_result(32,'Contents of URL'),'raw_json')
 require('raw_json','没有取得 JSON 数据。')
 tx('json_name',vr('stem'),'.json')
 put('saved_json',stage(encodefile('raw_json',tok(vr('json_name'))),'json_name'))
 require('saved_json','没有保存 JSON 文件，请检查文件权限。')
 put('checked_file',action('documentpicker.open','File',WFGetFilePath=tok('XCapture-v16/',vr('json_name')),WFShowFilePicker=False,WFFileErrorIfNotFound=False))
 require('checked_file','未能从“快捷指令/XCapture-v16”重新打开文件。')
 put('parsed',action('detect.dictionary','Dictionary',WFInput=attach('checked_file')))
 dv('parsed','tweet','checkpost')
 require('checkpost','JSON 缺少原帖数据，已停止分享。')
 dv('checkpost','id','check_id')
 match('check_id',tok('^',vr('tweet_id'),'$'),'valid_json')
 require('valid_json','读回的 JSON 帖子编号不一致，已停止分享。')
 add('previewdocument',WFInput=attach(asfile('checked_file')))
 stop()
# Collect local references only. A video is never visited or embedded.
def section(src,label):
 for k in ('text','created_at','url','author'):dv(src,k,'part_'+k)
 for k in ('name','screen_name'):dv('part_author',k,'user_'+k)
 tx('segment',label,vr('user_name'),' (@',vr('user_screen_name'),')\n\n',vr('part_created_at'),' · [查看原帖](',vr('part_url'),')\n\n',vr('part_text'),'\n')
 append('parts','segment')
 keys(src,'section_keys')
 with haskey('section_keys','media'):
  if src=='main':
   original(35);put('media',original_result(35,'Dictionary Value'))
  else:dv(src,'media','media')
  with present('media'):
   keys('media','media_keys')
   with haskey('media_keys','all'):
    if src=='main':original(36,37)
    else:dv('media','all','media_items')
    with present('media_items'):
     with loop('media_items'):
      put('first_media',vr('Repeat Item'))
      if src=='main':
       original(50);put('link',original_result(50,'Dictionary Value'))
      else:dv('first_media','url','link')
      match('link',r'^https://pbs\.twimg\.com/[^\s]+$','image_url')
      with present('image_url'):
       dv('first_media','id','image_id')
       match('image_id',r'^\d{1,24}$','valid_id')
       require('valid_id','图片缺少可靠编号，未完成离线保存。')
       if src=='main':
        original(56)
        params(-1)['WFURL']=tok(vr('link'))
        put('data',original_result(56,'Contents of URL'))
       else:put('data',downloaded(tok(vr('link'))))
       require('data','未下载到图片，未执行保存。')
       image=action('image.convert','Converted Image',WFInput=attach('data'),WFImageFormat='JPEG',WFImageQuality=0.95,WFPreserveMetadata=False)
       put('jpg',image)
       require('jpg','图片转换失败，未执行保存。')
       put('b64',action('base64encode','Base64 Encoded',WFInput=attach('jpg'),WFEncodeMode='Encode',WFBase64LineBreakMode='None'))
       require('b64','无法将图片写入离线笔记。')
       tx('inline','\n<img alt="图片 ',vr('valid_id'),'" src="data:image/jpeg;base64,',vr('b64'),'">\n')
       append('parts','inline')
section('main','## ')
with haskey('section_keys','quote'):
 dv('main','quote','quoted')
 with present('quoted'):section('quoted','\n## 引用帖 · ')
put('md',action('text.combine','Combined Text',text=attach('parts'),WFTextSeparator='New Lines'))
tx('note_name',vr('stem'),'.md')
tx('single',vr('md'),'\n')
with equals('mode','obsidian'):
 folderMenu=uid()
 destinations=['X Capture','知识库默认目录','指定其他库内目录…']
 add('choosefrommenu',GroupingIdentifier=folderMenu,WFControlFlowMode=0,WFMenuItems=destinations,WFMenuPrompt=tok('保存到 obsidian-iCloud\n',vr('note_name'),'\n图文将通过本机剪贴板传入'))
 for idx,opt in enumerate(destinations):
  add('choosefrommenu',GroupingIdentifier=folderMenu,WFControlFlowMode=1,WFMenuItemTitle=opt)
  if idx==0:tx('target','file=X%20Capture%2F',vr('stem'))
  if idx==1:tx('target','name=',vr('stem'))
  if idx==2:
   put('folder',action('ask','Provided Input',WFInputType='Text',WFAskActionPrompt='输入库内文件夹，例如 资料/X 收藏'))
   require('folder','没有填写文件夹，已停止。')
   replace('folder',r'^\s+|\s+$|^/+|/+$','','cleanFolder')
   match('cleanFolder',r"^(?!.*(?:^|/)\.{1,2}(?:/|$))(?!.*//)[\p{L}\p{N}\p{M} _().,。·（）\-\/]{1,190}$",'legalFolder')
   require('legalFolder','请使用库内相对路径，文件夹之间用 / 分隔。')
   put('encodedFolder',action('urlencode','URL Encoded Text',WFInput=attach('cleanFolder'),WFEncodeMode='Encode'))
   require('encodedFolder','未取得文件夹路径，已停止。')
   tx('target','file=',vr('encodedFolder'),'%2F',vr('stem'))
 add('choosefrommenu',GroupingIdentifier=folderMenu,WFControlFlowMode=2)
 require('target','未选择位置。')
 put('obsurl',action('url','URL',WFURLActionURL=tok('obsidian://new?vault=obsidian-iCloud&clipboard=true&',vr('target'))))
 require('obsurl','无法生成 Obsidian 链接。')
 add('setclipboard',WFInput=attach('single'),WFLocalOnly=True)
 add('openurl',WFInput=attach('obsurl'))
 stop()
put('offline_note',encodefile('single',tok(vr('note_name'))))
require('offline_note','生成离线笔记失败。')
add('documentpicker.save',WFInput=attach(asfile('offline_note')),WFAskWhereToSave=True,WFSaveFileOverwrite=False)
stop()
w['WFWorkflowActions']=A
for a in A:
 q=a['WFWorkflowActionParameters']
 if 'WFCondition' in q:q['WFCondition']={'Has Any Value':100,'Does Not Have Any Value':101}.get(q['WFCondition'],q['WFCondition'])
ids=set()
groups=[]
def visit(o):
 if isinstance(o,list):
  for v in o:visit(v)
 if isinstance(o,dict):
  if o.get('Type')=='ActionOutput':assert o['OutputUUID'] in ids,o
  for v in o.values():visit(v)
for a in A:
 q=a['WFWorkflowActionParameters']
 visit(q)
 assert q['UUID'] not in ids
 ids.add(q['UUID'])
 if 'WFCondition' in q:assert q['WFCondition'] in (4,100,101)
 if 'GroupingIdentifier' in q:
  g=q['GroupingIdentifier']
  if q['WFControlFlowMode']==0:groups.append(g)
  elif q['WFControlFlowMode']==1:assert groups[-1]==g
  else:assert groups.pop()==g
assert not groups
dist=Path(__file__).resolve().parents[1]/'dist'
dist.mkdir(exist_ok=True)
(dist/(title+' unsigned.shortcut')).write_bytes(p.dumps(w,fmt=p.FMT_BINARY))
print(title,len(A),'actions; reused template UUIDs:',len(set(ids)&{x['WFWorkflowActionParameters']['UUID'] for x in old}))
