# ColorOS 17 · RMX3943 EU

**Phase 1 · Public evidence review · 30 December 2026**

[Tổng hợp phát hiện](findings-index.md) · [Nguồn](sources.md) · [Nhật ký](research-log.md) · [Đề xuất Phase 2](roadmap/phase-2-proposal.md)

## Kết luận cho realme 14x 5G

**Chưa có đủ bằng chứng để chọn một giá trị `persist.sys.oplus.anim_level` cho bản EU .110.** Một ứng dụng cộng đồng mô tả mức 1–3, trong khi một script khác dùng mức 4 cùng nhiều thay đổi khác. Chưa xác định được thành phần nào trên máy đọc khóa này, xử lý giá trị ngoài phạm vi ra sao hoặc đọc lại vào lúc nào. [Đối chiếu từng báo cáo](animation/animation-tiers.md).

Đầu mối đáng ưu tiên là [tài liệu thanh điều hướng nổi của coui17](visual-effects/liquid-acrylic.md). Tác giả mô tả mối liên hệ giữa mức animation, viền sáng, bóng và trạng thái tiết kiệm pin. Đây là báo cáo của dự án bên thứ ba. Chưa thể suy ra Control Center của 14x dùng cùng cơ chế. Nếu viền bị lỗi nhưng cửa sổ vẫn đi đúng quỹ đạo, nên kiểm tra cách vẽ viền trước khi quy cho tham số lò xo.

- **Hiệu ứng** · Contour glow là tùy chọn có tài liệu trên một số máy. Khả năng hiển thị trên RMX3943 EU chưa rõ. Android 17 QPR2 cũng thay đổi cơ chế hỗ trợ [blur giữa các cửa sổ](visual-effects/blur-and-transparency.md). Chỉ biết API 37 thì chưa xác định được nhánh QPR.
- **Kiến trúc** · OPPO mô tả Living Flow Design, Luminous Rendering Engine và Laminar Flow Engine ở ba góc độ thiết kế, kết xuất và phân phối tài nguyên. [Số liệu của hãng](performance/laminar-flow-engine.md) chưa được kiểm chứng riêng trên 14x.
- **Dự án nên đọc trước** · [ColorOS++, SC17, Oxygen Customizer và coui17](ecosystem/projects.md) giúp xác định giới hạn theo phiên bản. [Bluryy](ecosystem/modules.md) cho thấy một gói có thể đổi nhiều yếu tố. Không có module nào trong đợt rà soát này được xác nhận tương thích với đúng bản EU và KernelSU-Next của bạn.
- **Phase 2** · xác minh phiên bản từng thành phần, tìm nơi đọc giá trị, rồi đối chiếu chuyển động, hình dạng, bóng và thời gian khung hình riêng biệt. [Ma trận tương thích](roadmap/compatibility-matrix.md) ghi rõ những gì còn thiếu.

## Reading guide

The technical notes are in English. Start with the [architecture map](architecture/system-overview.md), [motion](animation/motion-architecture.md) and [open questions](roadmap/unresolved-questions.md). For a visual defect, first identify the surface and the phase of the interaction. For a project, read the exact release limitation before the feature list.

**Target as supplied** · realme 14x 5G, RMX3943 EU, RMX3943_17.0.0.110(EX01), ColorOS 17, Android 17 API 37, Dimensity 6300, KernelSU-Next. [Model evidence](architecture/system-overview.md) is stronger than build evidence. No target access, local firmware work, binary execution, security changes or module testing took place.

## Evidence vocabulary

| Label | Meaning |
|---|---|
| Verified | Directly inspectable code, official documentation or reproducible evidence for the precise claim. A vendor claim can be verified as published without verifying the result. |
| Strong evidence | Independent technical work or consistent reports support the limited conclusion. |
| Community reported | A project or user reports behavior without enough independent replication. |
| Hypothesis | Plausible explanation or proposed discriminator for later research. |
| Unknown | Missing, conflicting or insufficient target evidence. |

Dates refer to the linked publication or update unless explicitly described as an observation. n.d. means the date could not be established. Where no model is named the evidence is generic or the source did not specify one. References to project defaults describe those projects alone.
