#!/usr/bin/env python3
"""Sinh ../evidence.jsonl. Locator smali theo cây do prep.py tạo (<image>@<n> = classes<n>.dex)."""
import json
import os

B = 'com/oplusos/systemui/common/blurability'
O = 'com/oplus/systemui'
ROWS = [
    ('01', 'SMALI', 'ViewBlurProxy có 6 BlurType (Non, Static, Motion, WindowBg, PlatformStatic, BlendWallpaper); setBlurType tắt helper cũ rồi áp cấu hình cho helper tương ứng.',
     f'systemui@4/{B}/ViewBlurProxy.smali:2763-3066'),
    ('02', 'JADX', 'Bán kính là tham số theo bề mặt: mặc định 250 (QS, integer/blur_radius_platform_config), dialog 300, shutdown 720, volume 230/250, window 540, gradient mask 100.',
     'systemui@4 QSBlurConfigProvider; res values/integers.xml; data/blur-surfaces.csv'),
    ('03', 'SMALI', 'OplusBlurStartable.start() không gọi Blur.initBlur khi isGaussBlurDisabled, hoặc isLowGaussianLevel mà không phải isLightOsGaussianLevel.',
     f'systemui@3/{O}/blur/OplusBlurStartable.smali:342-413'),
    ('04', 'SMALI', 'decideBlurType: superPowerSave, mức 4, hoặc (mức 3 và ngoài shade) -> Non; theme bên thứ ba -> Non; mức 3 -> BlendWallpaper (không xét gauss_blur_disabled); còn lại Non nếu gauss tắt, ngược lại PlatformStatic.',
     f'systemui@4/{O}/notification/blur/ViewBlurManager.smali:1256-1326'),
    ('05', 'SMALI', 'shouldSetTransparentColors: true khi mức <=2, theme bên thứ ba, superPowerSave, hoặc mức 3 và không ở keyguard.',
     f'systemui@4/{O}/notification/color/MaterialColorManager.smali:254-382'),
    ('06', 'JADX', 'refreshBehindDrawable: mức >=3, wallpaper blur không bị tắt, không theme/superPowerSave -> scrim phía sau nhận WallpaperBlurDrawable (ảnh tĩnh).',
     f'systemui@4 {O}/statusbar/phone/ScrimControllerExImp.java refreshBehindDrawable; smali :5082-5354'),
    ('07', 'JADX', 'Ảnh hình nền mờ: OplusWallpaperManager.getBlurWallpaperBitmap(ctx,500) -> GaussianBlur (libgaussgraphic) -> SystemUI thu nhỏ 1/20 mỗi chiều -> ViewBlurManager.setWallpaperBlurBitmap.',
     'oplusfw@1 android/app/{OplusWallpaperManager,WallpaperManagerExtImpl}.java; systemui@4 WallpaperBlurManager'),
    ('08', 'SMALI', 'BlendDrawable.onDrawContent chỉ vẽ drawPlaceholder khi chưa có ContentImage (không vẽ shader, stroke, shadow).',
     'systemui@3/com/oplus/posteffect/drawable/BlendDrawable.smali:144-239'),
    ('09', 'XREF', 'placeHolderColor mặc định 0; BlurMixConfig.setPlaceHolderColor không có caller trong 35 DEX, nên PlatformStatic chưa nhận buffer thì không vẽ nội dung.',
     'xref.db: invoke *BlurMixConfig*->setPlaceHolderColor = 0 dòng'),
    ('10', 'SMALI', 'getBlurDrawable trả PlatformBlurDrawable hễ đối tượng tồn tại, không kiểm service hay buffer; drawable dự phòng chỉ dùng khi null.',
     f'systemui@4/{B}/ViewBlurProxy.smali:1844-2090'),
    ('11', 'SMALI', 'RenderNode.setBackgroundRenderEffect trả false khi persist.sys.oplus.anim_level > 2; setBackdropRenderEffect không có cổng này.',
     'framework@2/android/graphics/RenderNode.smali:1782-1893'),
    ('12', 'SMALI', 'COUIMaterialStateManager (bản SystemUI) thoát sớm khi anim level không thuộc 1..2: "Material effect disabled".',
     'systemui@3/com/coui/appcompat/COUIMaterialStateManager.smali:828-851; updateState$coui_support_effect_release'),
    ('13', 'SMALI', 'isMixColorSupport(QsViewInfoProvider) luôn trả false, nên MixColorQsStaticBackground (nơi duy nhất dẫn tới createMixColorDrawableForQsView) không bao giờ được tạo.',
     f'systemui@4/{O}/qs/base/widget/QsViewBackgroundKt.smali:87-100; QsStaticBackgroundProxy.getTargetQsViewBackground'),
    ('14', 'XREF', 'Không method nào trong 35 DEX nạp chuỗi ro.oplus.display.disable.volume_blur; chỉ có khai báo field hằng trong VolumeFeatureOption.',
     f'xref.db const-string; systemui@4/{O.replace("oplus/", "oplusos/")}/common/feature/VolumeFeatureOption.smali:25'),
    ('15', 'JADX', 'BlurService: IBlurService 12 transaction; captureLayers frameScale 0.25; max_active_windows 4 (kẹp 1..4); max_captures_per_vsync 1 (kẹp 1..2); async_capture, capture_crop, dirty_skip mặc định true.',
     'blursvc@1 d/b.java, com/oplus/blur/{ScreenCapture,util/CaptureLayerUtils}.java, e/d.java'),
    ('16', 'JADX', 'Chỉ org.vfx.renderkit.RenderEngine (trong BlurService) nạp librenderkit trong 35 DEX; SystemUI tới nó qua Binder, không JNI trực tiếp.',
     'blursvc@1 org/vfx/renderkit/RenderEngine.java; xref.db const-string "renderkit"'),
    ('17', 'JADX', 'Client Binder: ServiceConnector bind com.oplus.BlurService/com.oplus.blur; thất bại thì thử lại theo cấp số nhân 1 s x2, trần 1 giờ; SecurityException thì bỏ hẳn.',
     'systemui@3 com/oplus/posteffect/manager/{BlurDrawableManager,ServiceConnector}.java'),
    ('18', 'JADX', 'Launcher isBlurEnabled cần công tắc material blur, gói com.oplus.blur có mặt và isMaterialBlurJumpSupported().',
     'launcher uioverrides/states/blurdrawable/OplusBlurProperties.java:74-88'),
    ('19', 'JADX', 'StaticBlurManager: ảnh chụp thu theo compressRatio 0.05 rồi GaussianBlur CPU với bán kính int(0.05*0.5*540)=13.',
     'systemui@4 blurability/screenshot/StaticBlurManager.java:219; ext/BitmapExtKt.java'),
    ('20', 'JADX', 'useMotionBlur cần (mức 1 hoặc ANIM_DYNAMIC_BLUR) và system_material_blur_enable và gauss không tắt; blurForHeadsUp dùng Motion ở mức 1-2 mà không xét gauss_blur_disabled.',
     'systemui@4 PlatformBlurManagerImpl.useMotionBlur; ViewBlurManager.blurForHeadsUp'),
    ('21', 'JADX', 'B3 của SystemUI chỉ đặt blur khi CROSS_WINDOW_BLUR_SUPPORTED, ActivityManager.isHighEndGfx() và không có persist.sysui.disableBlur.',
     'systemui@4 blurability/motion/BlurUtils.java supportsBlursOnWindows'),
    ('22', 'JADX', 'BlurConfig là data class (bán kính, màu/mix, góc, stroke, shadow, optics, window, capture); không có trường cổng bật/tắt.',
     'systemui@4 blurability/BlurConfig.java'),
    ('23', 'JADX', 'getFrontScrimBlurType chọn PlatformStatic/WindowBg mà không xét gauss_blur_disabled; cờ này chỉ được đọc trong nhánh Non.',
     'systemui@4 ScrimBlurStateUtilsExImpl.getFrontScrimBlurType'),
    ('24', 'XREF', 'Ảnh chụp cho blur tĩnh lấy qua OplusWindowManager.getScreenshot(OplusScreenShotOptions).',
     'systemui@4 blurability/screenshot/OplusScreenshotHelper.capture'),
]

out = os.path.join(os.path.dirname(__file__), '..', 'evidence.jsonl')
with open(out, 'w') as f:
    for num, method, claim, locator in ROWS:
        f.write(json.dumps({'id': f'EV-6D1-{num}', 'claim': claim, 'locator': locator,
                            'method': method, 'runtime': 'NOT_VALIDATED'}, ensure_ascii=False) + '\n')
