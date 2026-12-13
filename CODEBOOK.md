# How to read a row · 标注口径

| Field | Meaning | 中文 |
|---|---|---|
| observation_id | Video code and the start time in seconds padded to six digits. Keep the ID when citing this pilot. | 视频代号加六位起始秒。在本版内唯一。 |
| source_index | Row number in the broader working index. It can skip numbers. | 工作索引序号。允许跳号。 |
| video_code | Edited upload. See the video list in the README. | 对应公开剪辑，不能当成直播场次。 |
| spoken_at / spoken_url | Approximate start of the idea in the edit and a link to it. | 口述起点和秒链，可能有字幕偏移。 |
| review_at / review_url | Evidence checkpoint. Blank when only captions were used. | 复核点和秒链。仅有字幕时留空。 |
| evidence_type | Best supported status for this row at that checkpoint. | 本段在复核点可支持的状态。 |
| message_id | Video code plus M and the checkpoint in seconds. Shared only across ideas visible in one sent message. | 由视频代号和复核秒生成的分组标识。并非软件内部 ID，也不代表实际发送时间。 |
| summary_zh / summary_en | Paraphrase of one idea. | 一段意图的中英文转述。 |
| limitation_zh / limitation_en | What is uncertain or still untested. | 这段无法确认的部分。 |

## Evidence states · 证据状态

| Label | Interpretation | 中文 |
|---|---|---|
| sent_message | Content visible in a sent message. | 已发消息中可辨认。 |
| sent_with_reply | A sent request and a relevant assistant response are visible. Implementation remains open. | 已发且有相关回应，实现效果另核。 |
| omitted_from_message | The proposed idea was absent in the specific expanded message examined. | 指定消息展开后没见到这项，其他会话未知。 |
| speaker_withheld | Speaker says they will withhold the request. | 自述不发送。 |
| queued | Visible in the queue. Delivery unknown. | 在队列里，实际送达未知。 |
| input_only | Visible in an input field. | 只确认输入框里出现过。 |
| captions_only | Automatic captions only. | 仅依据自动字幕。 |

## Review protocol · 复核办法

Have two readers independently write down which ideas are visible together before comparing labels. If a pause lands on a transition, step through the adjacent second. Save competing readings and the timestamp that could resolve the difference. If the shot is illegible, mark it unresolved. A code change or a positive reaction alone cannot demonstrate the experience for a player.

复核时可请两位读者先各自记录同一条消息含有哪些意思，再对照分组。画面正好切换时，可前后逐帧看一秒。有分歧就保留两种解读和能化解分歧的时点。看不清就写待核。这里提供复核办法，尚未取得独立双人标注结果。

The manifest in the checker locks this pilot. A revised observation time or grouping needs a documented mapping from the old ID and a matching manifest update. 新版若改变时间或分组，请保留旧编号到新编号的对应关系，并同步校验清单。
