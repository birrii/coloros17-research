# Phase 05.6A — Workspace Inspection & Artifact Verification

> **Ngày thực hiện:** 2026-12-31 (UTC)
> **Môi trường đích:** `realme 14x 5G` (`RMX3943` / `RE6092` / `RMX3943EEA` / EUEX), firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), SoC `MT6835`, profile `GDPR_realme-Light`
> **Phạm vi (§ nhiệm vụ 05.6A):** **CHỈ ĐỌC (`read-only`)** — kiểm kê workspace, xác minh hash, nhận diện artifact, đánh giá mức sẵn sàng phân tích. **KHÔNG** giải mã toàn bộ, **KHÔNG** thực thi nhị phân firmware, **KHÔNG** kết nối thiết bị, **KHÔNG** sửa firmware, **KHÔNG** triển khai Blurnie, **KHÔNG** commit/push.
> **Chính tả OEM gốc giữ nguyên:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 0. Đầu vào đã đọc & đầu vào thiếu

| Đầu vào yêu cầu | Trạng thái | Ghi chú |
|---|---|---|
| `coloros17-research/README.md` | Đã đọc | Bản đồ 8 nhóm chủ đề + Phase 03–05 (đã cập nhật mục lục Phase 05 ở commit `9c26962`) |
| `coloros17-research/handoff.md` | Đã đọc | Trạng thái Phase 01 → 05.4, số liệu chuẩn, phán quyết `CAP-*`, danh sách `ME-01`–`ME-15`, ranh giới §6 |
| `coloros17-research/roadmap/phase-05-6-proposal.md` | **KHÔNG TỒN TẠI** | `roadmap/` chỉ có `compatibility-matrix.md`, `modding-opportunities.md`, `phase-2-proposal.md`, `unresolved-questions.md`. Đã `grep -r "05\.6\|05-6"` toàn `/workspace` → chỉ 1 kết quả nhiễu trong dữ liệu Ghidra (`iids.txt`). Phase 05.6A được thực hiện theo đúng đề bài gửi trực tiếp, **không** có spec dự thảo để đối chiếu. |

> **Hệ quả:** mọi tiêu chí nghiệm thu của 05.6A dưới đây bám theo 7 mục đề bài (1–7) và danh sách ưu tiên 11 artifact, không bám theo proposal (chưa tồn tại).

---

## 1. Tóm tắt điều hành

1. **Toàn vẹn `dump/`: 496/496 artifact khớp SHA-256, 0 sai, 0 thiếu** (`1,765,255,977` byte ≈ 1.64 GiB), thời gian kiểm 10,3 s. Đây là bằng chứng **mạnh nhất** trong toàn bộ kho: dump có manifest tự mô tả + checksum bao phủ 100%.
2. **`OplusLauncher.apk` có mặt và khớp chính xác hash kỳ vọng** `5b18a28993d5eacc89610fbb46dfd53aa298bbc14f3aa75746e7d35be24c11ff` (82,675,438 B, `/system_ext/priv-app/OplusLauncher/OplusLauncher.apk`) ⇒ **nhiệm vụ Priority 1 của `decision.md` (`CAP-01`) chính thức được mở khoá về mặt artifact**.
3. **Toàn bộ 11 artifact ưu tiên đều có mặt**, trừ 1 biến thể: `librenderkit.so` **không** nằm trong `dump/native/` mà nằm **bên trong** `BlurService.apk` (`lib/arm64-v8a/librenderkit.so`, 858,424 B, sha256 `1d1775f8…24e2`).
4. **Blocker duy nhất cho giải mã Java/smali: KHÔNG có JDK.** `java`/`javac` không tồn tại ⇒ `jadx 1.5.7`, `baksmali 3.0.10`, `apktool 3.0.3`, `ghidra 12.2` (đều là Java app) **không chạy được**. Mọi phân tích Java hiện ở trạng thái `READY-AFTER-JDK`.
5. **Phát hiện tăng tốc:** tất cả `classes*.dex` trong `services.jar`, `oplus-services.jar`, `oplus-framework.jar`, `OplusLauncher.apk`, `SystemUI.apk`, `BlurService.apk` đều **STORED (compress_type = 0)** ⇒ có thể `grep`/`strings` trực tiếp trên dex **không cần JDK, không cần giải nén**. Đây là đường phân tích string-level khả dụng ngay.
6. **Không còn cây giải mã nào** trong workspace: 0 thư mục `smali/`, `decompiled/`, `resources/`, `jadx-out/`. `dist/MANIFEST.md` xác nhận chúng từng tồn tại (1.2 GB jadx + 263 MB apktool + 3.4 MB smali) và đã bị loại khỏi archive.
7. **`app_v2.xml` KHÔNG có trong `dump/`**: `dump/config/partitions/my_stock/etc/` chỉ chứa `permissions/`, `settings/`, `DexConfig/`, `sys_oomadj_config.xml`… **không** có `etc/config/`. Bản duy nhất là `/workspace/project/app_v2.xml` (1,608 B, sha256 `c36ab1e5…21d2`) do chủ sở hữu pull rời ⇒ cần re-pull có neo hash trước khi dùng làm bằng chứng byte-level.
8. **Độ phủ `init*.rc` gần như bằng 0**: chỉ 1 file `dump/config/partitions/system/etc/init/surfaceflinger.rc` ⇒ `ME-03` (truy writer của `sys.oplus.*` trong init scripts) **không thể** đóng bằng dump hiện tại.
9. **`ME-06` thực chất đã đủ dữ liệu tĩnh**: 14 file `*osense*` + 3 file `*athena*` trong `dump/config/partitions/my_*` ⇒ chỉ cần đọc, không cần artifact mới.
10. **Không có thiết bị** trong phiên này ⇒ toàn bộ `ME-07`, `ME-09`, `ME-11`, `ME-12`, `ME-13` và phần runtime của `ME-08` vẫn `BLOCKED-DEVICE`.
11. **Tài nguyên dư:** 4 vCPU, 15 GiB RAM (13 GiB available), 20 GiB trống trên `/workspace` (dùng 4,6/25 GiB). Đủ chỗ cho JDK (~250 MB) + jadx output (~2–3 GB nếu giải mã toàn bộ 5 APK/JAR lớn).
12. **Không sửa gì**: chỉ đọc + băm + tạo **một** thư mục tài liệu này (`phase-05-6a-workspace-inventory/`). `dump/`, `boot.img`, `vendor_boot.img`, `kernel`, `ramdisk.cpio`, `dtb` giữ nguyên byte-for-byte (hash ghi ở §5).

---

## 2. Tài nguyên hệ thống & dung lượng

| Hạng mục | Giá trị | Nguồn |
|---|---|---|
| Kernel host | `Linux 6.8.0-1055-gke #61-Ubuntu SMP x86_64` | `uname -a` |
| vCPU | 4 | `nproc` |
| RAM | 15 GiB tổng · 2,6 GiB free · 11 GiB buff/cache · **13 GiB available** · swap 0 | `free -h` |
| Đĩa `/workspace` | 25 GiB tổng · **4,6 GiB dùng (19 %)** · **20 GiB trống** | `df -h` |
| Python | 3.13.15 (`/usr/local/bin/python3`) · pip 26.2.2 | `--version` |

**Phân bổ dung lượng workspace**

| Đường dẫn | Kích thước | Vai trò |
|---|---|---|
| `/workspace/project` | 3,0 GB | Toàn bộ công việc firmware + repo nghiên cứu |
| `/workspace/project/magiskboot/dump` | **1,7 GB** | Dump 496 artifact từ thiết bị (APK/JAR/config/native) |
| `/workspace/project/magiskboot/tools` | 1 015 MB | Bộ công cụ phân tích (jadx, ghidra, apktool, baksmali, sqlite3, rg) |
| `/workspace/project/magiskboot/boot.img` | 64 MB | Firmware image gốc |
| `/workspace/project/magiskboot/vendor_boot.img` | 64 MB | Firmware image gốc |
| `/workspace/project/magiskboot/ramdisk.cpio` | 45 MB | Vendor ramdisk (LZ4 legacy, **chưa** giải nén) |
| `/workspace/project/magiskboot/kernel` | 42 MB | Kernel đã giải nén (magiskboot trên Windows) |
| `/workspace/project/magiskboot/chillets-laboratory` | 38 MB | **Dự án khác** (lab CVE-2026-98260 temp-root) — không liên quan ColorOS, giữ nguyên |
| `/workspace/project/magiskboot/coloros17-research` | 31 MB | Repo nghiên cứu (git `main` @ `e737f11`, sạch) |
| `/workspace/project/magiskboot/oplus_dump` | 1,4 MB | **167** file XML trong `my_product/etc/extension/**` (gồm ~100 thư mục quốc gia `appfeature.country.dynamic_features.xml`) + `my_stock/etc/extension/` |
| `/workspace/incoming/magiskboot.zip` | 1,3 GB | Archive upload gốc của chủ sở hữu |
| `/workspace/dist` | 162 MB | 2 archive `.tar.zst` + `SHA256SUMS` + `MANIFEST.md` + GPG public key |

---

## 3. Bản đồ workspace (đệ quy, mức 2)

```text
/workspace
├── project/                                  3,0 GB
│   ├── app_v2.xml                            1 608 B   (SKU disable list, pull rời)
│   ├── overlay_list_now.txt                  6 174 B   (cmd overlay list tại thời điểm pull)
│   ├── handoff.md                            31 KB     (bản sao ngoài repo)
│   └── magiskboot/
│       ├── boot.img / vendor_boot.img / kernel / ramdisk.cpio / dtb
│       ├── syms.txt (15 MB, kallsyms)  prop.txt (155 KB)  someusefulinfo.txt (9,2 KB)  prompt.txt (2,8 KB)
│       ├── magiskboot.exe (Windows PE)
│       ├── chillets-laboratory/              (dự án khác — CVE lab)
│       ├── oplus_dump/                       167 XML extension (theo quốc gia)
│       ├── tools/                            jadx 1.5.7 · ghidra 12.2 · apktool 3.0.3 · baksmali 3.0.10 · linux/{rg,sqlite3,sqldiff,sqlite3_rsync} · *.exe
│       ├── dump/                             ★ 496 artifact, manifest + checksums
│       │   ├── framework/                    43 file: framework.jar, oplus-framework.jar, services.jar, oplus-services.jar, ext.jar, mediatek-*.jar, *.odex/*.vdex/*.art
│       │   ├── native/                       37 ELF (libhwui.so, librenderengineextimpl.so, surfaceflinger, …)
│       │   ├── config/partitions/            12 phân vùng (build.prop + etc/**)
│       │   ├── config/*.txt                  getprop, settings_{global,secure,system}, overlay_list, pm_features, classpaths
│       │   └── metadata/                     manifest.json, checksums.sha256, package_paths.txt, acquisition.log
│       └── coloros17-research/               repo git (Phase 01 → 05.4 + metadata)
├── dist/                                     162 MB (archive knowledge-base + magiskboot-clean)
├── incoming/                                 1,3 GB (magiskboot.zip gốc)
├── tools/                                    upload_server.py + upload_token.txt + upload_local.sh
└── .openhands/                               memory (ghi chú phiên)
```

> `prompt.txt` + `chillets-laboratory/` thuộc **một nhiệm vụ khác** (tạo profile HOCON cho kernel `6.18.21-android17-5-o-g85d66b5e3f09-4k` để chạy exploit trong lab). Không liên quan ColorOS 17; **không** đụng tới trong pha này.

---

## 4. Nhận diện firmware (build identity)

Nguồn: `dump/config/partitions/*/build.prop` (đọc trực tiếp, chỉ đọc).

| Thuộc tính | Giá trị | Phân vùng |
|---|---|---|
| `ro.build.fingerprint` | `realme/RMX3943EEA/RE6092:17/CP2A.260605.016/V.R4T2.5173371-2a1e6b0-2a30d7c:user/release-keys` | `my_manifest` |
| `ro.build.version.incremental` | `V.R4T2.5173371-2a1e6b0-2a30d7c` | `my_manifest` |
| `ro.build.version.release` / `sdk` | `17` / `37` | `system` |
| `ro.build.version.security_patch` | `2026-12-01` | `system` |
| `ro.build.date.utc` | `1796097110` | `system` |
| `ro.build.version.oplusrom` | `V17.0.0` | `my_manifest`, `my_product` |
| `ro.product.model` / `device` | `RMX3943` / `RE6092` | `my_manifest` |
| `ro.soc.model` / `ro.separate.soft` | `MT6835` / `24723` | `odm` |
| `ro.vendor.oplus.regionmark` | `EUEX` | `my_region` |
| `ro.oplus.image.my_stock.type` | `GDPR_realme-Light` | `my_manifest`, `my_stock` |
| `ro.oplus.lightos` / `ro.oplus.os_type` | `true` / `light_low` | `my_product`, `my_stock` |
| `ro.oplus.gaussianlevel` | `1` | `my_product` |

**Đối chiếu `dump/metadata/manifest.json`** (`sha256 5be2e7bf…73a4`): `model=RMX3943`, `product=RMX3943EEA`, `firmware=RMX3943_17.0.0.110(EX01)`, `android=17`, `sdk=37`, `generated_at_utc=2026-12-30T11:52:09Z`, `total_acquired=496`, `total_failed=0`, `total_missing=0`, `total_bytes=1,765,255,977`, `deduped_bind_mount_aliases=34`.

⇒ **Firmware identity khớp 100 %** với môi trường đích ghi trong `handoff.md`. Không có dấu hiệu dump đến từ build khác.

---

## 5. Firmware images & blob trích xuất (hash + header)

| Tệp | Kích thước | SHA-256 | Magic / nhận dạng |
|---|---|---|---|
| `boot.img` | 67 108 864 | `8f24ac84e3b564590d8f3b6a92b4bcaf494d0ca23fedab26fb01daed1a28b91b` | `ANDROID!` · header v4 |
| `vendor_boot.img` | 67 108 864 | `0b827f26ff77f524074841e10208aabeb51abff7fe0309b5e52f9a9b3ec23b97` | `VNDRBOOT` · header v4 |
| `kernel` | 43 461 120 | `2f56b79a9f047bd034b5e4bba30d667e64389ea433047197cbfea1a9deb03d56` | `MZ…` ⇒ aarch64 Linux kernel **đã giải nén** (EFI stub) |
| `ramdisk.cpio` | 46 431 417 | `95e2a0bb66f818e7c5929be671a20089ebe95ad4c388ec9e2851c6e517e8ff12` | `02 21 4C 18` ⇒ **LZ4 legacy frame** (chưa giải nén) |
| `dtb` | 197 403 | `0d2da3709506eeb7d6c627ab3b28d8e70599ca7133753e454ae563e81b55bbe7` | `D7 B7 AB 1E` (FDT/DTB) |
| `syms.txt` | 15 120 078 | `17f5867fccaf2d0b15bf7869791cfda9b3553e9e51f7a36346431f5b7070ef6c` | kallsyms export (`kallsyms-finder`) |
| `prop.txt` | 157 779 | `9e19d8b8f14cdd7ceae52ab3d5840ea2774bb21b7638f1acf288cb390fd569d7` | `getprop` đầy đủ (baseline Phase 02) |

**Header `boot.img` (parse nhị phân, không thực thi):** `header_version=4`, `kernel_size=20 543 846`, `ramdisk_size=0`, `os_version=0x220001ac` (= 17.0.0, patch 2026-12), `header_size=1584`, `page_size=4096`.
**Header `vendor_boot.img`:** `header_version=4`, `page_size=4096`, `kernel_addr=0x40000000`, `ramdisk_addr=0x66f00000`, `vendor_ramdisk_size=46 431 417` (= đúng kích thước `ramdisk.cpio`).

**Nhật ký `magiskboot` của chủ sở hữu** (`someusefulinfo.txt`, chạy trên Windows): `HEADER_VER [4] · KERNEL_SZ [20543846] · RAMDISK_SZ [0] · OS_VERSION [17.0.0] · OS_PATCH_LEVEL [2026-12] · PAGESIZE [4096] · KERNEL_FMT [lz4_legacy]`.

**Kết luận kỹ thuật:**
- Kernel trong `boot.img` ở offset 4096 bắt đầu bằng `02 21 4C 18` = LZ4 legacy ⇒ **kernel bị nén LZ4**; `kernel` (43,4 MB, `MZ`) là bản **đã giải nén** (20,5 MB → 43,4 MB). Vì vậy `sha256(boot.img[4096:+kernel_size]) = 21800424…162f` **khác** `sha256(kernel)` — **không** dùng `kernel` để so byte-level với `boot.img`; muốn vậy phải giải nén lại đúng tham số.
- `boot.img` **không có ramdisk** (`ramdisk_size=0`); ramdisk nằm trong `vendor_boot.img` (và có thể cả `init_boot` — chưa thu thập).
- `ramdisk.cpio` là **vendor ramdisk còn nén LZ4 legacy**; chưa có `lz4` CLI trong sandbox ⇒ chưa liệt kê được nội dung ramdisk (đây là gap của 05.6A, không phải lỗi dump).

---

## 6. Toàn vẹn `dump/` (kiểm 100 %)

| Kiểm tra | Kết quả |
|---|---|
| Số dòng `checksums.sha256` | 496 (`sha256 f4ddd44b…88c9`) |
| Khớp hash | **496** |
| Sai hash | **0** |
| Thiếu file | **0** |
| Thời gian | 10,3 s (1,64 GiB) |
| `package_paths.txt` | 450 dòng (`sha256 0a9fe2c1…3c9f`) — bản đồ package → đường dẫn thiết bị |

**Phân loại theo manifest**

| Category | Số lượng | Tổng byte |
|---|---|---|
| `config` | 304 | 5 027 801 |
| `overlay_apk` | 60 | 45 729 337 |
| `apk` | 44 | 1 435 098 311 |
| `framework` | 43 | 238 216 936 |
| `native` | 37 | 40 884 816 |
| `config_capture` | 7 | 252 611 |
| `metadata_capture` | 1 | 46 165 |
| **Tổng** | **496** | **1 765 255 977** |

---

## 7. Artifact ưu tiên (đối chiếu danh sách đề bài)

| # | Artifact | Đường dẫn workspace | Thiết bị | Kích thước | SHA-256 | Trạng thái |
|---|---|---|---|---|---|---|
| 1 | **OplusLauncher.apk** | `dump/com.android.launcher__system_ext__OplusLauncher.apk` | `/system_ext/priv-app/OplusLauncher/` | 82 675 438 | `5b18a28993d5eacc89610fbb46dfd53aa298bbc14f3aa75746e7d35be24c11ff` | ✅ **KHỚP hash kỳ vọng** |
| 2 | SystemUI.apk | `dump/com.android.systemui__system_ext__SystemUI.apk` | `/system_ext/priv-app/SystemUI/` | 112 183 047 | `c4a87e3906d536d3c4eff8b7cef5e98d77d27e7bc736c84a40786b138871261d` | ✅ |
| 3 | SystemUIPlugin.apk | `dump/com.oplus.systemui.plugins__system_ext__SystemUIPlugin.apk` | `/system_ext/app/SystemUIPlugin/` | 9 113 302 | `d65ee44fb7887e27ae4208587e5132890340d1298bfe0e9d57d33a7a8b2666e9` | ✅ |
| 4 | UXDesign.apk (COUI) | `dump/com.oplus.uxdesign__system_ext__UXDesign.apk` | `/system_ext/app/UXDesign/` | 20 290 299 | `4cc58c908f2081fa148136d8446a7b7319bdac2f36123799df6cad5610b5d1b3` | ✅ |
| 5 | ColorfulEngine.apk (COUI) | `dump/com.heytap.colorfulengine__my_stock__ColorfulEngine.apk` | `/my_stock/priv-app/ColorfulEngine/` | 40 322 832 | `2f7f96a1619f663bb17913f812dec22cd50570a98059da16b6f9c5245fc6bb73` | ✅ |
| 6 | VariUIEngine.apk (COUI/engine) | `dump/com.oplus.uiengine__my_stock__VariUIEngine.apk` | `/my_stock/app/VariUIEngine/` | 13 391 020 | `bbd4b79ef48a3fc22dc3b18497144f2dc7a1b7fc09aa89b11ffaa1782a946132` | ✅ |
| 7 | framework.jar | `dump/framework/framework.jar` | `/system/framework/` | 52 232 351 | `d07a48a4567bc9b7cf2c4ba6dc7af858fe5444b8f09137530d8cad7599c9d2ad` | ✅ |
| 8 | oplus-framework.jar | `dump/framework/oplus-framework.jar` | `/system/framework/` | 12 263 195 | `2a28d4afc87b29ec1185334be2f46f16f98a31460b3a3900abf8b9a43b5b6db7` | ✅ |
| 9 | services.jar | `dump/framework/services.jar` | `/system/framework/` | 44 582 875 | `0bb35032ddc52ce96c0d6623851ba18ecbad450f62e935b1f881fdd1ef0bd116` | ✅ |
| 10 | oplus-services.jar | `dump/framework/oplus-services.jar` | `/system/framework/` | 30 375 272 | `b22f50fa18edba3c3c98731261551aecca432621ea2603365f7ba2a234fb2298` | ✅ |
| 11 | BlurService.apk | `dump/system_ext__BlurService.apk` | `/system_ext/priv-app/BlurService/` | 1 221 953 | `8755ed25146676a3aab506124bcfe66644afa2799c245976857c0e7b7d43c126` | ✅ |
| 12 | Framework resources | `dump/oplus__system_ext__oplus-framework-res.apk` · `dump/android__system__framework-res.apk` | `/system_ext/framework/` · `/system/framework/` | 11 383 678 · 30 188 995 | `b0a04890…962a` · `8e214a4e…4d02` | ✅ |
| 13 | Overlays (RRO) | `dump/*.overlay*.apk` (60 file) | nhiều phân vùng | 45 729 337 (tổng) | trong `checksums.sha256` | ✅ |
| 14 | **libhwui.so** | `dump/native/system__lib64__libhwui.so` | `/system/lib64/` | 19 541 400 | `b6a496c779114683…` (full trong manifest) | ✅ ELF64 AArch64 DYN |
| 15 | **librenderkit.so** | **bên trong** `dump/system_ext__BlurService.apk` → `lib/arm64-v8a/librenderkit.so` | `/system_ext/priv-app/BlurService/lib/arm64/` | 858 424 | `1d1775f8fb25afd6a9e9300ba486cad9d57ab9cc26191cea8a6eda8e733024e2` (băm streaming, **không** trích ra đĩa) | ✅ (khác vị trí kỳ vọng) |
| 16 | RenderEngine extensions | `dump/native/system_ext__lib64__librenderengineextimpl.so` · `libhwuiextimpl.so` · `libguiextimpl.so` · `libgaussgraphic.so` · `liboplusgraphic.so` · `liboplusFssEffects.so` | `/system_ext/lib64/` | 767 544 · 604 376 · 285 808 · 51 456 · 52 184 · 397 336 | trong manifest | ✅ ELF64 AArch64 |
| 17 | SurfaceFlinger | `dump/native/system__bin__surfaceflinger` | `/system/bin/` | 7 812 848 | `a508ead03c7c3bf9…` | ✅ ELF64 AArch64 PIE |

**Phụ trợ quan trọng khác:** `dump/framework/ext.jar` (2 297 664, `c1cdc85a…`), `mediatek-framework.jar` (866 881, `fcb57492…`), `oplus-lbs-services.jar`, `oplus-service-jobscheduler.jar`, `subsystem-framework.jar`, cùng **odex/vdex/art** của `SystemUI`, `OplusLauncher`, `UXDesign`, `Settings`, `Aod`, `VariUIEngine`, `BlurService`, `services`, `oplus-services` (`dump/framework/`) — hữu ích khi cần đối chiếu bytecode đã AOT.

---

## 8. Nhị phân ELF & thư viện nhúng trong APK

**`dump/native/` — 37 ELF, tất cả `ELF64 · AArch64 · DYN`** (kiểm mẫu bằng `readelf -h`, binutils 2.44). Nhóm chức năng:

| Nhóm | File |
|---|---|
| Blur / render | `libhwui.so`, `libhwuiextimpl.so`, `librenderengineextimpl.so`, `libgaussgraphic.so`, `liboplusgraphic.so`, `liboplusFssEffects.so`, `libvulkanextimpl.so`, `libguiextimpl.so`, `libui_ext.so`, `libgui_debug.so` |
| Display / composer | `surfaceflinger`, `libSurfaceFlingerProp.so`, `libnativedisplay.so`, `libcomposer_ext.so` (system_ext + vendor), `hwcomposer.mtk_common.so`, `vendor.oplus.hardware.displaypanelfeature-V1-ndk.so` |
| Graphics core | `libgui.so`, `libui.so`, `libgraphicsenv.so`, `libguiflags.so`, `libui_flags_cc.so`, `libvulkan.so`, `libstatslog_surfaceflinger.so` |
| OPlus misc | `libOplusBlurPreviewJNI.so` (435 600), `libOplusStringJNI*.so`, `liboplus_servers.so`, `liboplusextproperty.so`, `liboplus_display_input.so`, `liboplusinputjni.so`, `liboplusutiljni.so`, `liboplusgui_jni.so`, `liboplushwui_jni.so`, `oplus_performance_shared.so`, `liboplus_gpu_utils.so`, `liboplusvibratoreffect.so` |

**23 APK chứa `.so`** (băm/liệt kê bằng `zipfile`, không giải nén). Đáng chú ý:

| APK | Thư viện nhúng (arm64-v8a) |
|---|---|
| `BlurService.apk` | **`librenderkit.so` (858 424)** — backend render của blur engine |
| `SystemUI.apk` | `libgraphics-core.so` (246 536), `libnative.so` (1 359 432), `libParticleSystemLib.so`, `libChargingEffectsEngine.so`, `libc++.so` |
| `OplusLauncher.apk` | `libeffectEngine.so` (655 200), `libeffects-lib.so`, `liblauncher-imagelib.so`, `libheytaplog.so` |
| `UXDesign.apk` | `libgraphics-lib.so` (235 600), `liboplus_image_process.so`, `libglide-webp.so`, `libsqlcipher.so` |
| `ColorfulEngine.apk` | `libInnoComputeJNI.so`, `libastcenc.so`, `libcoe_lz4.so`, `libETC2Loader.so`, `libPlatformJNI.so` |
| `SystemUIPlugin.apk` | `libnaiveEngine.so` (1 375 592) |
| `KeyguardStyleWidget` / `KeyguardPersonalityClocks` / `Battery` | `libnaiveEngine.so` |

> **Ghi chú:** `librenderkit.so` **không** nằm trong `dump/native/` (danh mục `native` chỉ lấy lib từ `/system/lib64`, `/system_ext/lib64`, `/vendor/lib64`, `/odm/lib64`) ⇒ nếu một pha sau cần phân tích nó, phải trích từ APK (có thể streaming, không cần ghi đĩa).

---

## 9. Công cụ phân tích khả dụng (đường dẫn + phiên bản + trạng thái)

| Công cụ | Đường dẫn | Phiên bản | Trạng thái |
|---|---|---|---|
| Python | `/usr/local/bin/python3` | 3.13.15 | ✅ READY |
| pip | `/usr/local/bin/pip3` | 26.2.2 | ✅ READY |
| binutils (`readelf`, `objdump`, `nm`, `strings`) | `/usr/bin/*` | GNU 2.44 | ✅ READY |
| sqlite3 (CLI) | `tools/linux/sqlite3` | 3.55.0 (2026-12-07) | ✅ READY (native Linux) |
| ripgrep | `tools/linux/rg` | 16.0.0 | ✅ READY (native Linux) |
| sqldiff / sqlite3_rsync | `tools/linux/` | 3.55.0 | ✅ READY |
| zstd | `/usr/bin/zstd` | 1.5.7 | ✅ READY |
| tar / xz / git / curl / jq | `/usr/bin/*` | 1.35 / 5.8.1 / 2.47.3 / 8.14.1 / 1.7 | ✅ READY |
| **Java (JDK/JRE)** | — | — | ❌ **MISSING** |
| jadx | `tools/jadx-1.5.7/bin/jadx` | 1.5.7 | ⛔ BLOCKED-BY-JDK |
| baksmali | `tools/baksmali-3.0.10-fat-release.jar` (+ wrapper `tools/linux/baksmali`) | 3.0.10 | ⛔ BLOCKED-BY-JDK |
| apktool | `tools/apktool_3.0.3.jar` (+ wrapper `tools/linux/apktool`) | 3.0.3 | ⛔ BLOCKED-BY-JDK |
| Ghidra | `tools/ghidra_12.2_PUBLIC/` | 12.2, build 2026-10-16 | ⛔ BLOCKED-BY-JDK (cần JDK 21) |
| magiskboot | `magiskboot.exe` | — | ⛔ Windows PE (`MZ`), không chạy trên Linux |
| sqlite3.exe / sqldiff.exe / sqlite3_rsync.exe / ripgrep-win | `tools/*.exe`, `tools/ripgrep-16.0.0-x86_64-pc-windows-msvc/` | — | ⛔ Windows-only (không dùng) |
| `file`, `unzip`/`zip`, `7z`, `lz4`, `cpio` | — | — | ❌ MISSING (dùng `python zipfile`, `readelf`, `tar` thay thế) |
| Python libs: `capstone`, `lz4`, `androguard`, `pyelftools`, `zstandard`, `networkx`, `numpy`, `pandas` | — | — | ❌ MISSING (pip khả dụng) |

**Hệ quả quan trọng — hai đường phân tích khả dụng ngay:**

1. **String-level trên dex (không cần JDK):** mọi `classes*.dex` của 6 artifact lớn đều **STORED** (`compress_type=0`) ⇒ `rg -a`/`strings` trực tiếp trên `.jar`/`.apk` là hợp lệ, không cần giải nén. Dùng được cho: truy vết tên property (`ro.oplus.lightos.ams`), tên class/method (`CustomRectFSpringAnim`, `OplusBlurViewUtils`, `ScrimControllerExImp`), chuỗi log, hằng số.
2. **Native-level (không cần JDK):** `readelf`/`objdump`/`strings` trên 37 ELF + `librenderkit.so` ⇒ đối chiếu symbol `BlurFilter::drawBlurRegion`, `KawaseBlurDualFilter`, `IBlurUtilsExt`, `setPersistentEarlyWakeup`.

---

## 10. Cây giải mã hiện có

| Kiểm tra | Kết quả |
|---|---|
| Thư mục `smali/`, `decompiled/`, `resources/`, `jadx-out/`, `apktool-out/` trong `/workspace` | **0** |
| Số file `.java`/`.smali` ngoài repo | **0** |
| Xác nhận từ `dist/MANIFEST.md` | jadx output (1,2 GB), apktool output (263 MB), smali (3,4 MB) **từng tồn tại** và **đã bị loại/xoá** — tái tạo được từ `dump/` + jadx 1.5.7 |

⇒ Không có "trạng thái giải mã cũ" để kế thừa; pha sau phải giải mã lại từ đầu (một lần, có kiểm soát).

---

## 11. Phụ thuộc thiếu & giới hạn khai thác

| # | Thiếu / giới hạn | Ảnh hưởng | Cách khắc phục (pha sau) |
|---|---|---|---|
| L-01 | **Không có JDK** | jadx/baksmali/apktool/ghidra đều không chạy | `sudo apt-get install -y openjdk-21-jre-headless` (~250 MB) |
| L-02 | `roadmap/phase-05-6-proposal.md` không tồn tại | Không có tiêu chí nghiệm thu chính thức của 05.6 | Do chủ sở hữu cung cấp/soạn trước 05.6B |
| L-03 | `app_v2.xml` **không** có trong `dump/` | `F-4.01` hiện chỉ dựa trên bản copy rời `/workspace/project/app_v2.xml` (`c36ab1e5…21d2`) | Re-pull `/my_stock/etc/config/app_v2.xml` + ghi hash vào manifest |
| L-04 | Chỉ **1** `init*.rc` (`system/etc/init/surfaceflinger.rc`) | `ME-03` (writer `sys.oplus.*` trong init) không đóng được | Thu thập `/system/etc/init/*.rc`, `/vendor/etc/init/*.rc`, `/system_ext/etc/init/*.rc` |
| L-05 | `ramdisk.cpio` còn nén **LZ4 legacy**; không có `lz4` CLI | Chưa liệt kê được nội dung ramdisk (module, `.rc`, sepolicy) | `apt-get install -y lz4` hoặc `pip install lz4` |
| L-06 | Không có `init_boot.img` | Chưa đủ bức tranh chuỗi boot v4 (ramdisk generic) | Thu thập thêm nếu cần |
| L-07 | `kernel` là bản đã giải nén, không trùng slice `boot.img` | Không so byte-level trực tiếp được | Giải nén lại `boot.img` bằng công cụ hỗ trợ `lz4_legacy` |
| L-08 | Không có thiết bị trong phiên | `ME-07`, `ME-09`, `ME-11`, `ME-12`, `ME-13`, runtime của `ME-08` bị chặn | Chỉ mở khi có uỷ quyền runtime riêng (§6 handoff) |
| L-09 | Không có `androguard`/`capstone`/`pyelftools` | Thiếu công cụ dex/ELF mức API trong Python | `pip install androguard capstone pyelftools` |
| L-10 | `overlay_list_now.txt` chỉ phản ánh **1** user | `ME-12` (RRO theo user) chưa đóng | `cmd overlay list --user all` trên thiết bị |

---

## 12. Ánh xạ findings còn mở → artifact hiện có (mức sẵn sàng)

Ký hiệu: **R-NOW** = làm được ngay, không cần cài gì · **R-JDK** = cần JDK · **PARTIAL** = chỉ một phần · **BLOCKED-DEVICE** · **CLOSED**.

| Mã | Nội dung | Artifact đã có | Trạng thái |
|---|---|---|---|
| `ME-01` | Parser `app_v2.xml` (`memory="4,6,8"`, `priority`, `nandswap`) | `oplus-services.jar` (string `app_v2.xml` đã thấy trong jar), `services.jar` | **R-JDK** (+ L-03) |
| `ME-02` | Cơ chế `exported=false` khi cài data-app (`F-4.04`) | `services.jar` (4 dex), `oplus-services.jar` (3 dex) | **R-JDK** |
| `ME-03` | Writer/consumer `sys.oplus.*`, `ro.oplus.display.disable.volume_blur`, `ro.oplus.lightos.ams`, `BlurUtils.isMaterialBlurJumpSupported` | 44 APK + 37 ELF (**R-NOW** mức string) + chỉ 1 `.rc` | **PARTIAL** (L-04) |
| `ME-04` | Đồng nhất enum `AnimLevel`/`UIUtil`/`RoundCornerUtil` giữa các APK | `SystemUI.apk`, `SystemUIPlugin.apk`, `UXDesign.apk`, `ColorfulEngine.apk`, `OplusLauncher.apk`, `oplus-framework.jar` | **R-JDK** |
| `ME-05` | Nhánh AOSP nền (QPR2 vs OEM giữ cờ cũ) | `build.prop` fingerprint `CP2A.260605.016` | **PARTIAL** (đối chiếu tài liệu AOSP offline) |
| `ME-06` | XML `OSense`/`Athena`/preload của đúng build | **14** file `*osense*` + **3** file `*athena*` trong `dump/config/partitions/my_{product,stock}/etc/extension/` | **R-NOW** (chỉ cần đọc) |
| `ME-07` | `Stage 1g` priv-app + `exported=true` | — | **BLOCKED-DEVICE** |
| `ME-08` | `[bindService] success=true`, `backgroundBlurRadius` khi mở shade | `BlurService.apk` + `librenderkit.so` + `SystemUI.apk` (tĩnh: **R-JDK**/R-NOW) | **PARTIAL** — runtime BLOCKED-DEVICE |
| `ME-09` | Benchmark jank/RAM/pin/nhiệt trên MT6835 | — | **BLOCKED-DEVICE** |
| `ME-10` | RAM thật / `ro.oplus.memory.size` | đã đóng bằng output Termux (Phase 05.4) | **CLOSED** |
| `ME-11` | Đối chứng cold-boot `anim_level=1..4` | — | **BLOCKED-DEVICE** |
| `ME-12` | `cmd overlay list --user all` | `dump/config/overlay_list.txt` (1 user) + 60 overlay APK | **PARTIAL** |
| `ME-13` | `dumpsys SurfaceFlinger` khi shade mở | `surfaceflinger` binary + `libSurfaceFlingerProp.so` (tĩnh) | **PARTIAL** — runtime BLOCKED-DEVICE |
| `ME-14` | Ý nghĩa `ro.oplus.lightos.ams` | tất cả dex (STORED) | **R-NOW** (rg trên dex) |
| `ME-15` | Lý do phân loại sản phẩm | — | **OUT-OF-SCOPE** (quyết định OEM) |
| `CAP-01` | Advanced springs (`CustomRectFSpringAnim`, `ta.gdc`/`ta.gdx`, `ui.gdc.gdb()`) | **`OplusLauncher.apk` hash khớp tuyệt đối** + `OplusLauncher.odex/vdex` | **R-JDK** ⇒ gỡ `DEFER FOR SPECIFIC EVIDENCE` |
| `CAP-04` | Window corners (`OplusWindowAnimationManager`, `TransitionAnimationExtImpl`, `RectTransformHelper`) | `oplus-framework.jar`, `services.jar`, `SystemUI.apk`, `oplus-framework-res.apk` | **R-JDK** |
| `CAP-08`–`CAP-11` | Live blur / shade / QS / notification material | `BlurService.apk`, `librenderkit.so`, `libhwui.so`, `libhwuiextimpl.so`, `libgaussgraphic.so`, `surfaceflinger` | **PARTIAL** (tĩnh khả dụng, runtime BLOCKED) |
| `CAP-12` | COUI lighting (spotlight/caustic/stroke) | `UXDesign.apk`, `ColorfulEngine.apk`, `SystemUIPlugin.apk`, `oplus-framework-res.apk` | **R-JDK** (xác nhận `com.oplus.appcompat.texture_effect.Enable` vắng mặt) |

**Kết luận:** 6 hạng mục chuyển từ "thiếu artifact" sang "chỉ thiếu JDK" (`ME-01`, `ME-02`, `ME-04`, `CAP-01`, `CAP-04`, `CAP-12`), 1 hạng mục đã đủ dữ liệu ngay (`ME-06`), 2 hạng mục làm được ở mức string ngay (`ME-14`, một phần `ME-03`).

---

## 13. Đề xuất pha kế tiếp 05.6B (giới hạn, **chưa thực hiện**)

| Bước | Nội dung | Điều kiện |
|---|---|---|
| B1 | `sudo apt-get install -y openjdk-21-jre-headless` + `lz4`; `pip install androguard capstone pyelftools lz4` | Cần uỷ quyền cài đặt |
| B2 | Giải mã **read-only** ra **ngoài repo** (`/workspace/analysis-out/…`): `OplusLauncher.apk` → trả lời `CAP-01` + xung đột `C4` | Sau B1 |
| B3 | Giải mã `oplus-services.jar` + `services.jar` → `ME-01`, `ME-02` (kèm L-03 re-pull `app_v2.xml`) | Sau B1 |
| B4 | Trích `librenderkit.so` từ APK (streaming) → symbol map `BlurFilter`/`Kawase*`/`setPersistentEarlyWakeup` | Không cần JDK |
| B5 | Đọc 14+3 XML `OSense`/`Athena` → đóng `ME-06` ở mức tài liệu | Không cần JDK |

**Không** nằm trong 05.6B: mọi thao tác thiết bị, module, `setprop`, patch APK/JAR, hay viết code Blurnie.

---

## 14. Phụ lục — lệnh đã dùng (tất cả chỉ đọc)

```text
uname -a · nproc · free -h · df -h /workspace · du -sh <dirs>
python3 - (hashlib)        # băm streaming: boot.img, vendor_boot.img, kernel, ramdisk.cpio, dtb,
                           # syms.txt, prop.txt, app_v2.xml, overlay_list_now.txt, librenderkit.so
python3 - (hashlib)        # verify 496/496 checksum từ dump/metadata/checksums.sha256
python3 - (struct)         # parse header boot.img / vendor_boot.img
python3 - (zipfile)        # liệt kê entry + compress_type + .so nhúng trong 104 APK ở dump/
readelf -h <5 ELF mẫu>     # xác nhận ELF64/AArch64
command -v / --version     # 20 công cụ hệ thống
sha256sum -c SHA256SUMS    # /workspace/dist (2 archive OK)
find / grep                # tìm cây giải mã, .rc, *osense*, *athena*, app_v2*
```

**Không** có lệnh nào ghi vào `dump/`, image firmware, hay thiết bị. Thay đổi duy nhất trên đĩa: thư mục `phase-05-6a-workspace-inventory/` chứa chính tài liệu này (**chưa** commit, **chưa** push).
