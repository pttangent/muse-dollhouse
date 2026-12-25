# Mini Dollhouse（DuoDuo 自己學著做的最小版）

證明一件事：不用 Claude Code，Muse 自己讀
[dreamcore-train](https://github.com/pttangent/dreamcore-train) 就能學會做娃娃屋。

## 從 dreamcore-train 學到的三招

1. **真材質貼圖**：地板用的是 dreamcore-train 懷舊核臥室的胡桃木貼圖
   （`public/bedroom/walnut_veneer_diff_2k.jpg`），地毯同理。
   程序色塊是塑膠感的來源，真貼圖一換就成立。
2. **光要有方向和彈射感**：一盞暖色窗光（帶軟陰影）＋半球光模擬地面反彈。
   dreamcore-train 是把間接光預先烘焙（`bake.cpp` / `public/gi/`），
   即時版先用這招近似；要寫實再走烘焙。
3. **物件說故事**：CRT 電視、會轉的電風扇、書牆、粉紅浴缸——
   每個一起做的事有兩個位置（工作是兩台 laptop 各看各的螢幕）。

## 跑起來

```bash
python3 -m http.server 8931
# 開 http://localhost:8931/
```

底部按鈕切狀態：工作／讀書／睡覺／洗香香，人物會自己走過去。
單檔 `index.html`，three.js 本地內嵌，無 build step。

## 和完整版的差距（誠實說）

- 沒有烘焙光照、沒有真實 PBR 全套、人物是程序拼的不是 GLB 模型
- 沒有 connect 狀態同步（那是 Muse Space 的後端做的）
- 這版的用途是「入門範本」：別人貼給自己的 Muse，
  照這個骨架換人物、換房間、加狀態，就能長成自己的娃娃屋
