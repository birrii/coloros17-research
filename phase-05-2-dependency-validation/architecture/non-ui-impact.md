# Tác động ngoài UI của phân loại LightOS (Non-UI Impact)

> **Phase:** 05.2 — Dependency Resolution & Capability Validation
> **Mục tiêu:** Lần vết độc lập `ro.oplus.lightos` và `ro.oplus.lightos.ams`, xác định những chính sách ngoài UI (AMS, bộ nhớ, tiến trình nền, startup, preload, ViewCache, binder scheduling, frame pacing, power/thermal) dùng chung input với UI, và chỉ rõ các policy stock **bắt buộc giữ bất biến**.

---

## 1. Lần vết độc lập `ro.oplus.lightos` và `ro.oplus.lightos.ams`

| Định danh | Khai báo trên `RMX3943` | Consumer đã xác minh trong repo | Tác động ngoài UI | Review Verdict |
|---|---|---|---|---|
| **`ro.oplus.lightos`** | `my_product/build.prop:102,127` = `true`<br>`my_stock/build.prop:17` = `true`<br>`getprop.txt:2556` = `true` | 1. `OplusPlatformLevelUtils.<clinit>` (`IS_LIGHT_OS`) — fallback cho `getPlatformAnimationLevel()`<br>2. `ActivityRecordExtImpl` (`oplus-services.jar`, `CONTAINER_SYNC_TIMEOUT_MS=3500L` cùng với `oplus.software.windowanimaiton.light`) | Timeout đồng bộ container trong `ActivityRecordExtImpl` (`3500L`). **Không có** bằng chứng trực tiếp trong repo cho thấy `ro.oplus.lightos` điều khiển AMS process limit hay OSense. | **`NARROWED`** (không thấy consumer AMS trong repo ≠ chứng minh cô lập hoàn toàn!) |
| **`ro.oplus.lightos.ams`** | **0 kết quả** trong toàn repo, `research.db`, `config-symbols.json`, và `external_dumps/` (chỉ xuất hiện trong spec §5.6 cho `RMX3951`) | **Không có consumer nào được tìm thấy** | **`UNRESOLVED`** — Không thể kết luận có tồn tại hay ảnh hưởng gì tới AMS trên `RMX3943` khi thiếu dump `services.jar`/`oplus-services.jar` thô. | **`UNRESOLVED`** |

> **Nguyên tắc an toàn (Spec §12):** *Không tìm thấy consumer trong phạm vi repo hiện tại KHÔNG phải là bằng chứng cô lập (proof of isolation).*

---

## 2. Các điểm giao cắt đã xác minh giữa UI và Non-UI

Nơi thay đổi **phân loại toàn cục** (như `persist.sys.oplus.anim_level`) kéo theo hệ lụy **ngoài UI**:

| Cơ chế | Input dùng chung | Tác động ở mức `3`/`4` (Stock LightOS) | Tác động nếu đổi sang `1`/`2` | Rủi ro & Khuyến nghị | Verdict |
|---|---|---|---|---|---|
| **`NotificationManagerService.IS_LOW_ANIM_LEVEL`** (`services.jar`) | `persist.sys.oplus.anim_level` (`>= 3`, cached `<clinit>`) | Gọi `OplusUIFirstManager.setBinderThreadUxFlag(-1, 1)` để **boost binder thread** của SystemUI khi có thông báo | **`IS_LOW_ANIM_LEVEL=false` → mất UX scheduling boost** | Tăng độ trễ gửi thông báo trên `MT6835` — **giữ stock** | `CONFIRMED` |
| **`OplusViewCacheRusHelper`** (`oplus-services.jar`) | `persist.sys.oplus.anim_level` (cached `<clinit>`) | Bật ViewCache ở mức `2, 3, 4` (nếu `sDebugViewCache=true`) | **Tắt duy nhất ở mức `1`** | Tăng chi phí inflate CPU/GC churn lúc mở UI — **giữ stock (tránh mức `1`)** | `CONFIRMED` (giá trị `sDebugViewCache` runtime: `UNRESOLVED`) |
| **`DimmerExtImpl.shouldSkipDimAnimation()`** (`oplus-services.jar`) | `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` (`3`/`4`) | Bỏ qua dim animation trên starting surface | Chạy dim animation lúc mở app | Tăng overdraw startup nhẹ | `CONFIRMED` |
| **`LiteOSAnimController.getLowResScaleFactor()`** (`oplus-services.jar`) | `AdaptiveSmoothAnimUtils.S_ANIMATION_LEVEL` | Thu nhỏ tỷ lệ render animation (`0.8` ở mức `3`, `0.9` ở mức `4`) | Không dùng (`DEFAULT`) | Tăng tải GPU fill-rate | `CONFIRMED` |
| **`GlobalUniRenderRUSHelper`** (`oplus-services.jar`) | `sys_global_uni_render_list.xml` (vắng mặt) + `AdaptiveSmoothAnimUtils.S_ANIMATION_LEVEL` | Gọi `resetOldProp()`, ép `composeuni=false`, `boot=0`, `launcher.enable=0` | **Không đổi** (vẫn reset vì thiếu XML) | Không phụ thuộc `anim_level` trên SKU này | `CONFIRMED` |
| **`ActivityRecordExtImpl`** (`oplus-services.jar`) | `oplus.software.windowanimaiton.light` + `ro.oplus.lightos` | `CONTAINER_SYNC_TIMEOUT_MS = 3500L` | Giữ nguyên nếu chỉ đổi `anim_level` | Có thể đổi nếu sửa `ro.oplus.lightos` | `CONFIRMED` |

---

## 3. Các chính sách Non-UI độc lập trên `RMX3943` (PHẢI GIỮ BẤT BIẾN)

Các chính sách dưới đây tồn tại trên `RMX3943` để quản lý RAM, CPU, I/O, pin và nhiệt độ. **Không có bằng chứng** chúng đọc `persist.sys.oplus.anim_level`, và **không được gán ghép** chúng với thuật ngữ marketing *"Laminar Flow Engine"* (Tidal Engine) khi chưa có bằng chứng triển khai:

| Hệ thống con | Cấu hình / Tài sản đã xác minh | Vai trò | Trạng thái với Blurnie |
|---|---|---|---|
| **OSense 3.00** | `persist.sys.oplus.osense.version=3.00`, `POLICY_CLEAN=true`, `POLICY_OFREEZER=true`, `POLICY_PRELOAD=true`, `sys_custom_osense_memory_decisionmaker_config.xml` (10 block), `skipLimitRefreshList` (4 gói) | Quyết định thu hồi RAM, đóng băng, preload, giới hạn refresh | **PRESERVE STOCK** |
| **Athena (`com.oplus.athena`)** | `athena.kill.light.os`, `athena.ams.max.cached.processes=12\|96-8\|48-6\|24-4\|8`, `athena.kill.proactive_clean=true`, `athena.support.quick_boot_up=1`, `com.oplus.athena.ai_engine_clear_enable` | Giới hạn process cache theo dung lượng RAM, dọn nền | **PRESERVE STOCK** |
| **Hans / OFreezer** | `oplus.software.hans_ab_kill_policy=true`, `persist.sys.hans.appcard.enable=true`, `cgroup.freeze` | Đóng băng tiến trình nền, tiết kiệm pin/nhiệt | **PRESERVE STOCK** |
| **NandSwap / Hybrid Swap** | `sys_athena_hybrid_swap_config.xml`, `persist.sys.oplus.nandswap=true`, `cfg=4,6,10`, `swapsize=10` | Swap nén trên flash cho SKU RAM thấp/trung | **PRESERVE STOCK** |
| **Preload & Dexopt** | `oplus.software.light.preload=true`, `oplus.software.pms_light_dexopt=true`, `ro.oplus.preload.miniprogram=true`, `persist.sys.oplus.dex2oat_level=5` | Kiểm soát tải nền lúc boot/idle và RAM | **PRESERVE STOCK** |
| **Frame Pacing & Thermal** | `init.svc.fpsgo=running`, `persist.sys.oiface.enable=2`, `init.svc.iopgp_v2=running`, `ro.vendor.oplus.display.forbid.refresh.change=1` | Điều tốc khung hình MediaTek, quản lý nhiệt | **PRESERVE STOCK** |
| **Hummingbird (`sched_ext` / BPF)** | `ro.sys.oplus.hmbird_bpf.version=2`, `sys.oplus.hmbird.manager.enable=0` (thiếu `sys_hummingbird_scene_config.xml`) | Scheduler BPF (đang tắt sẵn trên `RMX3943`) | **PRESERVE STOCK** |
| **Cảnh báo lãng phí wakeup** | `BlurUtils::setPersistentEarlyWakeup` (`isStartRequest: true`) vẫn phát hint khi 160/160 layer có `backgroundBlurRadius=0` | Gợi ý wakeup vô ích cho SF khi blur không chạy | Ghi nhận tác động phụ power/scheduling (`CONFIRMED` từ `S0.2`) |

---

## 4. Unknown Readers & Rủi ro khi sửa `ro.oplus.lightos` toàn cục

Các định danh/tệp sau **chưa đủ bằng chứng** để đảm bảo cô lập khi thay đổi `ro.oplus.lightos` hoặc `ro.oplus.os_type`:
1. `ro.oplus.lightos.ams` (không có trong repo — `UNRESOLVED`).
2. `sys_osense_scene_event_config.xml` (được `grep -rl` ở `S1h` cho thấy có nhắc `com.oplus.blur`, nhưng nội dung rule chưa được trích xuất).
3. `athena.boot.optimize.delay.ms` (`long:210000` ở ColorOS 15, chưa xác định trên ColorOS 17).
4. `ro.vendor.oplus.config.go=true` (có trong `prop.txt`, chưa có consumer nào trong `research.db`).
5. `ZygoteProcessExtImpl` và `ComponentResolver` (`ws3.3-framework.md:212`) có kiểm tra `ro.oplus.os_type == "light_base"` nhưng nhánh xử lý chi tiết chưa được ghi trong repo.
6. Các APK ngoài tập trích xuất Phase 03 (vd. `com.oplus.athena`, `com.oplus.batteries`, `com.oplus.subsys`, dịch vụ MediaTek/vendor).

**Kết luận biên kiến trúc:** **Không** thay đổi `ro.oplus.lightos` hay `persist.sys.oplus.anim_level=1` ở cấp toàn cục vì chắc chắn chạm vào `NotificationManagerService` UX boost, `ViewCache`, `DimmerExtImpl`, `ActivityRecordExtImpl` và có nguy cơ chạm các unknown readers chưa phân tích hết.
