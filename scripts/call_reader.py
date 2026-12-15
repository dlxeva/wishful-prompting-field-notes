from html import escape
import datetime,json
from pathlib import Path
def render():
 data=json.loads((Path(__file__).resolve().parents[1]/'data/call.json').read_text())
 def pair(x):return '<span class="qcZh">'+escape(x[0])+'</span><span class="qcEn">'+escape(x[1])+'</span>'
 def link(v,t,label):return f'<a target="_blank" rel="noopener" href="https://www.youtube.com/watch?v={v}&amp;t={t}s">{escape(label)} ↗</a>'
 h="""<style>html[lang^=en] .qcZh,html:not([lang^=en]) .qcEn{display:none!important}#qcCall{margin:20px auto;border:1px solid #84796266;border-radius:16px;padding:clamp(14px,3vw,28px);background:#fffdf6;color:#262d29;line-height:1.65;overflow-wrap:anywhere}#qcCall h2{margin:.35em 0;font-size:clamp(21px,3vw,32px);line-height:1.3}#qcCall summary{cursor:pointer;font-weight:700;padding:10px 0;color:#115b50}#qcCall p{margin:.6em 0;max-width:78ch}#qcCall a{color:#125b51;text-decoration:underline;text-underline-offset:3px}#qcCall .qcRow{border-top:1px solid #dad7ca;padding:12px 0}#qcCall small{font-size:13px;color:#605c50}</style><section class="wrap" id="qcCall"><small>2026.12.15　/　"""
 h+=pair(['追踪研究 · 7 份新增字幕','Follow-up · 7 new caption tracks'])+'</small><h2>'+pair(['和土豆姐、Thariq 聊完，xQc 把什么留给了自己？','What did xQc keep in his own hands after talking to Lauren Tan and Thariq?'])+'</h2><p>'
 h+=pair(['车头翘起来，快翻了，游戏却替他稳住了。xQc 觉得最有意思的那一下没了。这次他多要了一样东西，给我一个面板，悬挂和加速度让我自己调。','The car was about to tip when the game steadied it. To xQc, that took the thrill out of the wheelie. He wanted one more thing this time, a panel to tune suspension and acceleration himself.'])+'</p><p>'
 h+=pair(['他以前就会要管理面板。通话后，面板从给自己加钱，变成了反复试手感、搭测试场景的工具。许愿时，连“下一次我想自己试什么”也可以说出来。','He had asked for admin controls before. After the call, the idea extended from granting cash to tuning game feel and setting up tests. A wish can include what you want to try yourself next.'])+'</p>'
 for i in [6,11,13]:
  a=data['observations'][i]
  h+=link(a['video'],a['second'],str(datetime.timedelta(seconds=a['second'])))+'　'
 h+='<details><summary>'+pair(['按时间看 15 个片段 · 通话前、中、后','Explore 15 moments before, during and after the call'])+'</summary>'
 for a in data['observations']:
  h+='<div class="qcRow"><b>'+pair(a['phase'])+'</b>　'+link(a['video'],a['second'],('G4' if a['video'].startswith('jNs') else 'G5')+' · '+str(datetime.timedelta(seconds=a['second'])))+'<p>'+pair(a['text'])+'</p></div>'
 h+='</details><details><summary>'+pair(['查看 7 条视频与重叠关系','View all 7 sources and overlaps'])+'</summary><p>'+pair(['按连续 8 个英文单词匹配字幕。重合仅表示有共同片段。G4 是上一期 Roblox 长版，G5 是本次 UE5 长版。','Matching runs of eight English words identify shared footage, not identical edits. G4 is the previous Roblox cut and G5 is the new UE5 cut.'])+'</p>'
 for v in data['videos']:
  h+='<div class="qcRow">'+link(v['id'],0,v['title'])+'<br><small>'+str(v['cues'])+pair([' 条字幕 · 与 '+v['overlap']+' 重合',' cues · overlaps '+v['overlap']] if v['overlap'] else [' 条字幕 · G5 长版',' cues · G5 long cut'])+'</small></div>'
 return h+'</details><small>'+pair(['依据英文自动字幕转述。两位嘉宾同场，无法逐句确认发言人。口述不代表已发送或实现，也无法证明变化由某一人造成。本次对照独立于下方 425 条原始索引。','Paraphrased from automatic captions. Guest voices are not reliably labeled. Speech cannot establish submission, implementation or individual causation. This supplement is separate from the original 425 entries.'])+'</small></section>'
