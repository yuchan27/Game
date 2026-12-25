# 廢土回收商｜Claude 開發交接

**第一優先是 R-17 動作跟手、連射時腳還在走。整套 UI 可以重新設計。** 玩家要能自己接下委託、看懂危險、作戰、帶物資撤回、交付，然後知道下一趟為什麼值得去。請直接在既有 Godot 專案實作，交付一段真的能玩的流程，再擴到全遊戲。

> **Start here.** Make movement and combat feel continuous first. You have scope to redesign the entire interface, including navigation, hierarchy, visuals and feedback. Deliver a playable first contract through the real menus, both outings and one hand-in. Preserve gameplay transactions and save compatibility. Show motion in real time and report what you could actually play.

## 先接對版本

- 交接基準是 [GitHub 4f00f403](https://github.com/yuchan27/Game/tree/4f00f40397635f837c54dad49a001e9a82691daa) 的 `codex/story-and-scene-pass`，GitHub 預設分支不同。這份交接及雲端教材是基準之後的文件，單獨收到附件時請另取遊戲原始碼。
- 只在全新空工作區用 `git clone --single-branch --branch codex/story-and-scene-pass https://github.com/yuchan27/Game.git`。已有工作區先跑 `git status -sb`、`git rev-parse --show-toplevel HEAD`，保留現有修改與較新進度。根目錄有 `project.godot`，入口 `scenes/main/Main.tscn`。避開素材資料夾內的預覽專案。
- 讀 [AGENTS](AGENTS.md)、[最新進度](AI_HANDOFF.md)、[流程](WORKFLOW.md)。玩家文字用繁中，規格以現行英文文件為準。工具、路徑與權限以本次環境為準。不要動真實存檔、覆蓋原畫、刪資料夾、另交 Gemini 或沿用上次推送授權。

## 01　先解決「人往前滑，腳卻停了」

**第一段操作**　在廢鐵公路找一段平地。按住 D 走，滑鼠瞄向角色左側，持續按右鍵兩秒。維持射擊，換 W+D，再反向按 A。放開右鍵繼續走，最後放開方向鍵。重做一次貼牆斜走。用相同裝備加成分別比對 `ranged_smg`、`pipe_rifle`、`coil_launcher`，基礎間隔為 0.13、0.22、0.52 秒。裝備取得前先用現有槍重現。

**已知線索**　[Player.gd](scenes/player/Player.gd) 的 `_physics_process` 移動後會繼續累積 `walk_phase`，每 112 世界像素一個週期。但 `_presentation_key_index` 只在 WALK 用步相。每發重開 0.24 秒 SHOOT，依動作時間取圖。快槍可能連續覆蓋走路姿勢。這是原始碼推論，需用實機錄影確認。[步槍圖](docs/art-direction/r17_v2/sprite_preview/player_v2_rifle_walk_keys.png) 四格僅三種姿勢，[重武器圖](docs/art-direction/r17_v2/sprite_preview/player_v2_heavy_walk_keys.png) 四格僅兩種。

**修正方向**　先對照實際位移、步相、播放圖格、朝向與開火時刻。若確認滑步，移動中保留腳步節奏，讓後座只影響持槍和上身。現有整身圖可先做對應步相的持槍姿勢。不要每發回到同一雙腳、用額外輸入延遲掩飾跳格，或改射速、傷害、碰撞迎合動畫。

| 交付前實際操作 | 玩家應該看到的結果 |
| --- | --- |
| 起步、停步、斜走、180° 反向、貼牆、輕按 Shift 閃避再長按疾跑 | 輸入有即時回應，轉向延續步相，腳底和影子穩定。靠牆比對實際位移與速度。閃避扣能一次，疾跑按原規則耗能。 |
| 定點瞄準、準星跨方向邊界、移動連射、打空、再停火 | 不來回翻面，槍托貼肩，手不脫槍。子彈和槍火同一槍口，停火回到當前步相。比對 `_presentation_facing_index`、`_projectile_spawn_global` 與真正命中方向。 |
| Space 接斬、揮出前受擊／閃避／開面板，Q 或 1–4 切換 | [近戰圖](docs/art-direction/r17_v2/sprite_preview/blade_standing_scale/player_v2_strike_keys.png) 的預備、命中、收刀讀得出。保留 0.16／0.12／0.14 秒與 0.12 秒預輸入。每擊只結算一次，取消後無殘留傷害、錯握或武器閃現。 |
| 靠近按 E、長按操作中斷、倒地、回艙，再移動 | 不穿插攻擊，倒地不滑行，回復操作時不補打一槍。補齊互動、切換、受擊等共用 ready 的動作，反手斬與死亡圖另行製作。 |

**怎麼證明變順**　60 Hz 物理與插值已開啟。分別記錄按鍵到首個可見反應、角色姿勢連續性、畫面幀時間。建議同機、同場景、同負載各錄改前改後三次，附原速和慢放，列 p95／p99、最長幀及超過 16.7 ms 的比例。標出輸入、轉向、槍火與命中幀。60 FPS 是目標，不能由物理設定、圖格數或單張圖片推定。

**製作順序**　先把一把槍的走射做順，再擴刀、重武器、敵人預警和攻擊。現有八個完整方向，只有刀待機另有一張約 11.25°。最終目標為每 11.25° 一向、32 向、11 種動作，逐格登記實際完成數。詳見 [動作契約](docs/PLAYER_MOTION.md)、[製作缺口](docs/art-direction/r17_v2/PRODUCTION_STATUS.md) 和 [武器資料](data/art/r17_weapon_families_v2.json)。

## 02　整套 UI 重設，第一章先玩得到底

**授權範圍包含整套版面、導覽、資訊取捨、字體、圖示、動效、滑鼠與鍵盤流程。** 現有框線、配置和選單層數都可以換。保留玩家能做的事和存檔規則。先用 [公路舊畫面](docs/art-direction/world_v4/captures/current-production/highway-convoy.png) 和 [舊委託頁](docs/quest-layout/final/1024x768/highway-first-outing.png) 找問題，重拍現行版本當基線。舊圖的 Tab 裝備已過時，現行是 I 開裝備、Tab 移焦。

**建議視覺**　把村莊的水務公會當成視覺來源。委託像有交付印記的工單，地圖沿管線顯示水流與斷點。用煙灰鐵底、舊紙文字、青綠水線、琥珀焦點，紅色留給危險。選中、已完成、無法執行都有不同形狀與文字。優先測繁中小字及深淺場景對比，減少滿版金框、同權重按鈕和重複提示。保留原創中世紀廢土像素風。

| 畫面 | 先讓玩家做到 | 實作與失敗情境 |
| --- | --- | --- |
| 標題、序章、進場、H 說明 | 看出繼續與新旅程的差別，知道第一個去處 | 有舊檔時先保護取消。進場可跳過，按鍵不可穿透成揮砍。說明隨當前出征更新。 |
| 戰鬥 HUD、雷達、互動 | 一眼看清裝甲、能量、彈藥、目前武器、單一目標與方位 | 收起常駐八鍵導覽和長教學，保留可點的入口。靠近才顯示 E、長按進度或阻礙原因。敵人起手、準星、腳下危險不得被通知遮住。 |
| J 委託、K 手記、NPC 對話 | 先看到「這趟要做什麼」，再查原因、需求與選讀線索 | 未接、進行、可撤離、缺材料、可交付、已交付分開。已入庫與本趟攜帶分列。未發現的內容不提前揭露。E 推進、Esc 關閉後焦點正確。 |
| M 區域、G 世界紀行 | 分得出行動點、方位、實體出口與下一站 | M 查看當地，G 查章節與路線。與 J 顯示同一進度。走到閘門按 E 才能離開，地圖不傳送。 |
| I 裝備、C 工坊、T 終端 | 比較換裝前後、看清材料缺口及花費 | 保留滑鼠與快捷鍵。檢查裝滿、缺料、不可裝備、交易失敗和連點。整理後保住選取與捲動位置，量測操作到畫面更新的延遲。 |
| 出征能力、劇情選擇、撤離結算 | 看見代價、生效時機及什麼能帶回村 | 區分本趟能力、待入庫物資、永久收穫。未決選項不能默選或重複結算。結算交代村裡改變了什麼。 |
| 暫停、存讀檔、死亡與回艙 | 明白損失、是否已存、如何繼續 | 野外快照與撤離入庫分開。失敗要顯示原因和可用的重試入口。真實死亡流程與擺出的預覽分開記錄。 |

**第一章的文字示例**　接線前顯示「護送回收隊到旁路」，抵達後改成「按住 E 接通繼電器」。完成試運後顯示「帶讀數與水樣到回村門」。結算頁告知「試運成功，村井仍按表供水。下一趟帶回正式接頭。」實際文案依進度顯示，避免一次塞入後續步驟。

**程式入口**　[Main.gd](scenes/main/Main.gd) 管起始流程，[HUD.gd](scenes/ui/HUD.gd) 由 `_build_hud` 動態建立畫面。先追 `_apply_viewport_layout`、`_add_nav_bar`、`_add_quick_bar`、`_refresh_contracts`、`_add_current_contract_card`、`_focus_initial_modal_action`。沿用現有訊號與狀態服務，逐頁抽出共用外觀與控制項。地圖和轉場看 [區域](scripts/ui/WorldMapView.gd)、[紀行](scripts/ui/WorldAtlasPanel.gd)、[進場](scripts/ui/SceneEntrance.gd)。

**可玩驗收**　先在 1280×720 正常遊玩，再檢查 1024×768、已開面板即時縮放、800×600 冷啟動。後者邏輯畫面為 1024×768，仍屬候選尺寸。補查窄版裝備與地圖。用滑鼠、滾輪、Tab／Shift+Tab、Enter、Esc 各走一次。焦點要可見、可返回，不截字、不遮按鈕、關閉時不誤射，閱讀暫停與復原正確。更新 [畫面與狀態矩陣](docs/SCREEN_STATE_MATRIX.md)，把實際可操作、僅有截圖和仍待查的項目分列。

## 03　第一個可玩版本怎麼驗收

請讓一位沒看過攻略的人從標題開始，在隔離存檔中遊玩。觀察他第一次停下來問「要去哪裡」「怎麼回去」「東西有沒有拿到」的時刻，優先修那一幕。

1. **村莊到南門**　在公會按 J 承接「南門旁路修復」，按 I 看裝備，找到南門按 E。能說出這趟要護送誰、水為何斷了。前四章可自由選，第一章是驗收路線。
2. **第一趟**　護送回收隊，按住 E 接通旁路繼電器，這時只完成試運。實際邊走邊射、閃避、拾取、選臨時能力與中斷長按。接通後顯示出口方向，不預先發獎。走到閘門按 E 撤回，讓玩家分清帶回的物資及仍缺的接頭。
3. **第二趟**　獨自帶接頭，能理解暴露短路與掩護長路的風險。送達集結點後仍要到北端實體閘門撤離。確認兩趟合計擊退 5 名污染體、收集 12 份廢鐵，未滿時明列差額與補救路徑。
4. **回村**　補齊條件後交付一次，看見有限供水恢復、報酬及下一個線索。存檔、讀回，確認不重複領取。另走提早撤離和死亡流程，確認暫存進度與已入庫收穫各自正確。

**接著做什麼**　六章共十二趟、25 個行動，另有兩個支線。第二章補驗慢沉澱與快速排氣的代價。第三章守南側中繼器後仍往北撤。第四章必讀命令，黑盒選讀。第五章由艾倫決定自己是否具名，柳青與其他住戶的名字保留在受限副本。第六章診所與蓄水池決定優先順序，結局仍需配水。首趟 6–8 分鐘、一般 12–18 分鐘是待量測目標。看 [設計](docs/GAME_DESIGN.md)、[故事](docs/STORY_AND_SCENES.md)、[委託資料](data/maps/quests.json)。

**守住遊戲規則**　[GameState](scripts/autoload/GameState.gd) 統一提供 `get_journey_hint`、`active_quest_requirements`、`settle_expedition`、`complete_active_quest`。保留單一進行中委託、原 ID、前置、獎勵、舊檔規則及 [存檔校驗](scripts/autoload/SaveManager.gd)。新旅程的未入庫收穫有死亡風險。UI 讀取狀態，避免自行推算或發獎。

## 04　雲端 Blender 教學與場景融合

請只用雲端建模。隨附 [R-17 動作教學筆記本](docs/art-direction/r17_v2/r17_motion_colab.ipynb)，在 [Google Colab](https://colab.research.google.com/) 上傳筆記本，選託管 CPU 執行階段，依序執行。無須上傳原始碼、存檔、憑證或連接個人磁碟。雲端工作階段有期限，結束前下載成果。詳見 [Colab 說明](https://research.google.com/colaboratory/faq.html?hl=en)。本次只提供教材，尚未在雲端執行或驗收成品。

1. **先驗證剪影與握點**　從簡單立體塊做藍灰盔甲、金十字面罩、紅披風。正交相機、燈光、尺寸固定，旋轉角色根節點。初版步槍長約站高一半，槍托、主手、副手、槍口一起檢查。先看東、東南、南三向。
2. **再驗證動作**　教材以關節物件示範步態、後座和投影。正式版補骨架、足底鎖定、雙手約束及披風延遲。檢查左右接地、經過、重心交替、反向走射與循環接縫。先看八向原速回放，再逐步補角度。禁用平面旋轉、鏡射或重複格充數。
3. **再做像素圖**　將透明圖按共同站高整理，人工修輪廓、硬邊色塊、遮擋與金屬亮點。保留每個方向的站高基準，蹲低不放大，Godot 以 96 像素站高和 nearest 顯示。檢查披風、腳底、手、槍口與命中點。原畫分開保留。
4. **最後接入遊戲**　教材的 JSON 是單張圖座標。裁切後先減裁切原點，再加圖集位置，按 [身體資料](data/art/r17_presentation_v2.json) 與武器資料填絕對像素。每格依序為 x、y、寬、高、腳底 x/y、握點 x/y、站高、選填槍口 x/y。對照 `additional_action_facings` 每一動作的圖格數。整身含槍圖不再疊加道具圖示。以真正 Player 場景檢視後才可接受。

**場景仍有割裂感**　以廢鐵公路車隊為第一處。從道路的用途安排車轍、車體下陷、碎石和殘牆，統一陰影方向、像素密度、色溫與比例。走到殘車前後看遮擋，沿車輪與門洞檢查碰撞和可通行寬度。互動點與碰撞維持獨立。參考 [世界 v4](docs/art-direction/world_v4/README.md)、[地表設定](data/art/world_materials_v3.json)、[WorldProp](scripts/components/WorldProp.gd)、[WorldBackdrop](scripts/systems/WorldBackdrop.gd)。沿用同樣方法處理其餘路線和敵人方向辨識。

## 05　證據與下一次交付

- [既有 QA 紀錄](docs/QA_REPORT.md) 記載第一章 109/109 僅含掩護長路，第二章 50/50 僅含快速排氣路線。第二章報表欄位修正、第四章黑盒選讀文案之後未重跑。歷史視覺流程 29/29、77 張擷取與 320 項檢查來自另一份快照。這些結果不涵蓋新 UI、操作手感或整部遊戲。
- 待驗項目包括另一條短路、慢沉澱、第三至六章全流程、舊存檔、存讀失敗與回復、真人節奏、敵群與投射物密集時的幀時間、Windows 匯出。見 [發行條件](docs/RELEASE_READINESS.md)。沒有顯示環境時保留畫面和真人驗收項目。
- 本次只交接，沒有修改遊戲或重跑遊戲測試。後續取得測試授權後，從根目錄執行下列命令。先把 `GODOT_BIN` 指向本機器或雲端工作區的 Godot 4.6.3 執行檔。使用隔離副本並檢閱輸出，禁止對玩家的 `user://save_game.json` 操作。

```bash
"$GODOT_BIN" --version
python scripts/tools/run_qa.py --godot "$GODOT_BIN" --profile core
python scripts/tools/run_qa.py --godot "$GODOT_BIN" --profile visual
python scripts/tools/run_qa.py --godot "$GODOT_BIN" --profile performance
```

**請交回**　可玩的第一章、同一段走射改前改後影片、實際委託與戰鬥畫面、首次玩家卡住的位置和修正結果、修改檔案、執行過的檢查與尚未驗證的分支。沒有取得的證據請直接註明。接著才擴至其餘章節與全方向量產。

## Suggested skills

若 Claude 環境未自動載入，可直接讀取 [Godot 開發](.agents/skills/godot-development/SKILL.md)、[2.5D 像素動作](.agents/skills/godot-2p5d-pixel-art-and-animation/SKILL.md)、[視覺檢視](.agents/skills/godot-visual-review/SKILL.md) 與 [隔離驗證](.agents/skills/godot-testing/SKILL.md)。
