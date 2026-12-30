# Bằng chứng còn thiếu & Giới hạn phạm vi — Phase 05.2

> **Giai đoạn:** Phase 05.2 — ColorOS 17 LightOS Dependency Resolution & Capability Validation  
> **Nguyên tắc trung thực (§4, §15, §18):** Mọi khoảng trống chưa thể đóng bằng kho ngoại tuyến hiện có đều được liệt kê tường minh với: thành phần thiếu hẹp nhất, quyết định nào sẽ thay đổi nếu thu thập được, và loại bằng chứng cần thiết (artifact gốc hay quan sát runtime tương lai). Không giả mạo kết quả; không suy diễn ngoài dữ liệu.

---

## 1. Thành phần đích còn thiếu trong kho ngoại tuyến (Cần `NEEDS TARGET ARTIFACT`)

| Mã | Bằng chứng thiếu hẹp nhất | Trạng thái | Quyết định bị ảnh hưởng nếu có được | Nguồn / Pha kế tiếp |
|---|---|---|---|---|
| **ME-01** | Mã bytecode gốc của `services.jar` / `oplus-services.jar` trên `RMX3943_17.0.0.110(EX01)` chứa parser của `/my_stock/etc/config/app_v2.xml` | Chưa có APK/JAR thô trong repo | Xác định chính xác cách parse thuộc tính `memory="4,6,8"`, `priority="10"`, `enable`/`disable`/`del_disable`, `nandswap`, có tính RAM expansion hay không, và chỉ đánh giá lúc boot hay cả sau boot | Trích xuất ngoại tuyến hợp lệ từ firmware `RMX3943_17.0.0.110(EX01)` |
| **ME-02** | Mã nguồn/bytecode `PackageManagerService` xử lý trạng thái `exported=false` khi cài `BlurService.apk` vào `/data/app` (`F-4.04`) | Chưa có JAR thô trong repo | Phân biệt liệu `exported=false` là cơ chế rewrite của PMS hay hệ quả của metadata/flag cài đặt cụ thể | `services.jar` / `oplus-services.jar` cùng bản build |
| **ME-03** | Toàn bộ tập APK/native lib gốc trên `/system_ext`, `/vendor`, `/odm` và các tệp `init*.rc` của `RMX3943` | Chưa có trong repo | Xác định writer/consumer (nếu có) của `sys.oplus.{anim_level,blur.level,device_level,high_end_device,blur_enable,live_blur,support_blur}`, `ro.oplus.display.disable.volume_blur`, `ro.oplus.lightos.ams`, và `BlurUtils.isMaterialBlurJumpSupported` | Bản dump toàn phân vùng `RMX3943` |
| **ME-04** | Thư viện COUI đóng gói riêng bên trong từng APK `RMX3943` (`SystemUI`, `SystemUIPlugin`, `OplusLauncher`, `UXDesign`, `ColorfulEngine`, `NewSoundRecorder`) | Chưa có APK thô trong repo | Kiểm chứng xem ColorOS 17 có đồng nhất enum `AnimLevel` (`HIGN_END=1..ULTRA_LOW_END=4`), `UIUtil` và ngưỡng `RoundCornerUtil` giữa các APK hay khác nhau như lịch sử ColorOS 15 | Giải nén ngoại tuyến APK đích |
| **ME-05** | Bản diff gốc Android 17 QPR2 về thay đổi `ro.surface_flinger.supports_background_blur` & chuỗi symbol `surfaceflinger` / `librenderkit.so` của `RMX3943` | Chưa kiểm chứng đủ từ nguồn gốc trong môi trường ngoại tuyến | Xác định chính xác nhánh AOSP nền của `RMX3943_17.0.0.110(EX01)` (pre-QPR2 hay OEM giữ lại cờ cũ) | Nguồn AOSP chính thức + metadata build fingerprint |
| **ME-06** | Bộ XML `OSense` / `Athena` / `preload` đầy đủ của `RMX3943` ColorOS 17 (bao gồm `athena.boot.optimize.delay.ms` và `sys_osense_scene_event_config.xml`) | Chỉ có đối chiếu lịch sử / `external_dumps/` | Xác định chính xác các chính sách non-UI nào đang hoạt động và có tham chiếu trực tiếp tới `com.oplus.blur` hay không | Dump `my_product` / `my_stock` của đúng build |

---

## 2. Quan sát runtime còn thiếu (Cần `NEEDS FUTURE RUNTIME OBSERVATION` — chưa thực hiện trong Phase 05.2)

| Mã | Quan sát cần thu thập (mô tả không thực thi) | Giả thuyết phân biệt | Điều kiện dừng / Ghi chú an toàn |
|---|---|---|---|
| **ME-07** | Kết quả Phase 04 `Stage 1g` (quyền priv-app, `pm path`, `exported=true` của `com.oplus.blur` khi loại khỏi `app_v2.xml`) | Phân biệt `app_v2.xml` là khóa duy nhất vs còn tầng khóa PMS/SELinux khác | Chỉ chạy ở pha thực nghiệm tương lai có rollback; **không** chạy trong Phase 05.2 |
| **ME-08** | Kết quả `Stage 1h–1i`: `[bindService] success=true` và giá trị `backgroundBlurRadius` khi mở shade thực tế | Phân biệt lỗi do vắng dịch vụ vs giới hạn `librenderkit.so`/RenderEngine trên `MT6835` | Dừng nếu không bind được hoặc crash SystemUI |
| **ME-09** | Benchmark khung hình (jank %), RAM delta, pin và nhiệt độ khi bật live blur thực trên `MT6835` (Mali-G57 MC2) | Phân biệt khả thi phần cứng (`HARDWARE_CAPABLE`) với khả thi hiệu năng/nhiệt bền vững | Dừng nếu vượt ngưỡng nhiệt hoặc tụt FPS nghiêm trọng |
| **ME-10** | Giá trị thực tế `/proc/meminfo` và `ro.oplus.memory.size` trên thiết bị đích (giải quyết mâu thuẫn `8` GB trong `prop.txt` vs `"6 GB class"` trong Phase 04 `F-4.01`) | Xác định phân loại RAM vật lý thật vs diễn giải văn bản (cả hai đều khớp `memory="4,6,8"`) | Thu thập chỉ đọc trong pha quan sát tương lai |
| **ME-11** | So sánh đối chứng **cùng một cảnh, cùng một thời điểm khởi động** giữa `anim_level=1`, `2`, `3`, `4` (bao gồm log `COUIMaterialStateManager`, trạng thái `OplusBlurViewUtils`, `ScrimBlurStateUtilsExImpl`, và cache `animationBlurrySwitch`) | Kiểm định giả thuyết **H4** (lệch cache do khởi động lại SystemUI cục bộ) vs **H3** (xung đột nhánh cố hữu) | Không ghép trộn ảnh chụp khác thời điểm hoặc khác trạng thái boot |
| **ME-12** | Danh sách RRO theo từng user (`cmd overlay list --user all`) | Kiểm tra khả năng lệch trạng thái overlay theo user | Thu thập chỉ đọc |
| **ME-13** | Snapshot `dumpsys SurfaceFlinger` mở rộng khi shade/QS/volume/folder thực sự đang mở (khắc phục giới hạn của snapshot `160/160 = 0` trong Phase 04) | Phân biệt không có yêu cầu blur ở trạng thái chụp vs backend bỏ qua yêu cầu | Ghi rõ timestamp, process, user, scene, trạng thái mở/đóng |

---

## 3. Khoảng trống đối chiếu mở rộng

- **ME-14 (`ro.oplus.lightos.ams`):** Chỉ được ghi nhận ở mẫu so sánh `RMX3951` (Spec Phase 05.1 §5.6); không xuất hiện trong repo hay `external_dumps/`. Phiên bản OS bán lẻ chính xác của `RMX3951` cũng chưa rõ.
- **ME-15 (Lý do sản phẩm):** `MT6835` được phân loại *middle* trong `oplus-framework-res` nhưng `RMX3943` cấu hình `ro.oplus.lightos=true` và `ro.oplus.gaussianlevel=1`. Đây là quyết định cấu hình sản phẩm của OEM, không thể giải bằng dịch ngược mã nguồn.
