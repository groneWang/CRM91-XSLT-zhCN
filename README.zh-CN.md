# CRM 9.1 本地部署｜XSLT 兼容补丁

简体中文版作者：**grone**。版本 1.0.1.4，基于 [benizz0/XSLT-Patch-Dynamics-365 1.0.1.2](https://github.com/benizz0/XSLT-Patch-Dynamics-365/tree/ea54d877520a851c112d6c38b34cebcaa600c9e8)。非微软官方补丁，未在真实组织中验证。随包分发时保留 NOTICES.txt。

## 导入前

- 仅用于 CRM 9.1 本地部署、组织基础语言为简体中文（2052）的开发或测试组织。用户显示语言不是组织基础语言。请核对地址栏中的服务器、端口和组织，勿将开发环境与其他环境混用。
- 这是应用级功能区定制，不是仅针对某个实体。发布者显示名为 `grone`，保留上游唯一名 `XSLT_Patch`、发布者唯一名 `Benizz0` 和 Web 资源 ID。已有同名发布者时 CRM 可能仍显示原名称。若已有同名解决方案，请先核对版本、依赖和升级计划，不要直接覆盖。导入前准备可还原的组织备份。
- 脚本会在同源窗口和 iframe 中按需执行本地 Web 资源及 WebAssembly，跟踪弹窗。请按组织要求评审源码和浏览器兼容性；若站点策略不允许，不要降低安全策略来强行启用。

## 导入和验收

1. 在开发组织进入“设置 → 解决方案 → 导入”，选择 `XSLT_Patch_1_0_1_4_crm91_zhCN_managed.zip`，不要解压或导入整个目录。确认类型为托管，按向导完成。若提示错误，保存导入日志并停止。托管定制导入后通常自动发布，无需发布其他人的待发布定制。
2. 关闭旧 CRM 标签页，重新登录并强制刷新。用 Chrome 默认设置先从实体列表点击“高级查找”，确认顶部按钮、选择实体、添加条件、查询结果都正常。再新开一个标签页，粘贴同一开发组织的 `main.aspx?appid=…&pagetype=AdvancedFind` 直链单独验证。检查普通列表、表单和常用报表有无回归。
3. 直链补充逻辑只在没有打开者的高级查找标签页生效，仍要求 CRM 加载 `bnz_/xsltpatch/loader.js`。如果直链失败而列表入口正常，先使用列表入口。检查 F12 → 网络中的 `loader.js` 和 `xsltpolyfill.js` 是否成功，以及控制台是否仍有 ActiveXObject 错误。不要将含有业务数据的日志直接对外发送。
4. 在主窗口 F12 控制台运行 `window.bnz?.XsltPatch?.diagnostics()`。返回 `undefined` 时先确认控制台的窗口上下文及脚本是否加载。若浏览器原生 XSLT 可用，自动模式下 `active: false` 属于正常现象。

## 停用与回退

仅在当前浏览器、当前站点临时停用：先记录 `localStorage.getItem('bnz.xsltpatch.config')` 的原始值，再执行 `localStorage.setItem('bnz.xsltpatch.config', '{"mode":"off"}')`，关闭该站点的标签页并重新打开。该设置影响同源的所有组织。恢复时写回原值；原来为 `null` 时执行 `localStorage.removeItem('bnz.xsltpatch.config')`。这不会卸载解决方案。

若本次为全新安装，管理员可在检查依赖后卸载该托管解决方案，重新打开 CRM 验证。若为升级，不要按全新安装的方式卸载，按预先验证的回退计划处理。

## 本地验证与复建

Chrome 158 和 Edge 159 的模拟测试通过，覆盖未加载补丁时的错误对照、直链加载、弹窗、子页面和报表。模拟测试不验证实际 CRM 导入、站点策略或真实按钮渲染。ZIP 已检查完整性、XML、目标版本、语言、托管标记及资源引用。相邻 `.sha256` 文件用于核对文件完整性，不是数字签名。

使用 Node.js 24 和 Python 3，在仓库根目录依次运行 `npm ci --ignore-scripts`、`npm test`、`node scripts/build.mjs --target 9.1 --managed`、`python scripts/package_zhcn.py`，在 `dist/zh-CN` 取得交付包。
