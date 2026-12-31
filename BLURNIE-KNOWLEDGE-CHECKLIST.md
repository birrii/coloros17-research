# Blurnie — Knowledge Checklist

> Sinh tự động từ `BLURNIE-KNOWLEDGE-INDEX.json` bằng `python3 tools/blurnie_knowledge.py generate`. Không sửa tay.

**Firmware:** RMX3943_17.0.0.110(EX01) / RE6092 / EUEX / Android 17 API 37 / GDPR_realme-Light

## Dashboard

| Chỉ số | Giá trị |
|---|---|
| Tổng mục tri thức | **184** |
| Đã xác minh tĩnh | 49 |
| Đã xác minh runtime | 0 |
| Hiểu một phần | 56 |
| Chưa điều tra | 60 |
| Bị phản bác | 0 |
| Chặn do thiếu artifact | 1 |
| Chặn do thiếu runtime | 18 |
| Sẵn sàng thiết kế chi tiết | 0 |

### Theo miền

| Miền | Số mục | Tĩnh | Một phần | Chưa điều tra |
|---|---|---|---|---|
| DEV — Device classification | 12 | 3 | 6 | 3 |
| CFG — Configuration infrastructure | 14 | 7 | 6 | 1 |
| LAU — Launcher animation | 21 | 9 | 6 | 5 |
| SHL — WM Shell | 20 | 7 | 9 | 4 |
| GEO — Geometry | 14 | 8 | 1 | 5 |
| SYS — SystemUI | 20 | 6 | 8 | 6 |
| BLR — Blur | 20 | 8 | 12 | 0 |
| GPU — Native rendering | 16 | 0 | 2 | 12 |
| MAT — Liquid Acrylic | 16 | 1 | 3 | 12 |
| RUN — Runtime validation | 16 | 0 | 0 | 0 |
| BLN — Blurnie architecture | 15 | 0 | 3 | 12 |

### Phân bố theo chiều độc lập

- Trạng thái: `{"STATICALLY_VERIFIED": 49, "PARTIALLY_UNDERSTOOD": 56, "NOT_INVESTIGATED": 60, "BLOCKED_MISSING_ARTIFACT": 1, "BLOCKED_RUNTIME": 18}`
- Mức bằng chứng: `{"DIRECT_CONFIGURATION": 14, "MULTIPLE_STATIC_REFERENCES": 22, "UNKNOWN": 78, "DIRECT_BYTECODE": 68, "INFERRED": 2}`
- Khả dụng triển khai: `{"PRESENT": 47, "PARTIAL": 53, "UNKNOWN": 65, "ABSENT_FROM_INSPECTED_SCOPE": 1, "EXTERNAL_DEPENDENCY": 18}`
- Sẵn sàng thiết kế: `{"NOT_ASSESSED": 49, "RESEARCH_REQUIRED": 56, "NOT_READY": 79}`

### DEV — Device classification

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `DEV-01` | Device identity | STATICALLY_VERIFIED | DIRECT_CONFIGURATION | NOT_ASSESSED | RMX3943_17.0.0.110(EX01), RE6092, EUEX, API 37. |
| `DEV-02` | Physical RAM classification | PARTIALLY_UNDERSTOOD | DIRECT_CONFIGURATION | RESEARCH_REQUIRED | Đọc /proc/meminfo; ro.oplus.4gb_device=false. |
| `DEV-03` | LightOS architecture | STATICALLY_VERIFIED | DIRECT_CONFIGURATION | NOT_ASSESSED | Feature oplus.software.windowanimaiton.light được khai báo. |
| `DEV-04` | SKU selection | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Thư mục my_stock/my_product/my_region quyết định tập cấu hình. |
| `DEV-05` | ro.oplus.lightos | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa xác định reader. |
| `DEV-06` | ro.oplus.lightos.ams | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa xác định reader. |
| `DEV-07` | ro.oplus.os_type | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Phân nhánh LightOS/FullOS ở vài lớp OEM. |
| `DEV-08` | ro.vendor.oplus.config.go | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Không thấy reader trong corpus. |
| `DEV-09` | Platform performance classification | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | OplusPlatformLevelUtils cấp level. |
| `DEV-10` | FullOS comparison | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Nhánh FullOS tồn tại nhưng không chạy trên máy. |
| `DEV-11` | Build-time feature selection | STATICALLY_VERIFIED | DIRECT_CONFIGURATION | NOT_ASSESSED | Feature nằm trong hai XML của my_product. |
| `DEV-12` | Runtime capability detection | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | hasFeature đọc lúc clinit ⇒ cần restart tiến trình. |

### CFG — Configuration infrastructure

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `CFG-01` | System properties | STATICALLY_VERIFIED | DIRECT_CONFIGURATION | NOT_ASSESSED | persist.sys.oplus.anim_level=3, ro.oplus.gaussianlevel=1. |
| `CFG-02` | OPlus features | STATICALLY_VERIFIED | DIRECT_CONFIGURATION | NOT_ASSESSED | Đọc qua OplusFeatureConfigManager.hasFeature. |
| `CFG-03` | AppFeatureProvider | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | isFeatureSupport(cr, STATIC_COMPONENT, name). |
| `CFG-04` | Configuration databases | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | config_feature.db cấp dữ liệu runtime; chưa đọc trực tiếp. |
| `CFG-05` | app_v2.xml reachability | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Nạp qua quét thư mục /etc/config. |
| `CFG-06` | Priority resolution | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Số nhỏ thắng trong cùng map; chưa kiểm runtime. |
| `CFG-07` | Cross-partition precedence | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | my_stock > my_product > my_region. |
| `CFG-08` | Package availability policy | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Disable-list theo RAM/tier (ví dụ com.oplus.blur). |
| `CFG-09` | Resource overlays | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | RRO đổi drawable theo SKU; chưa lập bảng. |
| `CFG-10` | Settings Provider | STATICALLY_VERIFIED | DIRECT_CONFIGURATION | NOT_ASSESSED | system_material_stroke_enable=0. |
| `CFG-11` | Static initialization | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Nhiều cổng đọc trong clinit ⇒ cache suốt tiến trình. |
| `CFG-12` | Runtime refresh | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | ContentObserver cập nhật một phần trạng thái material. |
| `CFG-13` | OEM remote configuration | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa xác định kênh cấu hình từ xa. |
| `CFG-14` | Obsolete identifiers (Group F) | STATICALLY_VERIFIED | DIRECT_CONFIGURATION | NOT_ASSESSED | 8/8 không có consumer; xác nhận lại trên 9 DEX. |

### LAU — Launcher animation

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `LAU-01` | CustomRectFSpringAnim | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Bảy kênh lò xo cho cử chỉ Home. |
| `LAU-02` | Seven spring channels | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Đã liệt kê đủ 7 kênh. |
| `LAU-03` | ta.gdc parameter table | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Bảng tham số theo tier. |
| `LAU-04` | ta.gdx parameter table | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Bảng tham số cấu hình cao. |
| `LAU-05` | Stiffness and damping | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Giá trị ghi trong spring-channels.csv. |
| `LAU-06` | Initial velocity | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Lấy từ VelocityTracker; ngưỡng kẹp chưa đọc hết. |
| `LAU-07` | Equilibrium thresholds | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Ngưỡng dừng đã ghi. |
| `LAU-08` | Duration scaling | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | 1.0f vs 0.8f theo feature rlm_c_animation_level. |
| `LAU-09` | P scaling | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | P=1 vì feature cấp C vắng mặt. |
| `LAU-10` | Parameter table selection | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Chọn bảng theo P và tier. |
| `LAU-11` | App closing animation | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | AppCloseAnimatorCreator đã xác định. |
| `LAU-12` | App opening animation | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Đi qua Shell; Launcher chỉ cấp target. |
| `LAU-13` | Gesture cancellation | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Có nhánh cancel; chưa truy đủ callback. |
| `LAU-14` | Dynamic retargeting | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Có ghi khi retarget; chưa đọc hết. |
| `LAU-15` | Velocity inheritance | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa xác định công thức. |
| `LAU-16` | Rapid relaunch | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa có trace. |
| `LAU-17` | Icon morphing | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `LAU-18` | Folder animation | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `LAU-19` | Widget animation | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `LAU-20` | Wallpaper zoom | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Có kênh trong 7 kênh; biên độ theo tier. |
| `LAU-21` | Wallpaper blur | BLOCKED_MISSING_ARTIFACT | INFERRED | NOT_READY | Launcher xin blur qua SF nhưng framework từ chối (C2). |

### SHL — WM Shell

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `SHL-01` | Shell containers | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | 28 lớp, 47k dòng smali. |
| `SHL-02` | Spring physics | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | SpringForce 350, zeta 1.0, minimumVisibleChange 1.3. |
| `SHL-03` | Spring activation | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | ENABLE_SPRING_SLIDE_ANIM && !LIGHT_OS_ANIM_LEVEL. |
| `SHL-04` | AdaptiveSmoothShellAnimManager | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Bọc getRoundedCornersIfNeed, chọn animation theo tier. |
| `SHL-05` | OplusShellLightOSTransition | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | IS_LIGHTOS = hasFeature(...light) = true. |
| `SHL-06` | Continuous transitions | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | ShellContinuousTransitionController 24k dòng. |
| `SHL-07` | Transition registration | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Chưa liệt kê đủ handler. |
| `SHL-08` | DefaultTransitionHandler | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Gọi getRoundedCornersIfNeed tại dòng 5473. |
| `SHL-09` | Remote transition selection | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Chọn theo type; chưa lập bảng. |
| `SHL-10` | LeashManager | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | aj/gda giữ map taskId->leash. |
| `SHL-11` | Per-frame writers | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | ea/m0 ghi; lb/p1 chưa định danh đầy đủ (U3 mở lại). |
| `SHL-12` | Live versus snapshot | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Snapshot chỉ cho task pause khi cancel. |
| `SHL-13` | Finish callbacks | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Supplier luôn null ⇒ Shell tự new Transaction. |
| `SHL-14` | Transition merging | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Chưa đọc nhánh xung đột. |
| `SHL-15` | Interrupted transitions | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `SHL-16` | Predictive Back | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | LauncherBackAnimationController, khác route Recents. |
| `SHL-17` | Rotation | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `SHL-18` | Split screen | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `SHL-19` | Floating windows | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `SHL-20` | Cross-process synchronization | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Thứ tự ghi leash vs áp start không bảo đảm tĩnh. |

### GEO — Geometry

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `GEO-01` | OplusSmoothRoundedManager | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | SMOOTH_ON=false ở mức 3. |
| `GEO-02` | SMOOTH_ON predicate | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Phụ thuộc anim_level/weight. |
| `GEO-03` | Zero-radius branch | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | getRoundedCornersIfNeed trả 0f dưới IS_LIGHTOS. |
| `GEO-04` | IS_LIGHTOS origin | STATICALLY_VERIFIED | DIRECT_CONFIGURATION | NOT_ASSESSED | Feature windowanimaiton.light trong oplus-feature.xml. |
| `GEO-05` | 0x10000 flag | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | FLAG_ALLOW_LIGHTOS_CORNER_RADIUS; không nơi nào OR cờ. |
| `GEO-06` | getRoundedCornersIfNeed | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Chuỗi DTH -> AdaptiveSmooth -> OplusAnimationController. |
| `GEO-07` | windowanimaiton.light | STATICALLY_VERIFIED | DIRECT_CONFIGURATION | NOT_ASSESSED | Khai báo (giữ lỗi chính tả OEM). |
| `GEO-08` | Coordinate transforms | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa lập bảng không gian toạ độ. |
| `GEO-09` | Surface clipping | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Parent clipping có thể thay bán kính. |
| `GEO-10` | Snapshot geometry | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `GEO-11` | Icon continuity | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `GEO-12` | C3 verification | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Xác nhận tĩnh; chưa có frame runtime. |
| `GEO-13` | Popup corners | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Nhánh popup >3 chưa đọc. |
| `GEO-14` | Dynamic radius | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |

### SYS — SystemUI

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `SYS-01` | MaterialColorManager | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Nguồn màu material. |
| `SYS-02` | Transparent color selection | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | level<=2 ⇒ setCurrentMaterialColor(0). |
| `SYS-03` | ScrimUtil | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | isHigh=1, isMiddleOrHigh<=2, isLow>=3, isLightOs=isBP=3, isB=4. |
| `SYS-04` | ScrimController | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | refreshBehindDrawable có nhánh tier; chưa đọc hết. |
| `SYS-05` | Notification backgrounds | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Chỉ tint khi alpha>0. |
| `SYS-06` | Control Center backgrounds | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Blur mix bật khi level<=2. |
| `SYS-07` | QS tiles | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | apply_light_os_qs_tile=false; nền tile chưa truy hết. |
| `SYS-08` | Brightness slider | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `SYS-09` | Volume slider | PARTIALLY_UNDERSTOOD | DIRECT_CONFIGURATION | RESEARCH_REQUIRED | Prop disable_volume_blur=1 nhưng không có consumer. |
| `SYS-10` | Volume panel | NOT_INVESTIGATED | UNKNOWN | NOT_READY | VolumeMaterialCapability chưa đọc. |
| `SYS-11` | Notification expansion | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `SYS-12` | Control Center expansion | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `SYS-13` | Lock screen material | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Nhánh keyguard trong setCurrentColorsByState. |
| `SYS-14` | Dark mode | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | QsColorUtil phụ thuộc getWallpaperBlurDisable. |
| `SYS-15` | Dynamic color | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Material3ColorManager.getUxSn. |
| `SYS-16` | Theme compatibility | NOT_INVESTIGATED | UNKNOWN | NOT_READY | isThirdTheme chưa đo. |
| `SYS-17` | Power-saving fallback | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | isSuperPowerSaveState ép nhánh trong suốt. |
| `SYS-18` | C1 orphan transparency | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Chuỗi mất nền đã đóng; sửa mệnh đề level 3. |
| `SYS-19` | Final background writers | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Writer mức 3 cho notification-center chưa tìm ra. |
| `SYS-20` | Live Alert | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |

### BLR — Blur

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `BLR-01` | Path A | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Đường PlatformStatic qua BlurService; chưa đối chiếu định nghĩa Path A cũ. |
| `BLR-02` | Path B | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Chưa phân định. |
| `BLR-03` | Path C | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Chưa phân định. |
| `BLR-04` | Path D | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Chưa phân định. |
| `BLR-05` | ViewBlurProxy | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Ctor thật 5 tham số; 0x18 là mask mặc định Kotlin. |
| `BLR-06` | BlurConfig | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Data class: bán kính, màu/mix, góc, stroke, shadow, optics, window; không chứa cổng. |
| `BLR-07` | BlurTypePlatformStatic | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Qua BlurService; không có buffer thì không vẽ nội dung và không rơi về dự phòng. |
| `BLR-08` | StaticBlurManager | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Chụp qua OplusWindowManager.getScreenshot, thu 0.05, GaussianBlur CPU bán kính 13. |
| `BLR-09` | ViewBlurManager | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | decideBlurType và blurForHeadsUp đã đọc. |
| `BLR-10` | QSBlurConfigProvider | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Cấp bán kính 250 và bảng mix QS; factory nền QS tĩnh không tới được. |
| `BLR-11` | Gaussian classification | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Bảng chân trị trong gaussian-truth-table.md. |
| `BLR-12` | Dynamic blur | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Motion (SurfaceFlinger) cần mức 1 hoặc ANIM_DYNAMIC_BLUR, công tắc material blur, gauss không tắt. |
| `BLR-13` | Static blur | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | BlurType.Static dùng StaticBlurManager. |
| `BLR-14` | Wallpaper blur | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Bitmap hình nền mờ sẵn (radius 500, thu 1/20) cho scrim và card ở mức 3. |
| `BLR-15` | BlurService lifecycle | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Client bind và retry; service giới hạn cửa sổ và tần suất chụp. |
| `BLR-16` | Java-to-native boundary | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | SystemUI -> Binder -> BlurService -> librenderkit; không JNI trực tiếp. |
| `BLR-17` | Blur radius | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Bán kính theo bề mặt. |
| `BLR-18` | Blur fallback | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Hành vi khi thiếu service/buffer đã đọc cho PlatformStatic và BlendWallpaper. |
| `BLR-19` | Cross-window blur | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | B3 dùng setBackgroundBlurRadius, cần CrossWindowBlurListeners và isHighEndGfx. |
| `BLR-20` | Runtime availability | STATICALLY_VERIFIED | DIRECT_CONFIGURATION | NOT_ASSESSED | gauss_blur_disabled ⇒ blur tắt ở mức feature. |

### GPU — Native rendering

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `GPU-01` | RenderKit symbols | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa mở binary. |
| `GPU-02` | RenderEngine::blur | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chỉ có tên hàm. |
| `GPU-03` | Kawase blur | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chỉ là tên lớp. |
| `GPU-04` | Downsampling | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | BlurService chụp layer ở frameScale 0.25. |
| `GPU-05` | Pass count | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Không suy từ tên. |
| `GPU-06` | Kernel offsets | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa có. |
| `GPU-07` | Framebuffer dimensions | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa có. |
| `GPU-08` | Texture formats | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa có. |
| `GPU-09` | EGL lifecycle | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa có. |
| `GPU-10` | EGL fences | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa có. |
| `GPU-11` | Buffer reuse | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa có. |
| `GPU-12` | Shaders | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa có. |
| `GPU-13` | OEM RenderEngine extensions | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa có. |
| `GPU-14` | Hardware classification | PARTIALLY_UNDERSTOOD | DIRECT_CONFIGURATION | RESEARCH_REQUIRED | Mali-G57 MC2, 8GB. |
| `GPU-15` | GPU workload | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `GPU-16` | Mali-G57 compatibility | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |

### MAT — Liquid Acrylic

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `MAT-01` | COUI material state | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Bản SystemUI tắt material khi mức không thuộc 1..2. |
| `MAT-02` | Material classification | PARTIALLY_UNDERSTOOD | DIRECT_BYTECODE | RESEARCH_REQUIRED | Cổng stroke, blur, nền cửa sổ tách riêng. |
| `MAT-03` | Texture feature | PARTIALLY_UNDERSTOOD | DIRECT_CONFIGURATION | RESEARCH_REQUIRED | texture_effect.Enable vắng trên máy. |
| `MAT-04` | Texture implementation | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-05` | Spotlight | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-06` | Caustic shadow | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-07` | Stroke | STATICALLY_VERIFIED | DIRECT_BYTECODE | NOT_ASSESSED | Stroke COUI cần mức 1..2 và system_material_stroke_enable=1; máy đang 3 và 0. |
| `MAT-08` | Refraction | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-09` | Dynamic lighting | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-10` | Dynamic shadows | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-11` | Glass distortion | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-12` | Elastic deformation | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-13` | Material shader | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-14` | Material transition | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-15` | Finger-responsive effects | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa điều tra. |
| `MAT-16` | Complete Acrylic pipeline | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa có bằng chứng pipeline đầy đủ. |

### RUN — Runtime validation

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `RUN-01` | Baseline | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-02` | Animation level comparison | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-03` | Frame pacing | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần FrameTimeline. |
| `RUN-04` | FrameTimeline | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-05` | Gesture latency | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-06` | GPU cost | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-07` | CPU overhead | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-08` | Memory overhead | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-09` | Battery | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-10` | Thermal | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-11` | Visual regressions | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần so ảnh. |
| `RUN-12` | Interruption reliability | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-13` | Backend recovery | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần đo. |
| `RUN-14` | OTA compatibility | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần OTA thật. |
| `RUN-15` | Cross-device compatibility | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần máy khác. |
| `RUN-16` | Accessibility | BLOCKED_RUNTIME | UNKNOWN | NOT_READY | Cần kiểm thử. |

### BLN — Blurnie architecture

| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |
|---|---|---|---|---|---|
| `BLN-01` | K3 capability detection | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa thiết kế. |
| `BLN-02` | Readable fallback contract | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Hợp đồng no-orphan-transparency đã phát biểu. |
| `BLN-03` | Dependency graph | PARTIALLY_UNDERSTOOD | INFERRED | RESEARCH_REQUIRED | tier -> material -> blur -> native. |
| `BLN-04` | Full visual profile | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa định nghĩa. |
| `BLN-05` | Animation coordination | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa thiết kế. |
| `BLN-06` | Rendering coordination | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa thiết kế. |
| `BLN-07` | Configuration lifecycle | PARTIALLY_UNDERSTOOD | MULTIPLE_STATIC_REFERENCES | RESEARCH_REQUIRED | Clinit cache vs observer refresh. |
| `BLN-08` | Compatibility | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa thiết kế. |
| `BLN-09` | Backend fallback | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa thiết kế. |
| `BLN-10` | Recovery | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa thiết kế. |
| `BLN-11` | Diagnostics | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa thiết kế. |
| `BLN-12` | Profile management | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa thiết kế. |
| `BLN-13` | Implementation specification | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa thể viết spec. |
| `BLN-14` | Validation framework | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa thể viết. |
| `BLN-15` | Rewrite readiness | NOT_INVESTIGATED | UNKNOWN | NOT_READY | Chưa sẵn sàng. |

## Quy trình bảo trì bắt buộc

Mỗi phase về sau phải: đọc checklist trước khi bắt đầu; xác định ID bị ảnh hưởng; rà bằng chứng; cập nhật mục cũ; thêm mục mới; ghi lại kết luận bị sửa hoặc phản bác; cập nhật phụ thuộc; chạy lại `generate`; chạy `validate`; và đưa phần chênh lệch tri thức vào báo cáo cuối phase.
