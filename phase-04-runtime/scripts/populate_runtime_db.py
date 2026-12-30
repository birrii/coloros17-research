#!/usr/bin/env python3
"""Populate runtime_findings / runtime_evidence in the shared research.db (Phase 04)."""
import os, sqlite3

DB = os.path.join(os.path.dirname(__file__), "..", "..",
                  "phase-03-static-reverse-engineering", "research.db")

FINDINGS = [
 ("F-4.01", "app_v2_sku_disable_list", "Verified",
  "/my_stock/etc/config/app_v2.xml",
  "<disable pkg=\"com.oplus.blur\" priority=\"10\" memory=\"4,6,8\"/>",
  "SKU disable list prevents PackageManagerService from installing com.oplus.blur on 4/6/8 GB devices. Same file also disables aipaint, aiwidgets, leftscreen, beaconlink(memory=4), nearcomm, dfs, qualityprotect, satellite messaging, heytap wallet (del_disable) and several preload apps.",
  "This is the real capability switchboard of the SKU; flag-level fixes cannot restore a package that is never installed."),
 ("F-4.02", "blur_engine_chain", "Verified",
  "app_v2.xml -> PMS -> OplusBlurStartable -> Blur.initBlur -> ServiceConnector -> bind fail",
  "E/OplusBlurStartable: [bindService] device isn't supported; W/ActivityManager: Unable to start service Intent { act=com.oplus.BlurService pkg=com.oplus.blur }: not found",
  "End-to-end chain verified at runtime: feature row deleted -> start() gate opens -> BlurDrawableManager.init() -> ServiceConnector.bindService() fails because com.oplus.blur is not installed. Result: zero blur compositing (160/160 layers backgroundBlurRadius=0) while material code still writes transparent fills at anim_level<=2.",
  "The transparent-without-backdrop artefact at anim_level=1 is a consequence of the SKU decision, not a scrim bug."),
 ("F-4.03", "appfeature_sqlite_provider", "Verified",
  "com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider",
  "db=/data/system/config_feature.db table=app_feature(_id,featurename,parameters,lists); isFeatureSupport(key)=row exists",
  "App features are SQLite rows served by system_server, writable only with oplus.permission.OPLUS_COMPONENT_SAFE (shell uid rejected, root uid accepted). Rows can be deleted/inserted at runtime, but ConfigManager.execAppFeatureInit() re-imports XML at every boot.",
  "Enables no-reflash A/B testing of feature gates, including creating an undeclared key such as com.oplus.appcompat.texture_effect.Enable."),
 ("F-4.04", "data_app_export_downgrade", "Verified",
  "pm query-services com.oplus.blur",
  "manifest exported=true; after pm install into /data/app: ServiceInfo exported=false; bind -> SecurityException: Not allowed to bind to service",
  "A data-app copy of a system service is forced exported=false by platform/OEM policy even though it is platform-signed (seinfo=platform). The blur engine is therefore only usable as a priv-app installed from /system_ext/priv-app.",
  "No flag/appop/pm command can promote a data-app service to exported; the priv-app route is mandatory."),
 ("F-4.05", "blurservice_package_facts", "Verified",
  "system_ext__BlurService.apk / com.oplus.blur",
  "package=com.oplus.blur versionCode=170000007 versionName=17.0.7 minSdk=33 targetSdk=37 service=com.oplus.blur.BlurService exported=true singleUser=true permission=oplus.permission.OPLUS_COMPONENT_SAFE action=com.oplus.BlurService AppCode=140101 READ_FRAME_BUFFER requested; v2/v3 signed, no v1",
  "Engine identity and requirements for any future re-enable work.",
  "READ_FRAME_BUFFER is signature|privileged; platform signature plus priv-app placement is what allows screen capture."),
 ("F-4.06", "overlay_count_discrepancy", "Verified",
  "cmd overlay list",
  "runtime enabled overlays = 56; static catalogue (Phase 03.5) recorded 22 (OPlus-specific only)",
  "The Phase 03.5 catalogue counts OPlus RROs, not all enabled overlays; Google/MTK mainline overlays and the three com.android.systemui:{neutral,accent,dynamic} theme overlays are additional.",
  "Report numbers must not be compared naively across phases."),
 ("F-4.07", "runtime_confirms_static", "Verified",
  "phase-03 findings F-3.3-01 / F-3.3-14 / F-3.5-xx",
  "ro.oplus.animationlevel absent + ro.oplus.lightos=true -> platform anim level 1; unirender composeuni props all false/0; texture_effect.Enable row absent; gauss_blur_disabled row _id=50 present",
  "Six Phase 03 static conclusions confirmed at runtime; no contradictions found.",
  "sys.oplus.blur_enable / live_blur / support_blur remain Unknown (no consumer found in acquired APKs)."),
]

EVIDENCE = [
 ("F-4.01", "device file", "/my_stock/etc/config/app_v2.xml", "1608 bytes, 31 lines; line 20 carries the com.oplus.blur entry"),
 ("F-4.01", "package manager", "pm list packages [-u] | grep -i blur", "empty; 119 other /system_ext packages installed"),
 ("F-4.02", "logcat", "BlurApp_1.0.49-ServiceConnector", "[bindService] success=false then device isn't supported"),
 ("F-4.02", "dumpsys", "SurfaceFlinger", "160 x backgroundBlurRadius=0; BlurUtils::setPersistentEarlyWakeup present"),
 ("F-4.03", "content provider", "AppFeatureProvider", "_id=50 gauss_blur_disabled parameters=NULL; _id=231 pan_view; texture_effect.Enable absent"),
 ("F-4.04", "pm", "pm query-services -a com.oplus.BlurService", "exported=false after data-app install; manifest says true"),
 ("F-4.05", "AXML parse", "AndroidManifest.xml", "versionCode=170000007 minSdk=33 targetSdk=37 exported=true AppCode=140101"),
 ("F-4.06", "cmd", "cmd overlay list", "56 enabled"),
]


def main():
    con = sqlite3.connect(os.path.abspath(DB))
    con.executescript("""
    CREATE TABLE IF NOT EXISTS runtime_findings(
        finding_id TEXT PRIMARY KEY,
        area TEXT,
        confidence TEXT,
        subject TEXT,
        evidence TEXT,
        summary TEXT,
        implication TEXT
    );
    CREATE TABLE IF NOT EXISTS runtime_evidence(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        finding_id TEXT,
        source_kind TEXT,
        source_ref TEXT,
        observed TEXT
    );
    """)
    con.executemany("INSERT OR REPLACE INTO runtime_findings VALUES (?,?,?,?,?,?,?)", FINDINGS)
    con.execute("DELETE FROM runtime_evidence")
    con.executemany("INSERT INTO runtime_evidence(finding_id,source_kind,source_ref,observed) VALUES (?,?,?,?)", EVIDENCE)
    con.commit()
    print("runtime_findings:", con.execute("select count(*) from runtime_findings").fetchone()[0])
    print("runtime_evidence:", con.execute("select count(*) from runtime_evidence").fetchone()[0])
    print("integrity:", con.execute("pragma integrity_check").fetchone()[0])
    con.close()


if __name__ == "__main__":
    main()
