# 红果免费短剧 · 去广告 + 免登录共存版（com.phoenix.read.adfree）

基于本机 `com.phoenix.read` 7.3.7.32 (versionCode 73732) 的静态逆向修复工程。
身份以本地 APK 为准，未联网比对。**仅用于自有/已授权应用的安全研究与本地使用。**

## 成品与共存
- 包名：`com.phoenix.read.adfree`（与官方版 `com.phoenix.read` 并存，独立数据目录）
- 签名：独立自签 keystore（与官方签名不同，不可覆盖安装官方版）
- 版本：7.3.7.32 / 73732，arm64-v8a，minSdk 21 / targetSdk 35
- 预检判级：**B 部分可行**（客户端广告位与登录弹窗可静态关闭；会员/VIP 权益由服务端权威，不能真正解锁）

## 改动概览（29 处）
- 广告控制点 23 处：广告位总门 `yb3/a.checkAdAvailable`、`b`、`d`；`NsAdImpl` 的 `checkAdAvailable` 与 10 个 `enable*Ad()`；`AdAbSettingsHelper.d~h`；`SeriesPauseAdImpl.canShowPauseAd` / `enablePauseAd`；`z43/b.a`；`StoryAdController.insertStoryAdView` / `canInsertInCurrentScene`。
- 免登录/登录弹窗 6 处：`com/dragon/read/user/n1.a`、`AcctManager.forceLoginIfNeed` 恒 false；`ILoginHalfScreen$$Impl`、`IMeTabLoginGuide$$Impl`、`IAddBookshelfLoginGuide$$Impl`、`IGoldboxDialogLogin$$Impl` 的 `getConfig()` 恒 null。
- 完整清单见 [`patches/patch-list.tsv`](patches/patch-list.tsv)。

## 从原包复现构建
需要 `apktool 2.7`、`aapt2`、`zipalign`、`apksigner`、`python3`，以及 `apk-reverse` 技能脚本目录（可用 `APK_REVERSE_SKILL` 指定）。

```sh
# 1. 从本机取出 base.apk（示例 Android 路径，按实际路径替换）
APK=/data/app/.../com.phoenix.read-.../base.apk
cp "$APK" base.apk

# 2. 解包（大包 smali 约 26 万文件，建议 8GB 堆）
java -Xmx8g -cp "/usr/share/apktool/*" brut.apktool.Main d -f base.apk -o apktool_out

# 3. 改名共存 + 打补丁
python3 scripts/rename_package.py apktool_out
python3 scripts/apply_patches.py apktool_out

# 4. 重打包 / 对齐 / 自签
java -Xmx8g -cp "/usr/share/apktool/*" brut.apktool.Main b apktool_out -o raw.apk --use-aapt2
zipalign -p -f 4 raw.apk aligned.apk
keytool -genkeypair -keystore mod.ks -alias mod -keyalg RSA -keysize 2048 -validity 10000 -storepass modmod1 -keypass modmod1 -dname "CN=Mod, OU=Mod, O=Mod, L=CN"
apksigner sign --ks mod.ks --ks-pass pass:modmod1 --key-pass pass:modmod1 --out adfree.apk aligned.apk
apksigner verify adfree.apk
```

## 已知限制
- 服务端强制下发的激励广告、登录墙或 VIP 权益无法仅靠本地改包彻底消除；可能出现“不弹广告也不解锁”或某些功能要求重新登录。
- 改包名后，微信/抖音/推送/支付等与包名强绑定的第三方回调可能失效。
- 自签导致原有登录态不共享，需在共存版内单独登录或使用免登录入口；升级官方版需重新打补丁。

## 资料
- [`docs/预检报告.md`](docs/预检报告.md)：身份卡、广告 SDK 分布、判级依据
- [`patches/applied-patches.txt`](patches/applied-patches.txt)：原始补丁标记快照
- [`scripts/patch_method.py`](scripts/patch_method.py)：补丁器
