# 製片與參數手冊

[回首頁](../README.md) · [安裝與帳號](INSTALL.md) · [排錯](OPERATIONS.md)

## 1. 只給主題與背景資料

在 Codex 開啟專案根目錄，開新對話。貼文字、附 PDF、提供公開網址，或自行建立 inputs 資料夾放檔案。指出最重要的頁面、哪些資料可以外送，以及希望觀眾看完會做什麼。來源有衝突時，可指定以哪一份為準。

```text
$ai-video-studio
主題：怎麼讀懂一張降雨機率圖？
資料：附件 PDF 第 4 到 7 頁，以及 inputs/notes.txt。
```

有特定需求時，可一次補充下列條件。

```text
給高中生看，精確 60 秒，繁體中文字幕。
用一個通勤情境開場，做一張時間線與一張比較圖。
旁白用 Fola，像台灣老師在課後解答問題，數字放慢。
開場用雨天街景，後半用氣象圖解。只用附件裡的數字。
可將公開講稿交給 Claude 審核，雲端只用內含額度。
完成後請給我 MP4、封面、字幕與來源。
```

Codex 負責閱讀資料、撰稿、審核、分鏡、操作生成工具與驗收。本機命令列從結構化分鏡和素材開始。若使用環境缺少瀏覽器控制，可以自行下載配音，再請 Codex 接續。

## 2. 用自然語言調整聲音

| 需求 | 可以直接對 Codex 說 | 生效位置 |
|---|---|---|
| 換聲線 | 「在語音清單試聽兩個可用聲音，選偏低沉的那一個」或指定清單中的精確名稱 | Google AI Studio 的 Speaker |
| 台灣口音 | 「用台北日常對話的節奏，減少兒化，像跟同事說明」 | Style 與台灣口語稿 |
| 語速 | 「每分鐘約 220 字，數字慢一點，問句後留半拍」 | Style、標點和稿長 |
| 情緒 | 「開場帶點好奇，中段平穩，結尾收得乾淨」 | Style |
| 英文與縮寫 | 「字幕寫 AI，旁白分開念 A I」 | 每幕 spoken |
| 固定主持感 | 「沿用上次的模型、聲線、風格與發音表」 | 沿用 speaker.json、direction.txt 與讀音規則 |
| 本機聲線 | 「使用 macOS Meijia，速度 165」 | build 的 --local-voice、--voice、--rate |

聲線控制音色，風格指示影響節奏和口音，實際結果會隨模型而變。先用含數字、英文與問句的一小段試音。整篇一次配音通常較容易維持聲音一致。長片分段時沿用相同設定，把音檔依序接成一份 WAV 再對時。

## 3. 手動製片或接續自動流程

以下命令均在專案根目錄執行。目錄名稱可自行替換。

```sh
./studio init episodes/my-video
open -e episodes/my-video/plan.json
./studio build episodes/my-video --prepare
```

修改 JSON 並儲存後再執行 prepare。它會檢查分鏡並生成四份交接檔。

| 檔案 | 使用方式 |
|---|---|
| speech.txt | 貼到語音工作台的台詞欄 |
| direction.txt | 貼到 Style。包含預設台灣口語指示及本集補充 |
| speaker.json | 在工作台選擇指定模型與聲線。Codex 自動模式會依此操作 |
| art-prompts.json | 每個代號對應一段生圖描述。用內建生圖或自己的授權照片 |

將配音存為本集的 `narration.wav`，圖片放在同一層，例如 `desk.png`。建議 16:9，主體靠右，左半部留給標題。可用 FFmpeg 轉換其他錄音格式。

```sh
ffmpeg -i recording.m4a -ar 24000 -ac 1 episodes/my-video/narration.wav
./studio build episodes/my-video --preview
./studio build episodes/my-video
```

更改 speaker.json、direction.txt 或圖像描述後，請更新來源 plan.json 並重新生成相關素材。每次 prepare 或 build 會從計畫重寫交接檔。已錄好的 WAV 會保留原本的音色。重新配音後再執行 build，就會依新聲音重新對時。

### 把 API 配音接回製片流程

若要從自己的程式自動產生旁白，先依安裝手冊設定 Free Tier 專案和金鑰。完成分鏡後，執行 `./studio build episodes/my-video --prepare`。把產生的 `speech.txt` 當作 Gemini TTS 的台詞，將 `direction.txt` 的台灣華語和語氣要求放在風格設定。可從 Google 的單人配音範例開始，挑選帳戶可用的模型和聲線，將輸出存為 WAV 音檔。[金鑰與費用設定](INSTALL.md#用-api-金鑰自行產生配音選配) · [Gemini TTS 單人配音範例](https://aistudio.google.com/docs/speech-generation#single-speaker)

把音檔存為 `episodes/my-video/narration.wav`，放在 `plan.json` 同一層。如果這一集已有手調過的 `timings.json`，先備份並移出本集目錄，讓程式用新配音重新對時。使用這份 WAV 時直接執行以下指令。背景若也要走本機圖形，可另外加上 `--local-art`。

```sh
./studio build episodes/my-video --preview
./studio build episodes/my-video
```

### 全部命令列選項

| 命令或參數 | 用途 |
|---|---|
| `./studio doctor` | 檢查 Python、工具路徑、編碼器與字型 |
| `./studio init 目錄` | 建立新目錄與最小模板。已存在的目錄會受到保護 |
| `./studio build 目錄` | 產生新版本，最後印出 MP4 路徑 |
| `--prepare` | 只準備文稿與生成設定，優先於其他模式 |
| `--preview` | 使用素材完成對時、字幕、封面與分鏡拼圖，略過 MP4 編碼 |
| `--model base` 或 `--model small` | 本機 Whisper 辨識模型，預設 base。small 較耗時且需另下載 |
| `--local-voice` | 用 macOS say 朗讀 speech.txt |
| `--voice Meijia` | 本機聲線，預設 Meijia。執行 `say -v '?'` 列出可用名稱，含空格時加引號 |
| `--rate 165` | 本機 say 語速，正整數，省略時用系統預設。中文實際字速請試聽 |
| `--local-art` | 找不到指定 PNG 時自動畫深色圖形背景。已有圖片照常使用 |
| `--help` | 搭配主命令或 build 查看語法 |

例如，保留自備照片並使用本機配音。

```sh
./studio build episodes/my-video --local-voice --voice Meijia --rate 165 --model small --local-art
```

## 4. 分鏡與動畫參數

完整可執行格式見 [plan.json](../examples/plan.json)。檔案使用 UTF-8、雙引號、標準 JSON。

| 頂層欄位 | 意義 |
|---|---|
| topic | 主題，亦作為 Whisper 的辨識提示 |
| sources | 來源字串陣列，填寫網址、文件名、頁碼或筆記出處 |
| series | 左上節目名稱，預設「一分鐘看懂」 |
| seconds | 選填整數，最少 5 秒。省略時保留配音速度，加入片頭 0.75 秒與至少 2 秒片尾後向上取整 |
| tts_model | 雲端語音模型偏好，預設 Gemini 3.8 Flash TTS。依介面可用型號調整 |
| voice | 雲端聲線偏好，預設 Fola |
| direction | 額外口音、語速、重音、停頓或表演指示 |
| images | 圖片代號到生成描述的對照。代號以小寫英文字母起頭，可含小寫英數、底線與連字號 |
| scenes | 依播放順序排列的分鏡陣列 |

指定精確片長時，程式保留片頭與片尾，將旁白速度限制在原速的 0.90 至 1.10 倍，並在調速後對時。超出範圍會顯示實際秒數。可修改稿長重新配音，或移除 seconds。

| 每幕欄位 | 意義 |
|---|---|
| layout | 下表的版型。首幕使用 hero |
| image | 純色 diagram 可省略。其餘使用 images 內的代號，例如 desk 會載入 desk.png |
| title、detail | 主標題、hero 的第二行文字 |
| label | 選填，右上角章節提示 |
| lines | 依序顯示的字幕，每行一個字串，建議 8 至 22 字，保留朗讀標點。最後一幕 hero 可給空陣列作片尾 |
| spoken | 選填，整幕實際朗讀稿。預設串接 lines。調整發音時盡量保留與字幕相同的字序 |
| items | 傳統版型的圖解物件，每幕一至三個。格式為 [觸發字幕行號, 短標題, 說明]，由該幕第 1 行起算。相同行號同時出現 |

| layout | 畫面行為 |
|---|---|
| diagram | [主題專屬圖層、動畫軌與逐句預覽](DIAGRAMS.md) |
| hero | 照片、雙行大標題、動態底線 |
| steps | 逐行顯示並強調當前步驟 |
| flow | 水平節點，連線隨旁白往下一項移動 |
| branch | 左側來源連接右側一至兩個分支 |
| compare | 並列比較卡片 |
| timeline | 在同一條時間線上依序顯示節點，位置等距 |

以下是單幕範例。「傳送」位於第二行起點，第二個節點會在這句開始時出現。

```json
{
  "layout": "flow",
  "image": "desk",
  "title": "檔案如何送達？",
  "label": "傳輸流程",
  "lines": ["先選取檔案。", "傳送給對方。", "對方收到檔案。"],
  "items": [[1,"選取","寄件人"], [2,"傳送","網路"], [3,"收到","收件人"]]
}
```

若需要逐字觸發，將關鍵詞放在新字幕開頭，再微調時間碼。版型預設慢速運鏡，交替使用淡化與擦拭。需要擴充繪圖能力、轉場秒數或字幕大小時，可請 Codex 修改 [sequence.py](../src/sequence.py) 的繪圖設定。解析度與幀率固定為 1080p30。編碼與音量設定集中在 [render.py](../src/render.py)，預設 H.264、CRF 17、AAC 160 kbps、音量正規化目標 −16 LUFS。

## 5. 驗收、校時與續作

每次成功製片都會建立 `episodes/名稱/builds/時間戳-識別碼/`。預覽目錄以 preview- 開頭。中途失敗的工作目錄以 .working- 開頭。重新執行可沿用已儲存的原始素材與 Whisper 快取，編碼會從頭開始。

| 輸出 | 用途 |
|---|---|
| film.mp4 | 已燒錄字幕的成片。播放器再載入同名字幕可能顯示兩層 |
| captions.srt、captions.vtt | 可供平台匯入的繁中字幕 |
| cover.jpg、preview.jpg | 無字幕封面與各幕末段拼圖 |
| chapters.txt、sources.txt | 章節時間與來源，發布前核對內容 |
| plan.json、story.json、lines.txt | 分鏡、渲染設定及字幕原稿 |
| voice.wav、timings.json | 實際對時用的音檔與每句起始秒數 |
| result.json | 成片秒數、幀數、音檔雜湊、變速比例及本機替代紀錄 |

字幕使用原稿，Whisper 協助定位。若個別字幕偏早或偏晚，將該版本的 timings.json 複製到本集目錄，修改 starts 的秒數再 build。第一個數字通常為 0，之後嚴格遞增，總數等於字幕行數。時間從 voice.wav 起點算，影片另加 0.75 秒。換音檔、調速或修改字幕後，移開舊校時檔再重算。

可以直接對 Codex 說「繼續 episodes/my-video，沿用現有配音與圖片，第三幕晚 0.2 秒，再輸出新版本」。播放時請檢查專有名詞、口音、畫面裁切、字幕及資料正確性。
