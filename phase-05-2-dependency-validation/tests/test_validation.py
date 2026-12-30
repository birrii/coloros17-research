#!/usr/bin/env python3
"""
Bộ kiểm thử đơn vị tất định ngoại tuyến cho Phase 05.2.
Bao phủ:
  - thiếu giá trị / rỗng / sai định dạng (missing values)
  - đảo chiều logic / nghịch đảo ngưỡng số (inversion)
  - fallback (BlurTypeNon, màu đặc tier 4)
  - lan truyền giá trị UNKNOWN (Kleene K3)
  - lệch tuổi cache giữa tiến trình (cache divergence)
  - mất backend độc lập sau khi chọn trong suốt (independent backend loss)
  - toàn vẹn khóa ngoại (FK integrity) trên validation.db
"""

from __future__ import annotations

import sqlite3
import sys
import unittest
from pathlib import Path

PHASE_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = PHASE_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from evaluate_model import FALSE, TRUE, UNKNOWN, evaluate_state, k_and, k_int, k_not, k_or, stock_base_state  # noqa: E402


class TestKleeneAndEvaluator(unittest.TestCase):
    def test_missing_and_invalid_values(self) -> None:
        self.assertEqual(k_int(None, -1), -1)
        self.assertEqual(k_int("", -1), -1)
        self.assertEqual(k_int("abc", -1), -1)
        self.assertEqual(k_int(None, None), UNKNOWN)
        self.assertEqual(k_int(UNKNOWN, 3), UNKNOWN)

    def test_unknown_propagation(self) -> None:
        self.assertEqual(k_and(TRUE, UNKNOWN), UNKNOWN)
        self.assertEqual(k_and(FALSE, UNKNOWN), FALSE)
        self.assertEqual(k_or(TRUE, UNKNOWN), TRUE)
        self.assertEqual(k_or(FALSE, UNKNOWN), UNKNOWN)
        self.assertEqual(k_not(UNKNOWN), UNKNOWN)

        st = stock_base_state()
        st["ro.oplus.lightos.ams"] = UNKNOWN
        res = evaluate_state(st)
        self.assertEqual(res["P-22"], UNKNOWN)
        self.assertEqual(res["P-13"], FALSE)  # anim_level=4 -> <3 là FALSE bất kể default_smooth_weight

    def test_inversion_and_thresholds(self) -> None:
        st1 = stock_base_state()
        st1["persist.sys.oplus.anim_level"] = 1
        st1["persist.sys.oplus.default_smooth_weight"] = 170
        r1 = evaluate_state(st1)
        self.assertEqual(r1["P-13"], TRUE)   # OplusSmoothRoundedManager: <3
        self.assertEqual(r1["P-14"], FALSE)  # InternalPopupWindowExtImpl: >3 (nghịch đảo!)
        self.assertEqual(r1["P-19"], FALSE)  # OplusViewCacheRusHelper: !=1
        self.assertEqual(r1["P-18"], FALSE)  # NMS.IS_LOW_ANIM_LEVEL: >=3

        st4 = stock_base_state()
        st4["persist.sys.oplus.anim_level"] = 4
        r4 = evaluate_state(st4)
        self.assertEqual(r4["P-13"], FALSE)
        self.assertEqual(r4["P-14"], TRUE)
        self.assertEqual(r4["P-19"], TRUE)
        self.assertEqual(r4["P-18"], TRUE)

    def test_fallback_blur_type_non(self) -> None:
        st = stock_base_state()
        st["persist.sys.oplus.anim_level"] = 1
        st["com.android.systemui.gauss_blur_disabled"] = True
        r = evaluate_state(st)
        self.assertEqual(r["P-07"], TRUE)   # Fallback BlurTypeNon
        self.assertEqual(r["P-04"], FALSE)  # OplusBlurStartable skipped

    def test_cache_divergence_mixed_ages(self) -> None:
        st = stock_base_state()
        st.update({
            "persist.sys.oplus.anim_level": 3,
            "anim_level_sysui": 1,
            "anim_level_launcher": 3,
            "anim_level_fwk": 3,
            "anim_level_ss": 3,
        })
        r = evaluate_state(st)
        self.assertEqual(r["P-03"], TRUE)   # SystemUI (1) chọn transparent
        self.assertEqual(r["P-08"], FALSE)  # Launcher (3) còn dùng spring LightOS
        self.assertEqual(r["P-19"], TRUE)   # system_server (3) còn giữ ViewCache
        self.assertEqual(r["P-21"], TRUE)   # Vẫn dính C1

    def test_independent_backend_loss_after_transparent(self) -> None:
        st = stock_base_state()
        st.update({
            "persist.sys.oplus.anim_level": 1,
            "com.android.systemui.gauss_blur_disabled": False,
            "app_v2_disables_blur": True,
            "blur_service_exported_ok": False,
        })
        r = evaluate_state(st)
        self.assertEqual(r["P-03"], TRUE)   # Đã chọn trong suốt
        self.assertEqual(r["P-04"], TRUE)   # Cổng SystemUI mở
        self.assertEqual(r["P-05"], FALSE)  # Backend BlurService mất
        self.assertEqual(r["P-06"], FALSE)  # End-to-end blur thất bại
        self.assertEqual(r["P-21"], TRUE)   # Xung đột C1 vẫn kích hoạt!

    def test_sqlite_fk_integrity(self) -> None:
        db_path = PHASE_DIR / "database" / "validation.db"
        if not db_path.exists():
            self.skipTest("Chưa tạo validation.db")
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
        conn.close()


if __name__ == "__main__":
    unittest.main()
