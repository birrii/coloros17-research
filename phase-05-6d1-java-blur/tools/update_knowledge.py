#!/usr/bin/env python3
"""Áp delta 05.6D.1 vào BLURNIE-KNOWLEDGE-INDEX.json (chạy một lần, từ gốc repo)."""
import json

PHASE = '05.6D.1'
DIR = 'phase-05-6d1-java-blur/'
SV, PU = 'STATICALLY_VERIFIED', 'PARTIALLY_UNDERSTOOD'
# id: (status, evidence numbers, understanding, remaining)
DELTA = {
    'BLR-01': (PU, '17', 'Đường PlatformStatic qua BlurService; chưa đối chiếu định nghĩa Path A cũ.', 'Đối chiếu nhãn Path A–D.'),
    'BLR-06': (SV, '22', 'Data class: bán kính, màu/mix, góc, stroke, shadow, optics, window; không chứa cổng.', ''),
    'BLR-07': (SV, '09 10 15', 'Qua BlurService; không có buffer thì không vẽ nội dung và không rơi về dự phòng.', ''),
    'BLR-08': (SV, '19 24', 'Chụp qua OplusWindowManager.getScreenshot, thu 0.05, GaussianBlur CPU bán kính 13.', ''),
    'BLR-09': (PU, '04 20', 'decideBlurType và blurForHeadsUp đã đọc.', 'Các CardType khác và motion mix.'),
    'BLR-10': (PU, '02 13', 'Cấp bán kính 250 và bảng mix QS; factory nền QS tĩnh không tới được.', 'Consumer còn lại.'),
    'BLR-12': (PU, '20', 'Motion (SurfaceFlinger) cần mức 1 hoặc ANIM_DYNAMIC_BLUR, công tắc material blur, gauss không tắt.', 'Đường volume, shutdown.'),
    'BLR-13': (PU, '19', 'BlurType.Static dùng StaticBlurManager.', 'Caller và cổng.'),
    'BLR-14': (SV, '06 07 08', 'Bitmap hình nền mờ sẵn (radius 500, thu 1/20) cho scrim và card ở mức 3.', ''),
    'BLR-15': (PU, '15 17', 'Client bind và retry; service giới hạn cửa sổ và tần suất chụp.', 'Vòng đời phía service, pause/resume.'),
    'BLR-16': (SV, '16', 'SystemUI -> Binder -> BlurService -> librenderkit; không JNI trực tiếp.', ''),
    'BLR-17': (PU, '02', 'Bán kính theo bề mặt.', 'Bảng đầy đủ theo bề mặt và đơn vị phía native.'),
    'BLR-18': (PU, '08 09 10', 'Hành vi khi thiếu service/buffer đã đọc cho PlatformStatic và BlendWallpaper.', 'Motion, WindowBg.'),
    'BLR-19': (PU, '21', 'B3 dùng setBackgroundBlurRadius, cần CrossWindowBlurListeners và isHighEndGfx.', 'Kiểm trên máy và phía WM.'),
    'GPU-04': (PU, '15', 'BlurService chụp layer ở frameScale 0.25.', 'Các mức thu nhỏ bên trong librenderkit.'),
    'MAT-01': (PU, '12', 'Bản SystemUI tắt material khi mức không thuộc 1..2.', 'Bản Launcher/plugin/uxdesign.'),
    'MAT-02': (PU, '12', 'Cổng stroke, blur, nền cửa sổ tách riêng.', 'Phân loại đầy đủ.'),
    'MAT-07': (SV, '12', 'Stroke COUI cần mức 1..2 và system_material_stroke_enable=1; máy đang 3 và 0.', ''),
}

doc = json.load(open('BLURNIE-KNOWLEDGE-INDEX.json'))
for item in doc['items']:
    if item['id'] not in DELTA:
        continue
    status, nums, understanding, remaining = DELTA[item['id']]
    item['research_status'] = status
    item['current_understanding'] = understanding
    item['remaining_questions'] = remaining
    item['known_limitations'] = 'Chỉ phân tích tĩnh.'
    item['evidence_level'] = 'DIRECT_BYTECODE'
    item['evidence_locators'] = [f'{DIR}evidence.jsonl#EV-6D1-{n}' for n in nums.split()]
    if DIR not in item['source_documents']:
        item['source_documents'].append(DIR)
    item['design_readiness'] = 'NOT_ASSESSED' if status == SV else 'RESEARCH_REQUIRED'
    item['last_reviewed_phase'] = PHASE
json.dump(doc, open('BLURNIE-KNOWLEDGE-INDEX.json', 'w'), ensure_ascii=False, indent=1)
