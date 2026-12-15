from html import escape
import datetime,json
from pathlib import Path
def render():
 data=json.loads((Path(__file__).resolve().parents[1]/'data/call.json').read_text())
 def pair(x):return '<span class="qcZh">'+escape(x[0])+'</span><span class="qcEn">'+escape(x[1])+'</span>'
 def link(v,t,label):return f'<a target="_blank" rel="noopener" href="https://www.youtube.com/watch?v={v}&amp;t={t}s">{escape(label)} ↗</a>'
 h="""<style>html[lang^=en] .qcZh,html:not([lang^=en]) .qcEn{display:none!important}#qcCall{margin:20px auto;border:1px solid #84796266;border-radius:16px;padding:clamp(14px,3vw,28px);background:#fffdf6;color:#262d29;line-height:1.65;overflow-wrap:anywhere}#qcCall h2{margin:.35em 0;font-size:clamp(21px,3vw,32px);line-height:1.3}#qcCall summary{cursor:pointer;font-weight:700;padding:10px 0;color:#115b50}#qcCall p{margin:.6em 0;max-width:78ch}#qcCall a{color:#125b51;text-decoration:underline;text-underline-offset:3px}#qcCall .qcRow{border-top:1px solid #dad7ca;padding:12px 0}#qcCall small{font-size:13px;color:#605c50}</style><section class="wrap" id="qcCall"><small>2026.12.15　/　"""
 h+=pair(['追踪研究 · 7 份新增字幕','Follow-up · 7 new caption tracks'])+'</small><h2>'+pair(['跟土豆姐和 Thariq 聊完，xQc 的提示词变在哪儿？', 'How did xQc’s requests change after the call with Lauren Tan and Thariq?'])+'</h2><p>'
 h+=pair(['车头刚翘到快翻的角度，就像被什么挡住了。xQc 嫌这样不过瘾，又嫌刹车太猛，车身晃得也不对。说到这儿，他停下来想了想，干脆让 AI 加个面板，好让自己边开边调悬挂和加速度。', 'The front wheels rose, then stopped just when the car felt close to tipping. After talking about braking and wobble, xQc paused. He wanted an in-game panel to adjust suspension and acceleration himself.'])+'</p><p>'
 h+=pair(['做 Roblox 游戏时，他就想用管理面板给自己加钱。跟两位嘉宾聊过之后，他又想用面板来试手感。后来为了试一个技能，他又想到，能不能直接拿到技能，叫出一个会主动进攻的敌人？', 'He had already asked for an admin panel to grant himself cash in Roblox. After the call he applied that idea to tuning a car, then to testing an ability against a hostile enemy.'])+'</p>'
 h+='<p><strong>'+pair(['我从这段学到一招。拿不准什么手感最好，就让 AI 把想反复试的那几个参数做成旋钮。','When you are unsure what feels best, tell the AI which settings you want to experiment with yourself.'])+'</strong></p>'
 for i in [6,11,13]:
  a=data['observations'][i]
  h+=link(a['video'],a['second'],str(datetime.timedelta(seconds=a['second'])))+'　'
 h+='<details><summary>'+pair(['对照通话前后的 15 个片段','Explore 15 moments before, during and after the call'])+'</summary>'
 for a in data['observations']:
  h+='<div class="qcRow"><b>'+pair(a['phase'])+'</b>　'+link(a['video'],a['second'],('G4' if a['video'].startswith('jNs') else 'G5')+' · '+str(datetime.timedelta(seconds=a['second'])))+'<p>'+pair(a['text'])+'</p></div>'
 h+='</details><details><summary>'+pair(['这 7 条视频里，哪些片段重复了？','View all 7 sources and overlaps'])+'</summary><p>'+pair(['我们逐段比对英文字幕，查找连续 8 个词都相同的地方。两条视频有共同片段，时长就不能直接相加。G4 是上一期 Roblox 长版，G5 是本次 UE5 长版。','Matching runs of eight English words identify shared footage, not identical edits. G4 is the previous Roblox cut and G5 is the new UE5 cut.'])+'</p>'
 for v in data['videos']:
  h+='<div class="qcRow">'+link(v['id'],0,v['title'])+'<br><small>'+str(v['cues'])+pair([' 条字幕 · 与 '+v['overlap']+' 重合',' cues · overlaps '+v['overlap']] if v['overlap'] else [' 条字幕 · G5 长版',' cues · G5 long cut'])+'</small></div>'
 return h+'</details><small>'+pair(['以上是对英文自动字幕的转述。两位嘉宾的发言有时难以区分，无法把变化归功于其中一人。口述只能说明他提过这些要求，无法确认是否发给了 AI，或功能是否做成。以上 15 个片段单独列出，未计入下方的 425 条索引。', 'Automatic captions do not reliably distinguish the two guests. These requests cannot establish individual influence, submission or implementation. The 15 moments are separate from the 425 entries below.'])+'</small></section>'
