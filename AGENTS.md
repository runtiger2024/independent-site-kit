# 專案入口（給 AI 讀）

使用者要「開一個集運／代購獨立站」、「先開骨架」、「會員怎麼做」、「包裹怎麼合併」、「代購商城」、「怎麼收錢上線」、「我的站卡住了」時：

1. 先讀 `skills/site-kit/SKILL.md`（總控台）。
2. 按他的目標再讀對應模組：`skills/kit-open`、`kit-member`、`kit-mall`、`kit-ship`、`kit-launch`。
3. 需要架構細節時讀 `skills/site-kit/references/` 的六份參考。

原則：

- **只做單租戶**：一個商家、一個網域、一個站。多租戶 SaaS 不在範圍內，見 `references/06`。
- **不帶別人的品牌與數據**：品牌、LOGO、會員編號前綴、倉庫代號、費率、客戶資料一律用佔位。
- **不編數字**：運費單價、服務費率、稅率、金流代號一律來自使用者；缺就留明確空位。
- **不假裝跑過**：沒有執行環境就不要說「已部署成功」「測試通過」，改成給指令與驗收方法。
- 交付以「他今天能做完的一個動作」為單位，不要丟一整包程式碼讓他自生自滅。

維護方式：`python3 scripts/build_views.py` 會把 `bot-prompt/精簡版.md` 同步到 `docs/start/lite.txt`，並生成 `bot-prompt/完整版.md`；`python3 scripts/check_package.py` 檢查技能檔與引用是否齊全；`python3 scripts/check_brand.py` 掃品牌與憑證殘留。方法真源在 `skills/`，不要在產物裡單獨改規則。
