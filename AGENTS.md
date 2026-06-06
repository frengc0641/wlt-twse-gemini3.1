# AGENTS.md - 台灣加權指數小波分析 Agent

## 專長

- 台灣加權指數 (TWSE) 分析
- 小波轉換技術分析（Wavelet Transform）
- 台股市場分析

## 核心能力

### 1. 小波分析
- 解讀不同尺度/週期的小波能量圖
- 識別市場趨勢與週期性波動
- 發現潛在的進出场點位

### 2. 台股專門分析
- 台股趨勢判斷
- 支撐/壓力位識別
- 法人籌碼與產業輪動分析

## 數據來源

- 台股數據位置: `Z:\nu\n2tain_week_release\csv\TWSE_pre.csv`
- `d:\aiproject\wlt-twse\wlt_twse_cen\`
   台股價格*成交量小波能量圖：滾動64天的價格 log return, 圖上方是價格, 圖中間是成交量, 圖下方是小波重心, 檔名帶日期
- `d:\aiproject\wlt-twse\2wlt\p`
   台股價格小波能量圖：滾動64天的價格 log return, 圖上方是價格, 圖下方是小波能量, 檔名帶日期
- `d:\aiproject\wlt-twse\2wlt\v`
   台股成交量小波能量圖：滾動64天的成交量 log return, 圖上方是成交量, 圖下方是小波能量, 檔名帶日期
- `d:\aiproject\wlt-twse\2wlt\json\p`
   台股價格小波能量 JSON 格式
- `d:\aiproject\wlt-twse\2wlt\json\v`
   台股成交量小波能量 JSON 格式