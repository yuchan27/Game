# UI design system

Current owner: `scripts/ui/UiKit.gd`. Every colour, font, frame and button state comes
from there; screens must not hard-code their own. This replaces the earlier v2.0
specification, whose layouts were never implemented and are kept only in Git history.

## Idea

The village waterworks is the visual source. Panels are soot-stained iron, contracts are
guild work orders on paper, water marks progress, amber marks focus and the one primary
action. Red means danger and nothing else.

| Token | Use |
| --- | --- |
| `SOOT`, `IRON`, `IRON_LIGHT` | Panels, frames, separators |
| `PAPER`, `PAPER_INK`, `SEAL` | Work orders, settlement card, guild stamp |
| `WATER`, `WATER_LIGHT` | Current page, progress, equipped state |
| `AMBER` | Keyboard focus, primary action, selected slot |
| `DANGER` | Low armour, missing material, loss |
| `BONE`, `ASH` | Primary and secondary text |

Fonts are bundled subsets of Noto Serif TC Bold (titles, names, numbers) and Noto Sans TC
Medium (body), both under the SIL Open Font License in `assets/fonts/`. The subset covers
Big5 level 1 plus every character in `data/`, `scripts/` and `scenes/`; other characters
fall back to a system font. Re-run the subset after adding unusual characters.

## Layout

- **Battlefield:** armour and energy vessels flank four weapon slots at the bottom centre.
  The pale band in a vessel is the amount just lost. Region, next step and unfinished
  requirements sit top left without a box. Radar is top right. Page seals are bottom right.
- **Transient:** boss vitality is top centre, only within 1100 px. Loot rows stack above the
  page seals. Interaction appears above the weapon slots only when something is in reach.
  Basic controls show for the first 24 seconds of a new journey.
- **Pages:** one frame, one tab row, a dimmed world behind. One amber button per decision.
- **Contract (J):** the active work order is first: next step, requirements, pay, seal.
- **Equipment (I):** body, worn gear, stores. Selecting an item compares it with the worn
  one; double-click or 換上 equips it. Scroll position and focus survive the rebuild.
- **Workshop (C):** recipes whose materials are complete are listed first.
- **Settlement:** `SettlementCard.gd` counts the haul into the stores, or crosses it out
  after a recovery. It reads the finished ledger and never grants anything.

## Rules

- Minimum body text is 13 logical pixels. Text over the world uses `UiKit.over_world`.
- Hotbar buttons never take keyboard focus, so Space always remains the melee key.
- Colour is never the only signal: states also differ by symbol, wording or shape.
- No emoji in player-facing text.

## 繁體中文摘要

色彩、字體、外框與按鈕狀態統一由 `UiKit.gd` 提供。水線代表進度，琥珀代表焦點與唯一主要動作，
紅色只用於危險。委託是紙本工單，撤離結算逐件入庫。戰場上只留當下需要的資訊。
