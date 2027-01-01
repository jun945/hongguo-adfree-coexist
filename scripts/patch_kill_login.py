#!/usr/bin/env python3
"""Comprehensive 4-layer login module kill patcher for com.phoenix.read 7.3.7.32."""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEC = sys.argv[1] if len(sys.argv) > 1 else "apktool_out"
PATCH_METHOD = os.path.join(HERE, "patch_method.py")
MARK = "# === reverse-skill patch:"


def find_smali(cls_slash):
    rel = cls_slash.replace(".", "/") + ".smali"
    for entry in sorted(os.listdir(DEC)):
        if entry == "smali" or entry.startswith("smali_classes"):
            p = os.path.join(DEC, entry, rel)
            if os.path.isfile(p):
                return p
    raise FileNotFoundError(f"smali not found: {cls_slash}")


# 1) Standard return-value patches via patch_method.py
RET_PATCHES = [
    # Central login launcher util/j
    ("com/dragon/read/util/j", "e", "(Landroid/content/Context;Lcom/dragon/read/report/PageRecorder;Ljava/lang/String;)", "void", False),
    ("com/dragon/read/util/j", "f", "(Landroid/content/Context;Lcom/dragon/read/report/PageRecorder;Ljava/lang/String;Lcom/dragon/read/pages/mine/LoginType;ZLjava/util/HashMap;)", "void", False),
    ("com/dragon/read/util/j", "g", "(Landroid/app/Activity;ILcom/dragon/read/report/PageRecorder;Ljava/lang/String;Z)", "void", False),
    ("com/dragon/read/util/j", "j", "(Landroid/content/Context;Lcom/dragon/read/report/PageRecorder;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Lcom/dragon/read/pages/mine/LoginType;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Z)", "void", False),
    # AcctManager & AccountServiceImpl & n1/m1
    ("com/dragon/read/user/AcctManager", "openLoginActivity", None, "void", True),
    ("com/dragon/read/user/AcctManager", "requestDidOneKeyLogin", None, "void", False),
    ("com/dragon/read/user/AccountServiceImpl", "openLoginActivity", None, "void", False),
    ("com/dragon/read/user/n1", "c", "(Landroid/content/Context;Ljava/lang/String;Ljava/util/HashMap;)", "void", False),
    ("com/dragon/read/user/n1", "b", "(Ljava/lang/String;Lcom/dragon/read/base/ssconfig/model/LoginDialogConfig;)", "false", False),
    ("com/dragon/read/user/m1", "run", "()", "void", False),
    # Navigators & Depend impls
    ("com/dragon/read/component/j", "openLoginActivity", None, "void", True),
    ("com/dragon/read/component/j", "openLoginActivityForResult", None, "void", False),
    ("com/dragon/read/component/j", "openRecallLoginActivity", None, "void", False),
    ("com/dragon/read/component/NsReaderBusinessDependImpl", "openLoginActivity", None, "void", False),
    ("com/dragon/read/component/NsShortVideoDependImpl", "openLoginActivity", None, "void", False),
    ("com/dragon/read/component/biz/api/ReaderBusinessDependImpl", "openLoginActivity", None, "void", False),
    ("sa6/t4", "openLoginActivity", None, "void", False),
    ("sa6/t4", "b", "(Landroid/content/Context;Lcom/dragon/read/report/PageRecorder;Ljava/lang/String;Lcom/dragon/read/pages/mine/LoginType;)", "void", False),
    # NsMineImpl & HongguoMineConfigImpl
    ("com/dragon/read/component/biz/impl/NsMineImpl", "showLoginGuideIfNeed", None, "false", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "openRecallLoginActivity", None, "void", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "openSevenScreenLoginActivity", None, "void", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "getDyLoginDialog", None, "null", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "onShowLogin", None, "void", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "requestRecallLogin", None, "void", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "requestDeviceOneKeyLogin", None, "void", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "requestDeviceOneLogin", None, "void", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "requestAwemeQuickLoginIfNeeded", None, "void", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "preloadDeviceOneLogin", None, "void", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "tryUpdateLoginGuideStrategy", None, "void", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "canOneKeyLogin", None, "false", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "enableNetIdLogin", None, "false", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "isFullScreenVideoLoginPageEnable", None, "false", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "isRecallLoginValid", None, "false", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "isBookshelfRecallLoginShowTips", None, "false", False),
    ("com/dragon/read/component/biz/impl/NsMineImpl", "doBindDouyinWhenLogin", None, "void", True),
    ("com/dragon/read/component/biz/impl/mine/HongguoMineConfigImpl", "tryUpdateLoginGuideStrategy", None, "void", False),
    ("com/dragon/read/component/biz/impl/mine/HongguoMineConfigImpl", "initNetIdLoginService", None, "void", False),
    # WebView/Lynx JSBridge & Mall hostservice
    ("com/dragon/read/hybrid/bridge/methods/login/OpenLoginModule", "call", None, "void", False),
    ("com/dragon/read/component/biz/impl/mall/hostservice/n", "showLogin", None, "void", False),
    # Cold-start & Mine tab & Retain & Privilege & ShortVideo force-login
    ("com/dragon/read/pages/main/MainFragmentActivity", "v2", "()", "void", False),
    ("com/dragon/read/pages/main/p1", "accept", "(Ljava/lang/Object;)", "void", False),
    ("com/dragon/read/pages/main/s1", "run", "()", "void", False),
    ("com/dragon/read/component/biz/impl/mine/login/BsFullScreenLoginPageService", "canShow", "()", "false", False),
    ("com/dragon/read/component/biz/impl/mine/login/retain/BsLoginRetainServiceImpl", "tryShowRetainDialog", None, "false", False),
    ("com/dragon/read/component/biz/impl/mine/login/retain/BsLoginRetainServiceImpl", "showDialog", None, "void", False),
    ("com/dragon/read/component/biz/impl/mine/login/retain/BsLoginRetainServiceImpl", "showKmpDialog", None, "void", False),
    ("k84/i3", "a", "(Lkotlin/jvm/functions/Function1;)", "void", False),
    ("k84/i3", "b", "()", "void", False),
    ("com/dragon/read/component/shortvideo/impl/NsShortVideoImpl", "isForceLoginWhenCollect", "()", "false", False),
    ("com/dragon/read/component/shortvideo/impl/NsShortVideoImpl", "isForceLoginWhenLike", "()", "false", False),
    ("com/dragon/base/ssconfig/template/ColdStartNewUserLoginOpt$a", "a", "()", "false", False),
    ("vg1/c", "c", "(Lcom/bytedance/sdk/account/induce/InduceResult;)", "void", False),
    ("vg1/c", "e", "()", "void", False),
]


def fix_header_misplaced_patches(cls_slash):
    """Ensure no ret= patch was placed inside .annotation or .param header blocks."""
    p = find_smali(cls_slash)
    lines = open(p, encoding="utf-8").readlines()
    out = []
    i = 0
    changed = False
    while i < len(lines):
        if not lines[i].startswith(".method "):
            out.append(lines[i])
            i += 1
            continue
        m_lines = []
        while i < len(lines):
            m_lines.append(lines[i])
            if lines[i].startswith(".end method"):
                i += 1
                break
            i += 1
        patch_idx = next((idx for idx, l in enumerate(m_lines) if "# === reverse-skill patch: ret=" in l), None)
        if patch_idx is not None:
            end_p = patch_idx + 1
            while end_p < len(m_lines):
                ns = m_lines[end_p].strip()
                if ns.startswith(("const/", "return")):
                    end_p += 1
                    if ns.startswith("return"):
                        break
                else:
                    break
            patch_block = m_lines[patch_idx:end_p]
            has_header_after = any(
                m_lines[k].strip().startswith((".param", ".end param", ".annotation", ".end annotation", ".prologue"))
                for k in range(end_p, len(m_lines))
            )
            if has_header_after:
                cleaned = m_lines[:patch_idx] + m_lines[end_p:]
                ins = next((k + 1 for k, l in enumerate(cleaned) if l.strip() == ".prologue"), None)
                if ins is None:
                    in_ann = False
                    ins = 1
                    for k in range(1, len(cleaned)):
                        s = cleaned[k].strip()
                        if not s or s.startswith("#"):
                            continue
                        if s.startswith(".annotation"):
                            in_ann = True; ins = k + 1; continue
                        if s == ".end annotation":
                            in_ann = False; ins = k + 1; continue
                        if in_ann or s.startswith((".param", ".end param", ".locals", ".registers", ".line")):
                            ins = k + 1; continue
                        break
                m_lines = cleaned[:ins] + patch_block + cleaned[ins:]
                changed = True
        out.extend(m_lines)
    if changed:
        open(p, "w", encoding="utf-8").writelines(out)


def inject_at_method_head(cls_slash, method_sig_exact, tag, smali_lines, min_locals=1):
    path = find_smali(cls_slash)
    lines = open(path, encoding="utf-8").read().splitlines(True)
    marker = f"    {MARK} {tag} ===\n"
    if any(marker.strip() in l for l in lines):
        print(f"  [SKIP already patched] {cls_slash}::{method_sig_exact}")
        return True
    in_m = False
    injected = False
    out = []
    for line in lines:
        if line.startswith(".method ") and method_sig_exact in line:
            in_m = True
            out.append(line)
            continue
        if in_m and not injected:
            m_loc = re.match(r"^(\s*\.locals\s+)(\d+)(\s*)$", line)
            if m_loc:
                if int(m_loc.group(2)) < min_locals:
                    line = f"{m_loc.group(1)}{min_locals}{m_loc.group(3)}"
                out.append(line)
                continue
            out.append(line)
            if line.strip() == ".prologue":
                out.append(marker)
                for sl in smali_lines:
                    out.append(f"    {sl}\n")
                injected = True
            continue
        if in_m and line.startswith(".end method"):
            in_m = False
        out.append(line)
    if not injected:
        raise RuntimeError(f"Could not find method {method_sig_exact} in {path}")
    open(path, "w", encoding="utf-8").writelines(out)
    print(f"  [OK head] {cls_slash}::{method_sig_exact}")
    return True


def inject_after_super_oncreate(cls_slash, tag, smali_lines, min_locals=1):
    path = find_smali(cls_slash)
    lines = open(path, encoding="utf-8").read().splitlines(True)
    marker = f"    {MARK} {tag} ===\n"
    if any(marker.strip() in l for l in lines):
        print(f"  [SKIP already patched] {cls_slash}::onCreate")
        return True
    in_m = False
    injected = False
    out = []
    for line in lines:
        if line.startswith(".method ") and " onCreate(Landroid/os/Bundle;)V" in line:
            in_m = True
            out.append(line)
            continue
        if in_m and not injected:
            m_loc = re.match(r"^(\s*\.locals\s+)(\d+)(\s*)$", line)
            if m_loc:
                if int(m_loc.group(2)) < min_locals:
                    line = f"{m_loc.group(1)}{min_locals}{m_loc.group(3)}"
                out.append(line)
                continue
            out.append(line)
            if "invoke-super" in line and "->onCreate(Landroid/os/Bundle;)V" in line:
                out.append(marker)
                for sl in smali_lines:
                    out.append(f"    {sl}\n")
                injected = True
            continue
        if in_m and line.startswith(".end method"):
            in_m = False
        out.append(line)
    if not injected:
        raise RuntimeError(f"Could not find invoke-super onCreate in {path}")
    open(path, "w", encoding="utf-8").writelines(out)
    print(f"  [OK super.onCreate] {cls_slash}::onCreate")
    return True


def main():
    ok_ret = 0
    fail_ret = []
    touched_ret_classes = set()
    for cls, meth, desc, retv, all_flag in RET_PATCHES:
        touched_ret_classes.add(cls)
        cmd = ["python3", PATCH_METHOD, "ret", DEC, "--class", cls, "--method", meth, "--return", retv]
        if desc:
            cmd += ["--desc", desc]
        if all_flag:
            cmd += ["--all"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0:
            ok_ret += 1
        else:
            fail_ret.append((cls, meth, r.stdout.strip(), r.stderr.strip()))

    for cls in sorted(touched_ret_classes):
        fix_header_misplaced_patches(cls)

    print(f"Group A (patch_method.py ret): {ok_ret}/{len(RET_PATCHES)} ok")
    for f in fail_ret:
        print("  FAIL:", f)

    print("Group B (custom safe non-null & lifecycle patches):")
    inject_at_method_head(
        "com/dragon/base/ssconfig/template/MineTabClickToLogin",
        "a()Lcom/dragon/base/ssconfig/template/MineTabClickToLogin;",
        "custom MineTabClickToLogin.a -> default(false)",
        [
            "sget-object v0, Lcom/dragon/base/ssconfig/template/MineTabClickToLogin;->b:Lcom/dragon/base/ssconfig/template/MineTabClickToLogin;",
            "return-object v0",
        ],
        min_locals=1,
    )
    inject_at_method_head(
        "ga6/h",
        "call()Ljava/lang/Object;",
        "custom ga6/h.call -> Boolean.FALSE",
        [
            "sget-object v0, Ljava/lang/Boolean;->FALSE:Ljava/lang/Boolean;",
            "return-object v0",
        ],
        min_locals=1,
    )
    inject_at_method_head(
        "vg1/c",
        "d(Ljava/lang/String;)Lcom/bytedance/sdk/account/induce/InduceResult;",
        "custom vg1/c.d -> InduceResult(showLogin=false)",
        [
            "new-instance v0, Lcom/bytedance/sdk/account/induce/InduceResult;",
            "invoke-direct {v0}, Lcom/bytedance/sdk/account/induce/InduceResult;-><init>()V",
            "return-object v0",
        ],
        min_locals=1,
    )
    inject_at_method_head(
        "com/dragon/read/component/biz/impl/mine/HongguoMineConfigImpl",
        "shouldShowLogin(Ljava/lang/String;)Lcom/bytedance/sdk/account/induce/InduceResult;",
        "custom HongguoMineConfigImpl.shouldShowLogin -> InduceResult(showLogin=false)",
        [
            "new-instance v0, Lcom/bytedance/sdk/account/induce/InduceResult;",
            "invoke-direct {v0}, Lcom/bytedance/sdk/account/induce/InduceResult;-><init>()V",
            "return-object v0",
        ],
        min_locals=1,
    )
    inject_at_method_head(
        "com/dragon/read/component/j",
        "openLoginActivityResult(Landroid/content/Context;Lcom/dragon/read/report/PageRecorder;Ljava/lang/String;)Lio/reactivex/Completable;",
        "custom component/j.openLoginActivityResult -> Completable.complete()",
        [
            "invoke-static {}, Lio/reactivex/Completable;->complete()Lio/reactivex/Completable;",
            "move-result-object v0",
            "return-object v0",
        ],
        min_locals=1,
    )
    inject_at_method_head(
        "pay/PayManager",
        "gotoLogin(Landroid/content/Context;Ljava/lang/String;)Lio/reactivex/Completable;",
        "custom PayManager.gotoLogin -> Completable.complete()",
        [
            "invoke-static {}, Lio/reactivex/Completable;->complete()Lio/reactivex/Completable;",
            "move-result-object v0",
            "return-object v0",
        ],
        min_locals=1,
    )

    # Layer 3: Kill Login/Auth Activities onCreate -> finish immediately without animation
    activity_kill_smali = [
        "const/4 v0, 0x0",
        "invoke-virtual {p0, v0, v0}, Landroid/app/Activity;->overridePendingTransition(II)V",
        "invoke-virtual {p0}, Landroid/app/Activity;->finish()V",
        "return-void",
    ]
    for act in [
        "com/dragon/read/component/biz/impl/mine/LoginActivity",
        "com/dragon/read/component/biz/impl/mine/HalfScreenLoginActivity",
        "com/dragon/read/component/biz/impl/mine/HalfScreenBindDouyinActivity",
        "com/dragon/read/component/biz/impl/mine/scan/ScanWebLoginConfirmActivity",
        "com/bytedance/sdk/open/aweme/mobile_auth/ui/DouYinMobileAuthActivity",
        "com/bytedance/sdk/open/aweme/mobile_auth/ui/DouYinAssociatedAuthActivity",
        "com/bytedance/sdk/open/douyin/ui/DouYinWebAuthorizeActivity",
        "com/bytedance/sdk/account/open/tt/impl/TTWebAuthorizeActivity",
    ]:
        inject_after_super_oncreate(act, f"kill-activity {act.split('/')[-1]}", activity_kill_smali, min_locals=1)

    # Layer 4: Kill Login Dialogs & DialogFragments onCreate -> dismiss immediately
    dialog_kill_smali = [
        "invoke-virtual {p0}, Landroid/app/Dialog;->dismiss()V",
        "return-void",
    ]
    for dlg in [
        "com/dragon/read/component/biz/impl/mine/ui/b",
        "com/dragon/read/component/biz/impl/mine/login/retain/p",
    ]:
        inject_after_super_oncreate(dlg, f"kill-dialog {dlg.split('/')[-1]}", dialog_kill_smali, min_locals=1)

    inject_after_super_oncreate(
        "com/dragon/read/kmp/mine/login/retain/LoginRetainDialogFragment",
        "kill-dialogfragment LoginRetainDialogFragment",
        [
            "invoke-virtual {p0}, Landroidx/fragment/app/DialogFragment;->dismissAllowingStateLoss()V",
            "return-void",
        ],
        min_locals=1,
    )

    if fail_ret:
        sys.exit(1)
    print("ALL LOGIN KILL PATCHES APPLIED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
