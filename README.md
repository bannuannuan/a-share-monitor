# A股双模式信号监控台（免开机 · 完全免费 · 手机随时打开）

这套部署包基于 **GitHub Actions + GitHub Pages**，**0 费用、无需自己电脑开机**：
- **每个工作日 14:40（北京时间）**：云端自动拉取尾盘前最新数据，你 **14:45 打开手机网址** 就能看短线冰点信号是否达标；
- **每个工作日 15:25（北京时间）**：云端自动拉取当日收盘与成交额，锁定全天数据；
- 你的仓位、买入成本与止盈止损设置保存在你手机/电脑本地浏览器里，别人看不到。

---

## 5 分钟免费上线步骤

### 第 1 步：新建 GitHub 仓库
1. 打开 [https://github.com](https://github.com) 登录（没有账号免费注册一个）。
2. 点击右上角 **+** → **New repository**。
3. 仓库名填 `a-share-monitor`，选择 **Public（公开）**（GitHub Pages 免费版要求公开仓库），点击 **Create repository**。

### 第 2 步：上传本压缩包里的全部文件
- **方法 A（网页直接拖拽，最简单）**：在新仓库页面点击 `uploading an existing file`，把解压后的 `.github`、`scripts`、`docs`、`requirements.txt`、`README.md` 全部拖进去，点击 **Commit changes**。
  *(注意：如果网页上传看不到 `.github` 隐藏文件夹，建议用方法 B 或在 GitHub 网页手动新建 `.github/workflows/update_data.yml`。)*
- **方法 B（在 WorkBuddy 里一键推送，推荐）**：把解压后的文件夹在 WorkBuddy 打开，直接告诉 WorkBuddy：
  > “帮我把这个目录初始化为 git 仓库并推送到我的 GitHub 仓库 `https://github.com/你的用户名/a-share-monitor.git` 的 main 分支。”

### 第 3 步：开启 GitHub Pages（生成手机可访问的网址）
1. 进入仓库顶部的 **Settings** → 左侧点击 **Pages**。
2. 在 **Build and deployment → Branch** 下，选择 `main`，文件夹选择 **`/docs`**，点击 **Save**。
3. 等待约 1 分钟刷新页面，顶部会出现你的专属永久网址：
   `https://你的用户名.github.io/a-share-monitor/`

### 第 4 步：开启自动更新权限（让云端每天自动拉数据）
1. 进入仓库顶部的 **Settings** → 左侧点击 **Actions → General**。
2. 往下滑找到 **Workflow permissions**，勾选 **Read and write permissions**，点击 **Save**。
3. 以后每个工作日 **14:40** 和 **15:25** 会自动抓取最新行情；你也可以随时点仓库顶部的 **Actions → 更新A股双模式监控数据 → Run workflow** 手动立刻更新一次。

---

## 把网址变成手机桌面“App”
- **iPhone (Safari)**：打开你的网址 → 点底部「分享」图标 → 选择「添加到主屏幕」。
- **安卓手机 (Chrome/系统浏览器)**：打开你的网址 → 点右上角菜单 → 选择「添加到主屏幕」。

以后每天下午 **14:45** 点一下桌面图标，5 秒看完信号就关掉，彻底告别盯盘。
