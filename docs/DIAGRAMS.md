# 依題材生成動態圖解

在專案內開啟 Codex，輸入下列需求並附上資料。Codex 會設計圖層、座標、動作及觸發時間，寫入 plan.json。本機引擎按實際配音逐幀繪製。使用命令列的人也能自行編輯同一份 JSON。

    $ai-video-studio
    請解釋附件中的資料傳輸流程。
    畫出封包經過路由器的路徑，讓封包跟著旁白移動。
    最後改變一條路徑，讓觀眾看出差異。

設計時先決定觀眾應該看到哪個變化。網路可追蹤封包，硬體可拆開零件並標出訊號方向，物理可同步呈現輸入和結果。用一致的色彩追蹤同一物件。標明假設值、單位與示意範圍。

## 動手試一幕

把 [封包路徑範例](../examples/diagram.json) 作為單一幕，插入 [完整計畫](../examples/plan.json) 的首幕與片尾之間。調整主題、來源和講稿後，重新配音並執行預覽。也可直接請 Codex 完成上述操作。

```sh
./studio build episodes/my-video --preview
./studio build episodes/my-video
```

每個 diagram 都會產生 motion-幕號-頁號.jpg。每行對應一句字幕，左右分別截取該句的 35% 和 90%，每頁最多五句。預覽後請檢查轉折前後、遮字及物理關係。最後再看成片的連續動作。

## 畫布與圖層

使用 layout 值 diagram，保留 title、lines，指定純色 background 或照片 image，二選一。ink 設文字預設色，show_title 設 false 可自行排標題。每幕可用 transition 選 auto、fade、wipe、cut，accent 設進度條與擦拭色，也可改 hero 副標色。

座標原點在左上，向右、向下為正。畫布 1920 × 1080。建議圖解放在 x 100 至 1820、y 270 至 870，預留上方標題和底部字幕。layers 依序疊放，後面蓋住前面。圖層共用 x、y、color、weight，start 指開始顯示的字幕行，stop 指開始隱藏的行。行號從本幕 1 起算。

| type | 欄位與效果 |
|---|---|
| box、oval | x、y 為中心，w、h 為寬高，fill 為填色。box 可加 radius |
| polygon | points 為頂點陣列，fill 為填色，x、y 整體平移 |
| path | points 為折線座標，progress 在 0 到 1 間依路徑長度描繪，dot 指端點半徑 |
| text | text、size、align，支援 left、center、right。y 對準文字中心 |
| wave | x、y 為左端基線，w 為寬度，terms 列出相加的正弦波。也支援 progress、dot |

## 動作跟著旁白走

tracks 的每個名稱對應一組依時間遞增的關鍵影格。每格為 [字幕行號, 該句時間比例, 數值]。例如 [[1,0,0],[2,0.5,1]] 代表從第一句開頭到第二句中點平滑地從 0 變到 1。範圍外延用首末值。用 "$travel" 引用名為 travel 的軌道。座標、尺寸、線寬、路徑進度和波形參數都可引用。共用同一軌道可同步移動多個物件。換配音後由字幕時間重新計算。

波形成分的 amplitude 是像素振幅，負值會反轉。cycles 為畫面寬度內的週期數，phase 以週期為單位，speed 為每秒移動的週期數。要表現理想抵銷，兩波的 cycles、speed、phase 須相同，振幅等大反向。讓其中一波的 phase 逐漸改變，即可顯示殘餘波。輸入圖與合成圖應共用相同參數。

開發者可執行 `.venv/bin/python -m unittest discover -s tests` 檢查波形、時間插值和封包示例。
