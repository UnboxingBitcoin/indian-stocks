# India Gann chart: UI checklist

Every UI problem raised so far, the rule that fixes it, and what to check before publishing.
Check on three sizes each time: phone (390x844 and 411x860), iPad (820x1180 and 1180x820), desktop (1440x900).
Shares the chart rules of the Crypto Gann site (its docs/UI-CHECKLIST.md). Last updated: 13 Dec 2026 (TradingView-style bottom).

## Rules

### Layout and toolbars
1. **Timeframes and tools sit at the bottom of the chart**, not above it (raised Dec 13). Since the TradingView-style bar (rule 18) they are one row: the timeframe wheel steps through the starred timeframes, and the full list with stars opens from a tap on the timeframe.
   - Check: nothing wraps or spills past the card edge at 360, 390 and 430 px wide.
2. (Replaced by rule 18: there is no separate timeframe strip any more.)
2a. **On touch screens in full screen, Auto/Log/Invert/Cubes/full screen sit in their own row at the very bottom**, with the wheels above it, clear of the phone's home swipe (Crypto PR 31, Dec 14). Off full screen and on desktop they stay inside the chart.
3. **The wheels loop** (smallest comes after biggest and back).
4. **Every tap target is at least 26 px**, 36 px or more for anything used often.

### Chart view
5. **The view stays put when changing timeframe or toggling Cubes** (raised Dec 13). Reset brings back the default zoom, fitted prices and the latest bar.
5a. **A timeframe change keeps the price column's top and bottom prices**, in Normal and Log, and Auto turns off; tap Auto to fit the new candles ("I don't want it to scale vertically", Crypto PR 33, Dec 14).
5b. **Auto fits the price column and every indicator panel** (Dec 14: "Pressing auto only resets the chart but not the indicator", both Gann sites). One tap on Auto (bottom row or ••• › Price column) refits RSI, MACD and every other panel too, and forgets a panel range that was dragged; the toast says "Price and indicator columns fitted" when panels are open. It stays fitted after a reload.
6. **Empty space right of the latest candle is 14 bars** on every timeframe (raised twice: 4x was too much).
7. **Log and Invert apply to the price panel only.** New indicator panels are forced to Normal and not inverted. (Log was leaking into RSI and squashing it into a thin strip.)
8. **Range indicators like RSI fill their panel 0 to 100**, with 3% margin top and bottom and the 30 to 70 zone shaded. Panels are 180 px on phones and 200 px on bigger screens.
9. **Gann Cubes & Squares lines are thin and solid:** primary 40%, secondary light cyan 30%, tertiary 20%. Line thickness and opacity are settings.
10. **Log mode never blanks the chart** (it did on 15m and with Cubes, from a stretched price column).
11. **Every indicator line has its own thickness** (1 to 4 px). EMA and SMA each hold 8 lines that switch on and off one by one.

### Sheets and the keyboard
12. **A sheet never hides behind the on-screen keyboard** (raised Dec 13: the indicator search was covered). Sheets size themselves to the visible part of the screen (visualViewport), and a focused field scrolls into view. The page also asks Android to shrink the layout when the keyboard opens (interactive-widget=resizes-content).
   - **Do not rely on the browser reporting the keyboard** (raised again Dec 13, after PR 14). Some Android browsers and app wrappers (the APK's WebView) never report it. So on any touch screen, the moment a text field in a sheet gets focus, the sheet moves to the top of the screen and stays within the top half. It goes back down once the field loses focus.
   - Check: indicator search, indicator settings number fields, the custom interval number field, the drawing text box. With the keyboard up, the field and the list under it stay visible. Test both with the keyboard reported and with it not reported.
13. **Toasts never cover a sheet's rows.** While a sheet is open, toasts show at the top of the screen.
14. **Sheets slide up from the bottom on phones and centre on screens 700 px and wider**, and never run taller than the visible screen.
15. **A sheet closes from a tap outside only when the finger also went down outside it.** A sheet that moves under the finger (keyboard opening, layout change) must never close itself.

### Feedback while swiping
16. **The wheel shows a big rolling timeframe list over the chart while you swipe**, which follows your finger and fades out when you let go. Size (raised Dec 13, 20% smaller than first built): selected row 32 px, other rows 24 px, row spacing 42 px, highlight band 120x45 px.
17a. **The timeframe wheel turns slower than the finger on phones** (raised Dec 13, too fast on iPhone): 40% slower on iPhone and iPad, 20% slower on Android, normal speed with a mouse. The stock wheel keeps its speed.
17aa. **The stock wheel turns 30% slower on iPhone and iPad** (Crypto PR 32). Wheel tick sound at 7.5% ("make it even 70% lower" than 25%, Dec 14).
17b. **Auto leaves space above and below the candles**: the price pane keeps 18% empty at the top and 26% at the bottom, with volume in the bottom 16%, so candles never touch the edges or the volume bars.
17c. **Zoom and the price column are 40% faster than the chart library's own** (raised Dec 13, too slow on phone): pinch zoom, mouse-wheel zoom and dragging up or down on the price column, in every mode, by touch or mouse. Done by two small patches in the vendored library that read `self.__lwcZoom` (2.1 since Dec 13 round 3: 50% faster again) and `self.__lwcScale` (1.4), the same as on Crypto Gann. If the library is ever updated, re-apply the patches.
17d. **A watchlist button (TradingView's list icon) is the first icon in the right pill**, before the pencil, and opens all watchlists (raised Dec 13). (Dec 14: the top ticker is gone; this button is the way in.)
17e. **Room under the chart for the timeframe wheel** (raised Dec 13, iPhone): the bottom bar has 8 px above and 18 px under the pills, and the wheels are 54 px tall. In full screen the card pads only the top and sides for the safe area, and the bar pads the safe area plus 8 px (at least 18 px), so the pills sit clear of the iPhone home bar. Same values on Crypto Gann. An earlier version (safe area minus 16 px) left too little space to turn the wheel.
17f. **Price labels on the price column never cover each other** (raised Dec 13, with a TradingView screenshot): Gann levels and horizontal lines each get one label, in price order, moved apart just enough to be read. The last price label stays on its price and the others make room for it.
17g. **Saved things survive site updates** (raised Dec 13): settings, indicators, drawings and watchlists stay in the same keys (ig-chart, ig-draw:<stock>) forever; never rename a key or drop a saved field. The page asks the browser to keep its storage, and keeps a second copy in IndexedDB that is put back if the main copy comes back empty.
17h. **The indicator list folds up** (raised Dec 13): a small ⌃ under the indicator rows folds them into one "⌄ n" button (n = number of indicators, lower panel legends fold too); tapping it opens them again. Remembered.
17i. **Indicator panel scales stay where they are dragged** (raised Dec 13): RSI and every other lower panel starts on its default scale; once dragged it stays there (saved with the indicator) until a double tap on that scale or Reset.
17. **Haptic tick on each wheel step.** Since iOS 26.5 a switch toggled by code no longer ticks, so each wheel is covered by an invisible real switch (input.wh-hap): a tap on a wheel ticks; swipe steps tick only on Android and on iPhones before iOS 26.5. Android: vibration. iPhone: works on iOS 18 or later in Safari, mainly when the finger lands or lifts, because iPhone only allows it on a real tap. iPad: no web haptics at all, because iPads have no vibration motor.
17j. **Space right of the last candle is 18 bars** (raised Dec 13, 30% more than 14). Same on Crypto Gann.
   - **Future dates on the time axis** (Dec 14): 500 empty bars after the latest candle, so dates show to the right and the chart scrolls into the future; drawings can be placed there. India counts trading sessions only (9:15 to 15:30, Mon to Fri; holidays not known ahead). A new candle moves the view on when the latest candle is in sight.
17k. **One Invert flips everything** (raised Dec 14, same as Crypto Gann): the chart's Invert button (bottom right and in •••) turns the price and every indicator panel (RSI, MACD…) upside down together, and one more tap flips them all back. Panels have no Invert of their own any more; an old saved panel invert is ignored. Log is for the price only.
17l. **Cubes near price** (Cubes across the whole chart off): 2 primary and 2 secondary cubes above the price and 2 below, 4 tertiary above and 4 below.
17m. **Two timeframe wheels in the left pill**: the first holds starred timeframes up to 1M, the second 3D and longer (3D to 1M are on both). The wheel not in use greys its item and rests on the last timeframe used in it. The wheels fill the pill, so there is no gap before the watchlist button; timeframe wheels are 62 px (56 px under 400 px) with a 19 px label. The pill's badge is hidden under 430 px.
17n. **The site opens on the Chart tab in full screen.** The full-screen button or Back leaves full screen.
17o. **Desktop (mouse, 1000 px and wider)**: starred timeframes as a row at the top left with ▾ for all intervals, like TradingView; no timeframe wheels. The mouse wheel over a price column stretches or squeezes that panel's prices, 5% a notch, without zooming time.
17p. **Each lower panel's legend has its own fold arrow** (⌃ folds it to "⌄ name"), remembered per indicator (inst.fold).
17q. **Indicator colours use a colour sheet**: 80 colours like TradingView (greys, brights, 6 rows of shades), + for a custom colour, and an Opacity bar with a % box. Saved as #rrggbb or #rrggbbaa.
17r. **While a wheel turns, the big rolling list is ink (dark), never blue.**
17s. Every step of the timeframe and stock wheels plays a soft tick at 0.5% volume (20%, then a quarter, then a tenth) (Web Audio, ambient session so music keeps playing; the phone's silent switch mutes it). The first tap on the page wakes the sound.
17t. After any chart change, check that dragging and mouse-wheel scrolling on the price column and on indicator panel columns (RSI) still stretch the scale, on phone, iPad and desktop.
17u. Removing an indicator takes its lines off the chart at once, for overlay indicators (EMA, Bollinger) and panel ones (RSI) alike.
17v. **No top bar over the chart** (raised Dec 14, same as Crypto Gann). The legend's first line shows a live dot, the stock symbol, price and day change in green or red, timeframe and exchange (exchange hidden at 420 px and below). Auto, Log, Invert, then Cubes and full screen sit at the chart's bottom right, the same order as Crypto Gann. Reset chart and ☆ add-to-watchlist are in •••; the list button opens watchlists. On desktop the starred timeframes sit in the left pill after the stock name. The chart is about 60 px taller.
17w. **On touch screens (phones and iPad) in full screen the bottom pills sit 46 px above the screen edge** (raised Dec 14, was 18 px), so the swipe-up strip doesn't cover the wheels: max(46px, safe area + 14px). Same as the Crypto Gann Android app and mobile page. Desktop keeps 18 px.
17x. **A timeframe change keeps the last candle's spot and zoom** (raised Dec 14, same as Crypto Gann PR 28). When the last candle is on screen, the new timeframe opens with the last candle at the same distance from the right edge and the same number of bars in view.
17y. **A timeframe change keeps the date when looking back in history** (raised Dec 14, same as Crypto Gann PR 29). Example: 3D in March 2020, then 1D opens on March 2020. Older candles are loaded back to that date (Upstox has minute and hour candles from 2022; days, weeks and months from 2000). If a timeframe can't reach the date, or would need more than 75,000 candles, it opens on the latest candle, never the oldest.
17z. **Fast timeframe switching** (raised Dec 14, same as Crypto Gann PR 27): the last 10 charts are kept in memory for the day, the timeframes either side of the wheel are fetched in the background, and the timeframe the wheel rests on is fetched while the finger holds it. A kept chart only fetches today's candles. Live updates redraw the legend at most once a frame. The big wheel list shows only in a strip over the lowest panel (RSI) and the dates, with a light blur.
   - Check: switching back to a timeframe seen in the last minutes appears at once, and the strip never covers the price candles.

### Stocks and watchlists (India only)
18. **The chart follows TradingView's phone app** (raised Dec 13, with screenshots). (Dec 14: the top bar was removed, see 17v.) On the Chart tab the India Gann title is hidden so the ticker is at the top. Bottom: two rounded pills. The left pill holds the badge, the stock wheel and the timeframe wheel (each shows the item above and below; tap the stock to search, the timeframe for all intervals and Add custom interval). The right pill holds pencil, indicators and •••. No horizontal timeframe bar. Drawing tools run down the left of the chart, with round undo and redo buttons under them. Auto, Log and Invert sit as small buttons at the bottom right of the chart (user wants them on the main page, Dec 13), and also in •••. ••• holds chart type, Cubes settings, stocks and intervals.
   - Check: the bar stays on one line, nothing past the card edge at 360, 390 and 430 px.
19. **Search sheets open from the top on phones** (raised Dec 13), so the keyboard never covers the search box.
20. **Several named watchlists**, saved per browser. ☆ adds or removes the current stock; ☆ on any search row adds it to the selected list.
21. **The stock wheel steps through the selected watchlist** the same way the timeframe wheel steps through timeframes, with the same rolling list and haptic tick.
22. **Watchlist tab in the bottom menu** (raised Dec 13): the selected list with last price and day change; tap a stock to open its chart. Indices stays the first screen.
22a. **Built-in Indices watchlist** (raised Dec 14): the first list, with 33 indices: Nifty 50, Nifty Bank, Nifty 100, Nifty Next 50, Nifty 500, Nifty IT, Nifty Auto, Nifty Realty, BSE SENSEX, BSE BANKEX, then the other Nifty sector, midcap and smallcap indices and India VIX. It is added once for everyone (saved flag idxWl) and selected; an existing list is kept after it. If deleted it stays deleted. It works like any other list: edit, rename, wheel, tap to open the chart.
22b. **One watchlist per index with its stocks** (raised Dec 14: "make the watch list for all the indices and their constituents separately"), right after Indices, built from members.json on the `chart` branch. Each list is added once; a deleted one stays deleted; its stocks update when the index changes. Lists with fewer than 5 known stocks are skipped.
22c. **Nostr sign-in (••• › Account)** (Dec 14, user picked Nostr first): create a key, paste an nsec, or a browser extension. Watchlists, drawings and chart settings sync encrypted (NIP-44 to self, kind 30078, d-tags ig1:set and ig1:d:<stock>, t-tag india-gann) on 4 relays. A copy always stays on the device; signing out keeps it. On the first sign-in, both devices' watchlists and drawings are put together, nothing dropped. The open stock and recent list stay per device.
22d. **Price alerts, any stock or index** (Dec 14: "set this same notification with the India Gantt chart", same as Crypto Gann). Tap the chart (or hover on a computer) and a **+** shows beside the price column at that height; tap it to set an alert there for the stock on screen. Nothing is drawn. The bell in the right button row (between Indicators and •••) lists every alert with its stock (count on the bell): add by price for the stock on screen, change a price, delete, and a "Went off" history. Alerts are saved on this device and on Nostr (kind 30078, d "ig1:alerts", t "india-gann-alerts"), encrypted to a key made from the ntfy topic, so only the watcher can read them. Setup once: signed in with Nostr, and the same ntfy topic as the India cube alerts pasted in the bell sheet (Send test checks it; the topic syncs to other devices with the other settings). The "India primary cube alerts" GitHub job reads the list every 30 seconds and, in market hours, reads each alerted stock's Upstox 1-minute candles about every 10 seconds (Yahoo quotes as back-up for stocks and the main indices); each alert sends one ntfy notification; the first list gets "India chart alerts are connected". Alerts that went off move to History within a few minutes (fired.json on the india-alerts branch).
22e. **Motion, after Animate UI, same as Crypto Gann** (Dec 14: "Add all five"; Dec 19: "Publish" after trying them on Crypto; plain JS and CSS in motion.js, no library). Sheets slide up from the bottom (fade and lift on iPad and computer; the phone search sheet drops from the top) and slide away when closed; one sheet replacing another swaps without a slide. The live price (the legend's C) rolls its changed digits in, green going up and red going down; hovering an older candle shows it plain. The bell rings when an alert is set or goes off, and its count bounces. A highlight glides between the bottom menu's icons, the computer timeframe buttons, the chips and the watchlist tabs. Toasts slide up with a small spring and slide away. Phones set to reduce motion see none of it.
23. **The bottom menu is flat like TradingView's**: full width, icon over label, the open tab's icon in a filled tile, Watchlist just before Chart.
   - Check: six buttons fit at 360 px and the chart bar never runs under the menu.

## Check before every publish
- [ ] Phone, iPad portrait, iPad landscape and desktop screenshots of: chart, indicator list, indicator list with keyboard, indicator settings, intervals, drawing tools, full screen.
- [ ] No sideways scrolling of the page or inside any sheet.
- [ ] No button or field off the screen edge.
- [ ] Every text field stays above the keyboard, also when the browser does not report the keyboard.
- [ ] Tapping a field in a sheet never closes the sheet.
- [ ] RSI reads 0 to 100 in Normal and Log mode and in full screen.
- [ ] Timeframe change and Cubes toggle keep the view.
- [ ] Wheel: swipe up and down, tap top and bottom, loop at both ends, rolling list shows and fades.
- [ ] Watchlists: add, remove, rename, delete, switch; wheel steps through the list; Watchlist tab shows prices and opens the chart.
- [ ] No errors in the browser console.
- [ ] chart.js?v and style.css?v bumped in index.html, so phones load the new files (the site can be cached for up to 10 minutes after publishing).

## Dec 15
   - **Nostr sync stays under relay limits** (Dec 15): changes are saved 20 s after the last one, at most once a minute; a Sync button (orange dot) shows at the chart top right while changes wait, tap to save now; each relay gets at most one message every 1.5 s and 12 a minute; a relay that says "rate limited" is left alone 2 min, then 4, 8… up to 30; other devices' changes are checked on opening and then at most every 10 min, newer events only.
   - **EMA and SMA lines default to 1 px at 50% opacity** (Dec 15); legend numbers stay solid.
   - **India: Auto, Log, Invert sit at the bottom right** before Cubes and Full screen, same as Crypto Gann.
   - **Bottom bar fits 401-440 px phones** (Dec 15): compact button and wheel sizes apply up to 440 px, so the second timeframe wheel is never cut off (was clipped at 411 px).
   - **Wheel card like TradingView** (Dec 15, as on Crypto Gann PR 42): small card (164 x 176 px, stocks 200 px) in the middle of the chart, full names, left aligned, the one in use 16 px bold, others 14 px fading; replaces the strip over the RSI area.
   - **EMA quick button** (Dec 15) after Invert, before Cubes: lit when any EMA shows; tap hides or shows every EMA (settings kept), or adds EMA if there is none.
   - Bottom bar at 320-370 px keeps its smaller sizes after the 440 px block (second wheel fits at 320 and 360).
   - **MACD quick button** (Dec 15) after EMA: same behaviour as EMA. Row: Auto Log Invert EMA MACD ◆ ⤢, fits at 320 px.
   - **Lower panels 40% shorter by default** (Dec 15): 108 px on phones, 120 px on bigger screens (was 180/200). Drag the line between panels to resize; the height is kept per indicator (inst.ph). Reset in ••• brings back the default.
   - Lower panels then made 15% taller (Dec 15): 124 px on phones, 138 px on bigger screens.
   - **Panel heights only change from the line between panels** (Dec 15 fix): heights read at finger-down and after lift, saved height moved by the difference. Before, any touch (e.g. dragging the RSI price column) saved a slightly smaller height and the panel shrank on every touch. Heights saved before the fix were cleared once (S.phv=2).
   - **RSI opens zoomed to 20-80** (Dec 15, d.view on RSI): no margins; drag its price column to see 0-100; double tap or Auto goes back to 20-80. Other 0-100 indicators keep the full range.
   - **Right space stays 18 bars as new candles arrive** (Dec 15 fix): drawAll keeps the latest candle the same distance from the right edge when it was in sight. Since the future dates (empty bars) went in, the chart library no longer moved the view for new candles, so live refreshes and catch-ups ate the space one bar at a time.
   - **tests/ui_check.py** (Dec 15) runs before every publish and on every pull request (UI check workflow): right space after load, timeframe changes, new and live candles, buttons; RSI 20-80; panel heights vs price-column drags; bottom bar at 320-430 px; no page errors.
   - RSI default view changed to 15-85 (Dec 15).
   - **First Nostr sync on a device takes the relays' chart settings** (Dec 15 fix): before, the newer copy won, and a new device's untouched defaults were usually newer, so signing in on the Mac replaced the phone's RSI settings everywhere. Only watchlists the device has are added. tests/sync_check.py checks this with two devices.
   - **Computer: symbol and timeframe bar at the top left** (Dec 15), like TradingView desktop (mouse, wide screen).
   - **Keyboard timeframes** (Dec 15): type 5, 15, 60, 4h, D, W, M, 3M… then Enter; Backspace, Esc. A box shows what you typed. Lowercase m = minutes, capital M = months; new ones are added as custom intervals.
   - **Keyboard symbol search** (Dec 15): typing a letter opens symbol search with it (NIFTY, RELIANCE, BTC…); Enter opens the top result. Timeframes now start with a number (1D, 1W, 1M).
   - Auto shows no "fitted" message (Dec 16).
   - **Alert + half size, only while touching** (Dec 16): 12 px with a mouse, 16 px on phones (invisible ring for tapping); on phones it goes 1.2 s after the finger lifts (time to tap it).
   - **Timeframe wheels swapped** (Dec 16): the longer one (3D and up) on the left, the shorter one on the right.
   - **Key levels** (Dec 16): button with a three-line icon after MACD. Lines for today O/H/L (DO DH DL), yesterday O/H/L/C (PD…), this week and last week (W, PW, week from Monday), this month and last month (M, PM). Current solid, previous dashed; labels at the right end of each line; colours Day blue, Week orange, Month purple; settings to switch groups, colours, thickness, labels. Daily candles fetched once a minute while on; current highs and lows follow the live price.
- Key levels (Dec 16): all lines solid at 50% opacity; day black, week green, month red, new quarter purple; opacity slider per group in settings.
- Chart background clean white, no grid lines (Dec 17).
- Swipe the coin/stock wheel left or right to change the watchlist: the TradingView-style card lists the watchlists, the first symbol of the new list opens (Dec 17). Legend no longer errors on a stale candle while a symbol loads.
- Watchlist swipe step 28 px of finger travel (was 56), 2x faster (Dec 17).
- Watchlist swipe step 19 px (was 28; 50% faster, Dec 17).
- [ ] **Tiny crosshair dots** (Dec 19: "i need that dot extremely small but existing", same as Crypto Gann). Where the crosshair meets a line (moving averages, RSI and every other indicator line, and the Line and Area chart types) the dot is 3 px with no white ring, in the line's colour, instead of the big ringed dot.
- [ ] **Log on its own at the far bottom left; MACD half as wide; Key levels wider** (Dec 19: "Need the log button on the extreme bottom left, I don't use it much ... Want MACD button half the width, daily weekly level button little bit bigger in width"). Log sits alone at the left end of the bottom row (phones and iPad in full screen, and on the time axis otherwise); MACD is 30 px (26 px on phones under 371 px) with smaller text; the Key levels button is 46 px in full screen, 42 px otherwise (36 px on the smallest phones).
- [ ] **Panel height grip** (Dec 20: "Tapping rsi panel top line changes the width of it, i accidentally swipe it every time ... what about putting some horizontal small button on the top line of the rsi panel and in every indicator panel. Button in the center of the line."). The line above RSI, MACD and every lower panel no longer drags; a small pill in the middle of that line does: drag it up for a taller panel, down for a shorter one. The height is kept per indicator (and after reload). On touch the grip's area reaches more above the line than below, so the RSI gear stays easy to tap. No grip while drawing; a panel whose legend row is folded keeps its grip (fixed Dec 20: the grip was missing there).
