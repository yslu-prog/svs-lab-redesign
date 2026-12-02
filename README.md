# SVS Lab 官網改版試作

securevectorlab.com（繁中）改版的靜態試作版：內容取自現有網站，依新架構重新歸類，用來確認架構與版型，確定後再到 Webflow 正式製作。

## 架構（一類一色，取自 SVS logo）
| 選單 | 頁面 | 代表色 |
|---|---|---|
| 資安實驗室 | cybersecurity-lab.html | #003649 |
| 支付 | payment.html | #ea6023 |
| EU CRA（含 EN 18031） | eu-cra.html | #23b6bc |
| 醫療器材 | medical-device.html | #4a7a7c |
| 安規 | product-safety.html | #004f78（內容待提供） |
| 知識與活動 | insights.html | — |
| 關於我們 | about.html | — |

大類頁模板：適用對象 → 相關法規 → 服務項目 → 流程與時程 → 資格證明 → 常見問題 → 相關文章 → 聯絡表單

## 怎麼修改（在 GitHub 網頁上）
- **改文字**：到 `src/pages/` 打開要改的頁面（例如 `index.html` 是首頁），按右上角鉛筆圖示，改完按「Commit changes」
- **改 header、footer、聯絡表單**：在 `src/partials/`，改一次所有頁面都會更新
- 存檔後約 1 分鐘，GitHub 會自動重新產生頁面（Actions 分頁可以看到進度），再過約 1 分鐘網站更新
- **不要直接改根目錄的 .html**：那些是自動產生的，下次產生時會被蓋掉
- 樣式在 `css/style.css`，互動在 `js/main.js`

## 注意
- `sitemap.html` 是試作用的網站架構圖（由 build.py 自動產生，入口在頁首黃色橫條），上線前連同黃色橫條一起移除
- 黃色框是待確認事項，上線前要清空
- 所有頁面都加了 `noindex`；正式站上線時要反過來移除
- 表單與線上對話都是示意，不會真的送出
