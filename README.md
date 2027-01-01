# 红果免费短剧 · 去广告 + 无登录共存版（com.phoenix.read.adfree）

基于本机 `com.phoenix.read` 7.3.7.32 (versionCode 73732) 的静态逆向修复工程。
身份以本地 APK 为准，未联网比对。**仅用于自有/已授权应用的安全研究与本地使用。**

## 成品与共存
- 包名：`com.phoenix.read.adfree`（与官方版 `com.phoenix.read` 并存，独立数据目录）
- 签名：独立自签 keystore（与官方签名不同，不可覆盖安装官方版）
- 版本：7.3.7.32 / 73732，arm64-v8a，minSdk 21 / targetSdk 35
- 预检判级：**B 部分可行**（客户端广告位与登录模块可静态关闭/拦截；会员/VIP 等服务端权威权益不能真正解锁）

## 改动概览（v2：共 106 处补丁 = 23 处去广告 + 83 处 4 层彻底干掉登录模块）
- **去广告控制点（23 处）**：广告位总门 `yb3/a.checkAdAvailable`、`b`、`d`；`NsAdImpl` 的 `checkAdAvailable` 与 10 个 `enable*Ad()`；`AdAbSettingsHelper.d~h`；`SeriesPauseAdImpl.canShowPauseAd` / `enablePauseAd`；`z43/b.a`；`StoryAdController.insertStoryAdView` / `canInsertInCurrentScene`。
- **第 1 层 · 阻断全部登录跳转入口**：`com.dragon.read.util.j`（`e`/`f`/`g`/`j`）、`AcctManager` 全部 `openLoginActivity` 与 `requestDidOneKeyLogin`、`AccountServiceImpl`、`component.j`、`NsReaderBusinessDependImpl`、`NsShortVideoDependImpl`、`ReaderBusinessDependImpl`、`sa6.t4`、`OpenLoginModule`（H5/Lynx 桥接）、`mall.hostservice.n.showLogin`、`PayManager.gotoLogin` 以及 `NsMineImpl` 全部登录/召回/一键登录/抖音绑定方法。
- **第 2 层 · 干掉冷启动弹登录与各类诱导/弹窗触发**：
  - 切断 `MainFragmentActivity.onResume` -> `ga6.h`（`waitForIsHalfLoginDialogCanShow` 恒返回 `FALSE`）-> `p1`/`s1`（`ucenter_cold_start`）及 `MainFragmentActivity.v2()`；
  - `MineTabClickToLogin.a()` 恒返回 `enable=false` 默认实例（点击「我的」直接进入，不截停跳登录）；
  - 关闭字节诱导登录 SDK（`vg1.c` / `HongguoMineConfigImpl.shouldShowLogin`）、挽留弹窗（`BsLoginRetainServiceImpl`）、特权登录弹窗（`k84.i3`）、收藏/点赞强制登录（`NsShortVideoImpl.isForceLoginWhenCollect/Like`）、新用户冷启优化（`ColdStartNewUserLoginOpt`）以及 4 个登录弹窗配置（`ILoginHalfScreen` / `IMeTabLoginGuide` / `IAddBookshelfLoginGuide` / `IGoldboxDialogLogin`）。
- **第 3 层 · 8 个登录/授权 Activity 自毁兜底**：`LoginActivity`、`HalfScreenLoginActivity`、`HalfScreenBindDouyinActivity`、`ScanWebLoginConfirmActivity`、`DouYinMobileAuthActivity`、`DouYinAssociatedAuthActivity`、`DouYinWebAuthorizeActivity`、`TTWebAuthorizeActivity` 在 `onCreate` 的 `super.onCreate` 后立即无动画 `finish()` 返回。
- **第 4 层 · 3 个登录弹窗自毁兜底**：`DouyinLoginDialog`（`mine.ui.b`）、登录挽留弹窗（`mine.login.retain.p`）及 `LoginRetainDialogFragment` 在 `onCreate` 后立即 `dismiss()`。
- 完整清单见 [`patches/patch-list.tsv`](patches/patch-list.tsv)。

## 从原包复现构建
需要 `apktool 2.7`、`aapt2`、`zipalign`、`apksigner`、`python3`。

```sh
# 1. 从本机取出 base.apk（示例 Android 路径，按实际路径替换）
APK=/data/app/.../com.phoenix.read-.../base.apk
cp "$APK" base.apk

# 2. 解包（大包 smali 约 26 万文件，建议 8GB 堆）
java -Xmx8g -cp "/usr/share/apktool/*" brut.apktool.Main d -f base.apk -o apktool_out

# 3. 改名共存 + 去广告补丁 + 干掉登录模块补丁
python3 scripts/rename_package.py apktool_out
python3 scripts/apply_patches.py apktool_out
python3 scripts/patch_kill_login.py apktool_out
find apktool_out/smali* -name "*.smali.bak" -delete

# 4. 重打包 / 对齐 / 自签
java -Xmx8g -cp "/usr/share/apktool/*" brut.apktool.Main b apktool_out -o raw.apk --use-aapt2
zipalign -p -f 4 raw.apk aligned.apk
keytool -genkeypair -keystore mod.ks -alias mod -keyalg RSA -keysize 2048 -validity 10000 -storepass modmod1 -keypass modmod1 -dname "CN=Mod, OU=Mod, O=Mod, L=CN"
apksigner sign --ks mod.ks --ks-pass pass:modmod1 --key-pass pass:modmod1 --out adfree.apk aligned.apk
apksigner verify adfree.apk
```

## 已知限制
- 登录模块彻底干掉后，依赖服务端账号态的功能（如云端同步、评论发帖、提现等）将处于游客态无法登录。
- 服务端强制下发的激励广告或 VIP 权益无法仅靠本地改包解锁。
- 改包名后，微信/抖音/推送/支付等与包名强绑定的第三方回调可能失效；升级官方版需重新打补丁。

## 资料
- [`docs/预检报告.md`](docs/预检报告.md)：身份卡、广告 SDK 分布、判级依据
- [`patches/patch-list.tsv`](patches/patch-list.tsv)：全部补丁清单
- [`patches/applied-patches.txt`](patches/applied-patches.txt)：原始补丁标记快照
- [`scripts/apply_patches.py`](scripts/apply_patches.py)：去广告与基础免登录补丁脚本
- [`scripts/patch_kill_login.py`](scripts/patch_kill_login.py)：4 层登录模块干掉补丁脚本
- [`scripts/patch_method.py`](scripts/patch_method.py)：smali 补丁器
