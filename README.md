# AI Video Studio

把主題、筆記、網址或 PDF 做成台灣華語解說影片。你可以在 Codex 用一句話交代題目，讓它寫稿、設計分鏡、準備配音與圖片。也可以自己提供音檔和圖片，直接在 Mac 上製片。

介紹影片示範 macOS 安裝、本機試跑、動態圖解，以及如何把 Gemini API 產生的旁白接回製片流程。[在 YouTube 觀看介紹影片（3 分 55 秒）](https://www.youtube.com/watch?v=HRA9IxeqBrI)

影片採用 1920 × 1080、30 fps，內嵌繁體字幕。每次製作都會另存 MP4、SRT、VTT、封面、分鏡預覽、章節、來源清單與可修改的時間碼。

| 想做的事 | 從這裡開始 |
|---|---|
| 第一次安裝、登入、確認方案與模型 | [安裝手冊](docs/INSTALL.md) |
| 提供資料、調聲線、設計動畫、改字幕、續作 | [使用手冊](docs/USAGE.md) |
| 安裝失敗、免費額度用完、校時或發布問題 | [排錯與維護](docs/OPERATIONS.md) |
| 依題材設計拆解圖、路徑動畫與波形 | [動態圖解手冊](docs/DIAGRAMS.md) |
| 看一份可執行的最小分鏡 | [plan.json](examples/plan.json) |

## 快速試跑

適用於已安裝 Homebrew 的 macOS。若你第一次使用私人倉庫，請先依[取得專案與安裝](docs/INSTALL.md#二取得專案與安裝)接受邀請並完成 GitHub 登入。第一次執行需要網路下載套件和 Whisper 模型。先在專案根目錄開啟終端機。

```sh
brew install python ffmpeg openai-whisper
./install.sh
./studio init episodes/hello
./studio build episodes/hello --local-voice --local-art
```

最後一行會顯示影片路徑。這條路徑只用本機語音、圖形背景和公開模型權重，無須 AI 帳號。若使用 ZIP，先執行 `chmod +x install.sh studio`。

## 用主題開始製片

完成[帳號與瀏覽器設定](docs/INSTALL.md#登入與工具檢查)後，在 Codex 開啟**這個專案的根目錄**，開新對話輸入以下內容。

```text
$ai-video-studio
主題：為什麼雨後會出現彩虹？
背景資料：請讀附件和 inputs/notes.txt，只用其中可核對的內容。
觀眾是國中生，約 60 秒。用台灣華語旁白，畫出光線經過水滴的過程。
只使用現有額度。完成後給我影片和字幕。
```

只填主題和資料也可以。預設採用約一分鐘、台灣一般觀眾、自然口語。Codex 會依資料寫出該片的計畫，操作可用的訂閱介面，再執行本機程式。登入、首次授權及服務額度可能需要人工處理。

```mermaid
flowchart LR
    A[主題與資料] --> B[Codex 腳本與分鏡]
    B --> C[可選 Claude 審稿]
    C --> D[語音與背景素材]
    D --> E[Whisper 對時]
    E --> F[動畫與繁中字幕]
    F --> G[FFmpeg 合成及驗證]
```

## 費用與執行方式

- **只做本機影片**可用自備錄音或 macOS 聲線、自備圖片或程式圖形。需要 Python、FFmpeg、Whisper 與繁中字型。
- **從主題自動製片**需要能讀寫專案及執行命令的 Codex。自動操作 Google AI Studio 另需瀏覽器控制。圖片生成與 Claude 審稿可依帳戶功能選用。
- Python 程式使用本機的素材檔。帳號登入和模型操作由使用者或 Codex 在相應介面完成。專案無須設定 API 金鑰。額度與自動加購依各服務帳戶設定，請依安裝手冊確認。

## 專案結構

```text
.agents/skills/ai-video-studio/   Codex 專案技能
docs/                            安裝、使用及維護手冊
examples/plan.json               最小測試模板
src/                             對時、繪圖、合成與驗證
install.sh                       建立 Python 虛擬環境
studio                           命令列入口
inputs/                          自行建立，存放背景資料
episodes/                        執行時建立，存放每支影片與歷次輸出
```

原始資料和製片目錄預設由 Git 忽略。分享前請確認素材授權及可公開範圍。
