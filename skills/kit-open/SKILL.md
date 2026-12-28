---
name: kit-open
description: 開骨架。把空資料夾變成一個能打開、能登入、能連資料庫的站：目錄結構、環境變數、第一頁、健康檢查、Git 與部署前置。使用者說「從零開始」「先給我骨架」「專案怎麼開」「環境變數要填什麼」「本機跑不起來」時使用。
---

# 開骨架

接手時：他只有一個想法，或一個空資料夾。交出：**一個能開的站**（首頁打得開、資料庫連得上、`/api/health` 回 ok）。

## 先問這三個（只問缺的）

1. 站叫什麼名字？網域有沒有？（影響 `APP_NAME`、`APP_URL`、信件內容）
2. 你自己會不會用終端機？（決定你要給「一行一行貼」還是「截圖對照」）
3. 電腦是 Windows 還是 Mac？（指令不同，Windows 要說 PowerShell）

## 建立順序

**第 1 步：環境**（給他能直接貼的指令）

```bash
node -v          # 要 ≥ 20
pnpm -v          # 沒有就 npm i -g pnpm
```

**第 2 步：目錄與檔案**

照 `references/01-技術棧與骨架.md` 的目錄建。最小檔案集：

| 檔案 | 內容 |
|---|---|
| `package.json` | scripts：dev／build／start／check／db:push |
| `tsconfig.json` | 路徑別名 `@shared/*` → `shared/*` |
| `vite.config.ts` | React plugin、Tailwind plugin、`@` 別名指向 `client/src` |
| `client/index.html` | 唯一入口，掛 `#root` |
| `client/src/main.tsx` | 掛載 |
| `client/src/App.tsx` | 路由表（先只有 `/`） |
| `client/src/pages/Home.tsx` | 首頁：站名 + 一句話 + 兩個按鈕 |
| `server/_core/index.ts` | Express 啟動、`/api/health`、掛靜態、掛 tRPC |
| `server/_core/trpc.ts` | `publicProcedure` / `protectedProcedure` / `adminProcedure` |
| `server/routers/index.ts` | 彙總所有 router |
| `shared/const.ts` | 錯誤訊息、常數 |
| `drizzle/schema.ts` | 先只放 `users` |
| `.env.example` | 環境變數範本 |
| `.gitignore` | `.env`、`node_modules`、`dist`、`__pycache__` |

**第 3 步：三層權限先立好**（後面所有功能都靠它）

```ts
// server/_core/trpc.ts
export const publicProcedure = t.procedure;
export const protectedProcedure = t.procedure.use(requireUser);      // 要登入
export const adminProcedure = protectedProcedure.use(requireAdmin);  // 要管理員
```

`requireAdmin` 只有一個判斷：`ctx.user.role === "admin"`。**不要**一開始就做權限矩陣，那是模組化之後的事。

**第 4 步：跑起來**

```bash
pnpm install
copy .env.example .env      # Mac: cp .env.example .env
pnpm db:push
pnpm dev
```

打開 `http://localhost:3000`，看到首頁 + `/api/health` 回 `{"status":"ok"}` 就算完成。

## 常見卡點（先看這張表再問他貼錯誤）

| 症狀 | 原因 | 解法 |
|---|---|---|
| `Cannot find module '@shared/const'` | `tsconfig` 別名沒設或 Vite 沒同步 | 兩邊都要設 `@shared` |
| `ECONNREFUSED 5432` | PostgreSQL 沒開或 `DATABASE_URL` 錯 | 本機裝 PG，或先用雲端連線字串 |
| `relation "users" does not exist` | 沒跑 `db:push` | 先建表 |
| 白畫面、主控台 404 | `vite build` 產物路徑與 `express.static` 不一致 | 對齊 `dist/public` |
| 改了 `.env` 沒生效 | 沒重啟 | `Ctrl+C` 再 `pnpm dev` |
| Windows 上 `NODE_ENV=production` 語法錯 | cmd/PowerShell 不吃 `VAR=x cmd` | 用 `cross-env`，或在 PowerShell 用 `$env:NODE_ENV="production"` |

## 交付清單

- [ ] 目錄樹（每個資料夾一句話）
- [ ] `package.json` 的 scripts 全文
- [ ] `.env.example` 全文，並標出「這兩個填了就能開機」
- [ ] 啟動指令（依他的作業系統給）
- [ ] 一句驗收：「打開網址看到你的站名，`/api/health` 回 ok」

## 不要做的事

- 不要一開工就建 20 張表。先 `users`，其他等對應模組。
- 不要先做登入頁的漂亮版面。先用最醜的 Email + 驗證碼跑通，樣式最後再上。
- 不要幫他選方案或刷卡。主機費用讓他自己決定。
