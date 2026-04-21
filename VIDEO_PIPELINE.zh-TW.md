# Daily English with Winnie and Aster 影片生成流程說明

這份文件用繁體中文整理目前的影片生成流程，方便之後查看、交接，或開新對話視窗時快速理解目前專案是怎麼運作的。

## 總覽

目前這套流程會產出：

- 一支長版英文對話影片
- 一支 Shorts 單字短片
- 英文字幕
- YouTube 標題、描述、標籤
- 一個可上傳到 YouTube 的成品資料夾

目前頻道名稱：

```text
Daily English with Winnie and Aster
```

固定角色：

- `Winnie`：女生角色
- `Aster`：男生角色

## 目前使用的工具

| 項目 | 目前使用方式 |
|---|---|
| 影片腳本 | Codex + 本地 Python 規則 |
| 配音 | `edge-tts` |
| 字幕 | 本地 Python 產生 `.srt`，再燒進影片 |
| 背景圖 / 封面圖 | 使用者手動用瀏覽器版 ChatGPT 生圖 |
| 影片合成 | `moviepy` + `ffmpeg` |
| YouTube 上傳 | 使用者手動上傳到 YouTube Studio |

## 1. 腳本生成

腳本是由本地專案裡的 Python 程式產生。

專案位置：

```text
C:\Users\insta\Desktop\codex\daily_english_video
```

主要腳本邏輯在：

```text
daily_english_video\script_generator.py
```

它會產生：

- 長版英文對話腳本
- Shorts 單字腳本
- 固定片頭
- 結尾引導
- YouTube 標題
- YouTube 描述
- YouTube tags

目前長片風格：

- 自然日常英文
- 常用單字
- 實用對話
- 題材可以結合近期熱門話題
- 固定由 Winnie 和 Aster 對話

目前 Shorts 格式：

- 英文單字
- 英文解釋
- 英文例句

例如：

```text
itinerary
a plan for the places you will visit and the things you will do on a trip
We made a simple itinerary for our spring trip.
```

## 2. 配音

目前配音使用：

```text
edge-tts
```

目前聲音設定：

- Winnie：`en-US-JennyNeural`
- Aster：`en-US-GuyNeural`

配音程式在：

```text
daily_english_video\voice_provider.py
```

流程是：

1. 每一句台詞各自產生一個音檔。
2. 依序把音檔接起來。
3. 產生長片和 Shorts 的混音檔。

生成的音檔包括：

```text
dialogue_mix.mp3
short_dialogue_mix.mp3
```

目前限制：

- 聲音品質可用，但還不是高情感真人感配音。
- 未來可以升級成 ElevenLabs、OpenAI TTS、Azure Neural TTS 或其他商用 TTS。

## 3. 字幕

字幕是本地 Python 產生的，不是 YouTube 自動字幕。

流程是：

1. 先產生每一句台詞的配音音檔。
2. 讀取每句音檔長度。
3. 根據音檔長度建立字幕時間軸。
4. 輸出 `.srt` 字幕檔。
5. 影片合成時把字幕卡燒進影片裡。

生成的字幕檔：

```text
subtitles.srt
short_subtitles.srt
```

字幕渲染程式在：

```text
daily_english_video\render.py
```

目前字幕規則：

- 長片使用英文字幕。
- Shorts 使用英文字幕。
- 片頭不能太長，避免字幕卡塞不下或漏字。

## 4. 背景圖 / 封面圖

目前圖片不是由本地流程自動生成，而是使用者手動在瀏覽器版 ChatGPT 生圖。

目前流程：

1. Codex 提供生圖 prompt。
2. 使用者把 prompt 貼到瀏覽器版 ChatGPT 圖像生成。
3. 使用者下載圖片。
4. 使用者提供圖片本機路徑給 Codex。
5. 影片生成流程把這張圖當成背景圖。

範例圖片路徑：

```text
C:\Users\insta\Downloads\ChatGPT Image 2026年4月3日 下午08_18_38.png
```

生圖 prompt 模板存在：

```text
C:\Users\insta\.codex\skills\daily-english-conversations-video\references\scene-prompts.md
```

目前限制：

- Codex 不能直接操控使用者的瀏覽器。
- 目前圖片生成還沒有接 API，所以需要使用者手動下載圖片。

未來可升級：

- 接圖像生成 API，讓 Codex 直接產圖，不需要手動下載。

## 5. 影片合成

影片合成目前在本機進行，使用：

```text
moviepy
ffmpeg
```

渲染程式在：

```text
daily_english_video\render.py
```

渲染時會把以下素材合成：

- 背景圖
- 混合後的配音音檔
- 燒進影片的字幕卡

輸出的影片檔：

```text
final_video.mp4
short_video.mp4
```

目前輸出格式：

- 長片：`1280x720`
- Shorts：`1080x1920`

目前限制：

- 10 分鐘影片加上大量字幕卡時，本機渲染會比較慢。

未來可升級：

- 優化字幕渲染流程。
- 改用更快的 FFmpeg 字幕燒錄方式。
- 把渲染移到 Colab 或雲端機器。

## 6. YouTube 上傳

目前 YouTube 上傳方式是：

```text
使用者手動透過 YouTube Studio 上傳
```

專案裡已經有 YouTube API 上傳骨架：

```text
daily_english_video\youtube.py
```

但目前還沒有正式啟用自動上傳，因為需要：

- Google Cloud 專案
- 啟用 YouTube Data API v3
- OAuth client secret JSON
- 第一次人工 OAuth 授權
- 可能需要 Google Cloud 付款資訊驗證

如果之後啟用，憑證預期放在：

```text
C:\Users\insta\Desktop\codex\config\youtube_client_secret.json
```

目前建議：

- 先維持手動上傳。
- 等影片格式和頻道方向穩定後，再考慮自動上傳。

## 7. 輸出資料夾結構

完成的影片會放在：

```text
C:\Users\insta\Desktop\codex\outputs\ready_for_youtube
```

每集資料夾命名格式：

```text
<episode-id>-<topic-slug>
```

範例：

```text
20260404-030049-planning-a-spring-trip-with-ai
```

一般會包含這些檔案：

```text
background.png
dialogue_mix.mp3
episode_manifest.yaml
final_video.mp4
script.json
short_background.png
short_dialogue_mix.mp3
short_script.json
short_subtitles.srt
short_video.mp4
subtitles.srt
```

其中最重要的是：

- `final_video.mp4`：長片
- `short_video.mp4`：Shorts
- `episode_manifest.yaml`：影片標題、描述、tags、檔案路徑等資訊
- `script.json`：長片腳本
- `short_script.json`：Shorts 腳本

## 8. Skill 記憶

這個專案的固定規格已經寫成 Codex skill：

```text
C:\Users\insta\.codex\skills\daily-english-conversations-video\SKILL.md
```

這個 skill 記錄：

- 頻道名稱
- 角色名稱
- 寫作偏好
- Shorts 格式
- 場景圖 prompt 規則
- 輸出檢查清單
- 最近的使用者回饋

之後開新對話時，可以這樣說：

```text
Use the daily-english-conversations-video skill to generate the next episode.
```

或用中文說：

```text
使用 daily-english-conversations-video skill 幫我做下一支影片。
```

## 目前已記錄的偏好

- 片頭要簡短，避免字幕塞不下。
- 避免字幕漏字或顯示不完整。
- 長片要使用自然日常英文。
- 長片結尾要加簡短收尾與訂閱引導。
- 注意用字、大小寫和格式，例如 `AI` 要大寫。
- Shorts 格式固定為：
  - 英文單字
  - 英文解釋
  - 英文例句

## 目前仍需手動的部分

目前使用者仍需要手動處理：

1. 在瀏覽器版 ChatGPT 生成場景圖片。
2. 下載圖片。
3. 提供圖片路徑給 Codex。
4. 手動上傳長片和 Shorts 到 YouTube Studio。
5. 手動發布影片。

## 未來可改進方向

- 用 API 自動生成圖片。
- 升級成更高情感的配音服務。
- 加速影片渲染。
- 加入自動品質檢查。
- 啟用 YouTube API 自動上傳。
- 每集生成前自動查熱門題材。
