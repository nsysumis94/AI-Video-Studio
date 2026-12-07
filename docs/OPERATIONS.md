# 排錯與維護

[回首頁](../README.md) · [安裝](INSTALL.md) · [使用](USAGE.md)

## 常見問題

| 現象 | 處理方式 |
|---|---|
| Permission denied | 在根目錄執行 `chmod +x install.sh studio`。確認有權在目錄建立檔案 |
| 找不到指令 | 開新終端機，確認 `brew --prefix`、`which ffmpeg ffprobe whisper`。安裝器與 ./studio 會補上標準 Homebrew 路徑。若使用自訂安裝位置，先載入該位置的 Homebrew shellenv |
| Python 套件或虛擬環境失效 | 進入根目錄，將 .venv 重新命名為未使用的備份名稱，再跑 ./install.sh。搬動專案後也可如此處理 |
| 找不到技能或讀到另一份同名技能 | 開專案根目錄並開新對話。直接引用本專案的 .agents/skills/ai-video-studio/SKILL.md。ZIP 解壓時保留隱藏目錄 |
| 無法控制 Chrome | 確認桌面程式、擴充功能、使用者設定檔與登入狀態。也可手動下載 narration.wav |
| 提示付款、額度用盡 | 使用 --local-voice、--local-art 或已授權素材。Claude 審稿可交由 Codex 完成 |
| 調了 voice 聲音卻一樣 | 雲端設定須重新產生並替換 narration.wav。本機則搭配 --local-voice 和 --voice |
| 找不到背景圖 | 檢查代號拼字、大小寫和副檔名，例如 desk 對應 desk.png |
| Whisper 初次下載失敗 | 檢查網路、磁碟空間與模型快取寫入權限，再重試。下載完成後可在本機重用 |
| 字幕對不上 | 檢查錄音是否漏句、spoken 與 lines 是否順序一致。可用 --model small 重試，或依使用手冊手動校時 |
| 畫面出現方框 | 選用涵蓋繁體中文的字型，TTC 需指定正確索引。避免字型缺少的表情符號 |
| 說話太快或結尾過長 | 檢查原音頭尾靜音、稿長和 seconds。先移除 seconds 試算自然片長 |
| 製片中斷 | 查看本集的素材與 builds，保留原始稿、圖片和配音，重新執行 build。已成功的版本有獨立目錄 |

### 自訂字型

可在同一終端機設定環境變數。請替換為實際字型路徑。單一字型檔的索引通常為 0。用 Codex 時也可以把同一設定交給它執行。

```sh
export VIDEO_FONT="$HOME/Library/Fonts/NotoSansTC-Regular.otf"
export VIDEO_FONT_INDEX=0
./studio doctor
```

若以本機錄音製片，透過麥克風或其他軟體輸出 WAV 即可。macOS 系統聲線、第三方照片、字型與生成內容的可發布範圍請依來源條款確認。

## 資料、費用與版本管理

- 雲端模式會將必要文字或提示詞送至選定服務。分享內部資料前先確認可用範圍。若資料必須全留本機，自行編寫 plan.json，使用本機素材和 CLI。首次安裝與模型下載需要網路。
- CLI 使用本機 FFmpeg 與 Whisper。各服務的網頁及訂閱用量由各帳戶管理。避免額外費用時，檢查額外用量、自動加購、API 計費專案和組織設定。服務需要另付費時改用本機流程。
- inputs、episodes、output、.venv 和常見憑證檔已加入 .gitignore。請將個人資料放在這些工作目錄，並在提交前檢查 git status 和 git diff --cached。來源、腳本與提示詞也可能含敏感資訊。
- 更新前備份自己的素材及校時檔。以 Git 安裝時執行 `git pull --ff-only`，再執行 `./install.sh` 和 `./studio doctor`。若有自行修改的程式，先保存變更。
- 製作可分享的乾淨 ZIP 時，從已檢查的提交執行 `git archive --format=zip --prefix=AI-Video-Studio/ -o ../AI-Video-Studio.zip HEAD`。這會只封裝 Git 追蹤的檔案。

## 將自己的版本推送到 GitHub

若已經有本機 Git 提交，先檢查目前目錄、提交內容與遠端名稱。

```sh
git status
git log -1 --oneline
git remote -v
```

若從 ZIP 開始，先在解壓後的專案根目錄執行以下命令。確定暫存清單只包含要分享的檔案。

```sh
git init -b main
git add .agents .gitignore README.md docs examples install.sh requirements.txt src studio
git diff --cached --stat
git commit -m "Initial AI Video Studio release"
```

安裝 GitHub CLI 後，可用以下命令建立新的私人倉庫並推送。若 origin 已指向其他倉庫，請先確認目的地。需要公開時，由擁有者確認可見範圍、授權條款和提交內容後再選公開。

```sh
gh auth login
gh repo create AI-Video-Studio --private --source=. --remote=origin --push
```

若 GitHub 上已有空倉庫，且本機尚未設定 origin，改用以下命令。替換實際網址和分支名稱。

```sh
git remote add origin https://github.com/YOUR-ACCOUNT/AI-Video-Studio.git
git push -u origin main
```

[GitHub CLI 建立倉庫文件](https://cli.github.com/manual/gh_repo_create)
