#!/usr/bin/env python3
"""Apply all 29 de-ad / no-login patches to an apktool-decoded com.phoenix.read 7.3.7.32 tree."""
import subprocess,sys,os
SK=os.environ.get("APK_REVERSE_SKILL","/root/.dsh/profiles/web/node_modules/dsh-skill-apk-reverse")
DEC=sys.argv[1] if len(sys.argv)>1 else "apktool_out"
PATCHES=[
    ('com.dragon.read.user.AcctManager', 'forceLoginIfNeed(Landroid/content/Context;Ljava/lang/String;Lql4/d;Lcom/dragon/read/user/ILoginCallback;)Z', 'false'),
    ('com.dragon.read.user.n1', 'a(Landroid/content/Context;Ljava/lang/String;Lql4/d;Lcom/dragon/read/user/ILoginCallback;)Z', 'false'),
    ('com.dragon.read.component.biz.impl.NsAdImpl', 'checkAdAvailable(Ljava/lang/String;Ljava/lang/String;)Z', 'false'),
    ('com.dragon.read.component.biz.impl.NsAdImpl', 'enableFrontAdInspire()Z', 'false'),
    ('com.dragon.read.component.biz.impl.NsAdImpl', 'enableProgressAd()Z', 'false'),
    ('com.dragon.read.component.biz.impl.NsAdImpl', 'enablePubBookAd()Z', 'false'),
    ('com.dragon.read.component.biz.impl.NsAdImpl', 'enableRecommendFlowAd()Z', 'false'),
    ('com.dragon.read.component.biz.impl.NsAdImpl', 'enableRequestAudioInfoFlowAd()Z', 'false'),
    ('com.dragon.read.component.biz.impl.NsAdImpl', 'enableRequestAudioPatchAd()Z', 'false'),
    ('com.dragon.read.component.biz.impl.NsAdImpl', 'enableSdkPatchAd()Z', 'false'),
    ('com.dragon.read.component.biz.impl.NsAdImpl', 'enableSeriesFeedTopViewAd()Z', 'false'),
    ('com.dragon.read.component.biz.impl.NsAdImpl', 'enableWindmillReconsitution()Z', 'false'),
    ('com.dragon.read.component.biz.impl.absettings.AdAbSettingsHelper', 'd()Z', 'false'),
    ('com.dragon.read.component.biz.impl.absettings.AdAbSettingsHelper', 'e()Z', 'false'),
    ('com.dragon.read.component.biz.impl.absettings.AdAbSettingsHelper', 'f()Z', 'false'),
    ('com.dragon.read.component.biz.impl.absettings.AdAbSettingsHelper', 'g()Z', 'false'),
    ('com.dragon.read.component.biz.impl.absettings.AdAbSettingsHelper', 'h()Z', 'false'),
    ('com.dragon.read.component.biz.impl.absettings.ILoginHalfScreen$$Impl', 'getConfig()Lcom/dragon/read/component/biz/impl/absettings/LoginHalfScreen;', 'null'),
    ('com.dragon.read.ad.onestop.seriespause.impl.SeriesPauseAdImpl', 'canShowPauseAd(Lwn4/i;)Z', 'false'),
    ('com.dragon.read.ad.onestop.seriespause.impl.SeriesPauseAdImpl', 'enablePauseAd()Z', 'false'),
    ('com.dragon.read.ad.onestop.story.controller.StoryAdController', 'canInsertInCurrentScene(Lwn4/i;)Z', 'false'),
    ('com.dragon.read.ad.onestop.story.controller.StoryAdController', 'insertStoryAdView(Landroid/view/View;Ljava/lang/String;I)Z', 'false'),
    ('z43.b', 'a()Z', 'false'),
    ('com.dragon.read.base.ssconfig.model.IAddBookshelfLoginGuide$$Impl', 'getConfig()Lcom/dragon/read/base/ssconfig/model/AddBookshelfLoginGuide;', 'null'),
    ('com.dragon.read.base.ssconfig.model.IGoldboxDialogLogin$$Impl', 'getConfig()Lcom/dragon/read/base/ssconfig/model/GoldboxDialogLogin;', 'null'),
    ('com.dragon.read.base.ssconfig.model.IMeTabLoginGuide$$Impl', 'getConfig()Lcom/dragon/read/base/ssconfig/model/MeTabLoginGuide;', 'null'),
    ('yb3.a', 'b(Ljava/lang/String;)Z', 'false'),
    ('yb3.a', 'checkAdAvailable(Ljava/lang/String;Ljava/lang/String;)Z', 'false'),
    ('yb3.a', 'd(Ljava/lang/String;)Z', 'false'),
]
ok=0
for cls,method,ret in PATCHES:
    r=subprocess.run(["python3",f"{SK}/scripts/patch_method.py","ret",DEC,"--class",cls,"--method",method,"--return",ret],capture_output=True,text=True)
    if r.returncode==0: ok+=1
    else: print("FAIL",cls,method,r.stdout[-200:],r.stderr[-200:])
print(f"patched {ok}/{len(PATCHES)}")
sys.exit(0 if ok==len(PATCHES) else 1)
