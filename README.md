# 涸井騎士 The Dry Well Knight

井乾了二十一年。你是唯一一個死後還會從井裡爬出來的騎士。

Godot 4.6.3 製作的 PC 單機動作遊戲：2.5D 像素風、中世紀廢土、出征制。戰鬥與介面參考
Path of Exile，氛圍參考艾爾登法環；角色、美術、故事與音樂皆為原創。

> 本作由早期原型《廢土回收商》改作。世界觀、文字、角色動作、敵人、介面與音樂已全部重做；
> 資料 ID、獎勵與存檔格式不變，舊存檔可以繼續。`docs/` 內較早的製作紀錄保留原名，只供查考。

## 怎麼開始

用 Godot 4.6.3 開啟此目錄的 `project.godot` 後執行，或：

```powershell
& $env:GODOT_BIN --path .
```

目前以 Windows 鍵盤滑鼠為主。

## 一趟旅程

1. 在村裡整備：打鐵、裝瓶、按 J 接井約。
2. 走到那條路的門，按 E 出發。六地各有大路、離路的遺跡、精英與騎士遺骸。
3. 路上得到的東西、做完的事，要活著走回村門才算數。
4. 倒下會從井邊醒來，身上的東西留在原地。下次回去，那裡跪著你的殘影，擊倒它可取回一半。

六章主線：南渠復流、沉鐘沼的水、裂谷回聲、不熄爐、被抹去的名冊、最後一道閘。前四章順序自由。

## 操作

| 按鍵 | 作用 |
| --- | --- |
| WASD | 移動 |
| 滑鼠左鍵／右鍵／Space | 使用手上兵器／射擊／揮砍 |
| Shift | 點按翻滾（開頭一瞬不受傷），按住疾跑 |
| R | 飲井水瓶，每趟三瓶，每擊倒五名敵人接滿一瓶 |
| E | 交談、翻找、開門；轉閘等動作要按住 |
| F | 放下或背起差事要搬的東西 |
| 1–4、Q | 快捷欄 |
| I／C／J／K | 行囊／鐵匠鋪／井約／手記 |
| M／G／T／H | 地圖／六地圖誌／閘圖／說明 |
| Esc／F5／F9 | 關閉或暫停／存檔／讀檔 |

戰鬥要點：持續揮砍會打破敵人架勢，失衡時補上一劍是處決。重擊會把你打倒，起身後段可以翻滾脫身。

## 文件

- [遊戲設計](docs/GAME_DESIGN_V2.md)：世界、人物、六章、機制、音樂與進程
- [目前狀態](AI_HANDOFF.md)：做了什麼、怎麼運作、還缺什麼
- [介面規範](docs/UI_DESIGN_SYSTEM.md)、[角色動作](docs/PLAYER_MOTION.md)、[驗證紀錄](docs/QA_REPORT.md)

## 開發與驗證

[繁體中文開發導讀](docs/DEVELOPER_GUIDE.zh-TW.md) 說明環境、文件與驗證方式。
[AGENTS.md](AGENTS.md) 是英文技術規範唯一入口；[WORKFLOW.md](WORKFLOW.md)
定義開發流程；[AI_HANDOFF.md](AI_HANDOFF.md) 保存目前狀態。

```powershell
python -m venv .godot/qa-venv
& .godot/qa-venv/Scripts/python.exe -m pip install -r requirements-qa.txt
# 將 GODOT_BIN 設成已確認的 Godot 4.6.3 console 執行檔完整路徑
& .godot/qa-venv/Scripts/python.exe scripts/tools/run_qa.py --godot $env:GODOT_BIN --profile core
```

上例適用 Windows PowerShell。POSIX shell 可使用：

```sh
python3 -m venv .godot/qa-venv
. .godot/qa-venv/bin/activate
python -m pip install -r requirements-qa.txt
export GODOT_BIN="/path/to/godot"
python scripts/tools/run_qa.py --godot "$GODOT_BIN" --profile core
```

`visual` 執行實際繪圖截圖；`performance` 蒐集效能樣本；`all` 執行整合驗證。
QA 在隔離副本／存檔環境執行，輸出目錄由工具顯示；不重建素材、不覆寫玩家存檔。
視覺檢查需要可用的桌面與繪圖驅動；headless 不能驗收畫面。

[專案稽核](docs/PROJECT_AUDIT.md)、[優先路線圖](docs/GAMEPLAY_ROADMAP.md)、
[驗證與發行狀態](docs/RELEASE_READINESS.md)、[人工驗收](docs/PLAYTEST_CHECKLIST.md)
提供證據與尚未完成項目。測試通過不等於已完成發行包或人工全流程驗收。

素材生成腳本是有意修改美術的製作工具，不能當作例行驗證；目前核准的素材不應
自動重建。提交前檢查實際 diff；禁止自動 push。
