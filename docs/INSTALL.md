# 從零開始安裝

[回首頁](../README.md) · [使用手冊](USAGE.md) · [排錯](OPERATIONS.md)

## 先決定需要哪些帳號

本機引擎可以獨立運作。要讓 AI 從資料開始寫稿及操作網頁，請再設定 Codex。下表按功能列出最低需求與建議起點。模型資訊於 2026-12-06 查核，服務商可能依地區、組織政策與用量調整。

| 功能 | 最低需求 | 建議起點與升級時機 |
|---|---|---|
| 動畫、合成、字幕 | 本機工具，零付費訂閱 | Whisper 多語版 base。專有名詞或時間點誤差多時用 small |
| 從主題產生腳本與執行製片 | 具 Codex 權限的 ChatGPT 帳號，能使用專案技能、檔案與終端機 | 先試 Free 帳戶可選的預設模型。常用者可從 Plus 評估。一般製片建議 GPT-6.2 Sol、預設推理強度。大量反覆製作再視用量評估 Pro |
| AI 背景圖片 | 可使用內建圖片生成的帳號 | 用帳戶提供的預設繪圖工具。也可提供 PNG 或用本機圖形 |
| 台灣華語雲端配音 | 能在 Google AI Studio 免費或已含額度產生並下載語音的 Google 帳號 | 先選可用的單人 TTS、支援華語與風格指示的型號。已試用 Gemini 3.8 Flash TTS 搭配 Fola。Google AI Pro 並非專案前提 |
| 本機配音 | macOS 的 say 與已安裝的中文聲線 | Meijia（台灣），或使用自己的 WAV |
| 第二個模型審稿 | 選配。走個人訂閱的 Claude Code 路徑可從 Claude Pro 開始 | 一般審稿用方案預設或 sonnet 別名。額度不足由 Codex 複核。可完全略過 Claude |

### GPT-5.6 Sol 夠用嗎？

就腳本、JSON 分鏡和呼叫工具而言，專案沒有綁定 GPT 模型編號。既有對話若仍能選 GPT-5.6 Sol，可以先跑安裝測試，再驗證瀏覽器和生圖權限。這個版本的完整流程尚待獨立驗證。OpenAI 自 2026-12-02 起已對多數使用者移除該選項，官方列出的接替型號為 GPT-6.2 Sol。新安裝建議直接選帳戶可用的 Sol，或從預設模型開始。能否操作瀏覽器、產圖及存檔要逐項確認。[OpenAI 模型文件](https://learn.chatgpt.com/docs/models) · [方案與額度](https://learn.chatgpt.com/docs/pricing)

**只想少花錢時**，先做本機測試，再用現有 ChatGPT 帳戶寫稿。需要更自然的聲線就測 Google AI Studio 的可用額度。Claude 適合需要額外交叉審稿的人。三個服務各自計算額度。

## 一、準備電腦

完整安裝流程以 macOS 為主，已在 Apple Silicon 驗證。需要終端機、網路和可寫入的專案目錄。建議預留數 GB 給工具、模型、素材與多次輸出。CPU 即可製片。Windows 原生安裝及 Linux 全流程尚待驗證。

| 相依項目 | 版本與用途 |
|---|---|
| Git | 下載、更新及版本管理。ZIP 使用者也建議安裝 |
| Python | 3.10 以上，建議用 Homebrew 當前穩定版。驗證環境為 3.15 |
| NumPy、Pillow | 安裝程式依 requirements.txt 安裝到專案 .venv |
| FFmpeg、ffprobe | 使用含 libx264、AAC 的版本，處理音訊、編碼與驗證 |
| openai-whisper | 本機語音辨識命令 whisper。Homebrew 會管理自身的 Python 與 PyTorch 相依性 |
| 繁中字型 | 自動搜尋 PingFang TC。也可指定繁中 TTF、OTF、TTC |
| macOS 語音 | 使用本機配音時需要。系統設定搜尋「朗讀」並下載台灣中文語音 |

第一次使用終端機時，若系統提示安裝開發工具，完成後再繼續。尚未安裝 Homebrew 時，依官方網站執行安裝並完成它顯示的 shellenv 步驟。[Homebrew](https://brew.sh/) · [Whisper 套件](https://formulae.brew.sh/formula/openai-whisper) · [Whisper 官方文件](https://github.com/openai/whisper)

```sh
xcode-select -p
brew --version
brew install git python ffmpeg openai-whisper
```

若第一行找不到開發工具，執行 `xcode-select --install`。之後開新終端機確認 `brew --version`。

## 二、取得專案與安裝

若專案為私人倉庫，請擁有者先邀請你的 GitHub 帳號，接受邀請後確認能在瀏覽器讀取程式碼。首次用 HTTPS 下載私人倉庫，可以先用 GitHub CLI 完成登入。已有可用 Git 憑證或 SSH 設定時可直接下載。

```sh
brew install gh
gh auth login
gh auth setup-git
```

登入時選 GitHub.com、HTTPS 和瀏覽器驗證。若顯示 Repository not found，先確認網址和 gh auth status 的帳號。使用 SSH 時，複製 Code 選單中的 SSH 網址。

在 GitHub 的 Code 選單複製 HTTPS 網址。若使用自己的副本，請替換為該倉庫網址。最後一個參數指定本機目錄名稱。

```sh
git clone https://github.com/nsysumis94/AI-Video-Studio.git AI-Video-Studio
cd AI-Video-Studio
```

使用 ZIP 時，解壓後在包含 README.md 和 install.sh 的資料夾開啟終端機。確認隱藏的 .agents 也存在。若解壓目錄獨立於其他 Git 專案，可用 `git init` 建立專案根目錄，方便技能探索。

```sh
chmod +x install.sh studio
./install.sh
./studio doctor
```

安裝程式檢查工具、建立 .venv、安裝 Python 套件並執行環境檢查。之後直接用 ./studio。首次安裝優先使用 Homebrew 的 Python，找不到時使用 PATH 中的 python3。若要指定其他直譯器，可設定 PYTHON。

```sh
PYTHON="$(brew --prefix)/bin/python3" ./install.sh
```

## 三、本機驗收

```sh
say -v '?' | grep zh_TW
./studio init episodes/hello
./studio build episodes/hello --local-voice --voice Meijia --rate 165 --local-art
open episodes/hello/builds
```

若清單中缺少 Meijia，先在系統設定下載台灣中文語音，或將 --voice 改成清單中其他 zh_TW 名稱。

第一次對時會下載 Whisper base 權重，預設快取在 ~/.cache/whisper。之後相同模型可離線執行。看到時間戳目錄內的 film.mp4、captions.srt、preview.jpg 和 result.json 即表示合成及完整解碼已完成。播放確認繁中、有聲音、字幕對時。重跑時只執行 build，init 只用於新目錄。

## 登入與工具檢查

### 1. ChatGPT 與 Codex

1. 安裝支援 Codex 的桌面應用程式，以 ChatGPT 帳號登入。選擇使用 ChatGPT 方案的登入方式。若要求填 API key，回到帳號登入選項。[官方快速入門](https://learn.chatgpt.com/docs/quickstart?setup=app)
2. 開啟下載的專案根目錄。確認允許讀寫該專案、執行本機指令。開新對話輸入 `$ai-video-studio`，選取專案內的同名技能。技能隨倉庫放在 .agents/skills/ai-video-studio/SKILL.md。[專案技能](https://learn.chatgpt.com/docs/build-skills)
3. 請 Codex「只執行 ./studio doctor，確認可用的圖片生成與瀏覽器工具」。若找不到技能，直接指定「請讀取並依照本專案 .agents/skills/ai-video-studio/SKILL.md 執行」。若已有同名個人技能，明確指定專案內這一份。
4. 需要自動操作 Google 頁面時，依官方指引安裝並連接支援的瀏覽器擴充功能。用同一個 Chrome 使用者設定檔登入 Google，完成瀏覽器控制授權。可請 Codex 先確認能看到語音頁面的 Run 按鈕。[瀏覽器擴充功能](https://learn.chatgpt.com/docs/chrome-extension)

### 2. Google AI Studio

1. 以可用的 Google 帳號開啟語音生成頁。首次使用由本人完成登入、地區或年齡驗證與條款確認。[語音工作台](https://aistudio.google.com/generate-speech)
2. 確認所選模型與工作模式在當前帳戶有免費或已含額度。檢查專案、金鑰選擇及計費提示。Google AI Pro、AI Studio 與 Gemini API 的權益分別查核。若頁面要求付費金鑰或計費不明，選擇本機語音。
3. 建立單人對話，挑一個可用聲線，在 Style 加入台灣華語指示。用一句公開文字試音，確認能下載 WAV。記下實際聲線和下載資料夾。介面名稱依版本可能不同。[語音文件](https://ai.google.dev/gemini-api/docs/speech-generation) · [官方定價](https://ai.google.dev/gemini-api/docs/pricing)

#### 用 API 金鑰自行產生配音（選配）

Google AI Studio 的 API Keys 頁面可以建立 Gemini API 金鑰。金鑰供你自己的程式呼叫 Gemini TTS。製片指令 `./studio build` 讀取本機的 `narration.wav`，目前沒有讀取金鑰或呼叫 Gemini 的功能。若在 AI Studio 網頁選取付費專案的金鑰，網頁用量也會依該金鑰的專案計費。[AI Studio 網頁計費說明](https://aistudio.google.com/docs/billing#is-AI-Studio-free)

1. 若要維持零額外 API 費用，在 AI Studio 的 Projects 頁面確認要使用的 Google Cloud 專案屬於 **Free Tier**，並在定價表確認所選 TTS 模型及請求模式有免費輸入與輸出額度。以當下帳戶的可用額度為準。遇到免費額度用盡或要求啟用計費時，可以改用網頁工作台現有額度、本機語音或自備錄音。[專案與計費](https://aistudio.google.com/docs/billing) · [模型定價](https://aistudio.google.com/docs/pricing)
2. 在 API Keys 頁面為該專案建立金鑰。將它存為配音程式執行環境的 `GEMINI_API_KEY`，或由密鑰管理工具注入。保留在自己的執行環境，避免寫入分鏡、原始碼、Git 或影片畫面。[Google 金鑰設定](https://aistudio.google.com/docs/api-key)
3. 依使用手冊將 Gemini TTS 產生的 WAV 存入本集資料夾，再執行預覽與出片。[把 API 配音接回製片流程](USAGE.md#把-api-配音接回製片流程)

### 3. Claude Code（選配）

1. 依官方安裝頁裝 Claude Code，執行 `claude`，以含 Claude Code 用量的 Claude 帳號登入。若先前用過 API，檢查登入來源與環境設定，避免沿用付費 API 憑證。[安裝](https://code.claude.com/docs/en/setup) · [訂閱資格](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan)
2. 執行 `claude auth status` 核對登入狀態。在互動介面用 `/model` 查看可選模型，`/usage` 查看用量。審稿可指定 `sonnet`，實際版本依方案解析。[模型選擇](https://code.claude.com/docs/en/model-config)
3. 若希望額外支出為零，確認各服務的超額使用、自動儲值或額外點數設定。無法確認時略過該雲端步驟。請保留登入資料在各自的應用程式內。

完成後，依[使用手冊](USAGE.md)提供第一份資料。
