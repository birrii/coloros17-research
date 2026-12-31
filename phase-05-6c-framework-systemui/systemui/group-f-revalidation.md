# Group F — tái kiểm chứng trên 9 DEX SystemUI

Corpus mở rộng: classes.dex + classes2..classes9 (đầy đủ 9 container). Dùng ranh giới token chính xác.

| # | Identifier | Số file khớp | Verdict 05.6C-3 | Ghi chú |
|---|---|---|---|---|
| 1 | `sys.oplus.anim_level` | 0 (chuỗi chính xác), 16 khớp `persist.sys.oplus.anim_level` | **GIỮ NGUYÊN**: declaration without consumer | dương tính giả substring đã loại đúng |
| 2 | `sys.oplus.blur.level` | 0 | **GIỮ NGUYÊN** | không có reader |
| 3 | `sys.oplus.device_level` | 0 | **GIỮ NGUYÊN** | không có reader |
| 4 | `sys.oplus.high_end_device` | 0 | **GIỮ NGUYÊN** | không có reader |
| 5 | `debug.renderengine.graphite` | 0 | **GIỮ NGUYÊN** | SurfaceFlinger đọc khoá khác |
| 6 | `ro.oplus.display.disable.volume_blur` | 1 (`VolumeFeatureOption:25`) | **GIỮ NGUYÊN**: hằng số private, không có read site | xác nhận trên 9 DEX |
| 7 | `com.android.systemui.disable_volume_blur` | 1 (`FeatureOption:33`) | **GIỮ NGUYÊN** | hằng số, không đọc |
| 8 | `com.android.systemui.qs_deform_enable` | 0 | **GIỮ NGUYÊN** | feature khai báo nhưng không ai đọc |

## Kết luận

- **8/8 giữ nguyên** verdict trên corpus đầy đủ. Không có identifier nào được nâng lên thành *active consumer*.
- Blur âm lượng thực sự bị chi phối bởi `VolumeMaterialCapability` (chưa đọc thân) chứ không bởi hai prop trên.
- Không gọi identifier nào là obsolete: chúng tồn tại thật, chỉ không có consumer trong phạm vi đã kiểm.
