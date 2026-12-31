# ME-01 — `app_v2.xml`: có được đọc hay không?

## Kết luận (đã sửa so với 05.6B)

**Có.** Hằng số `PATH_FILE_APPXML_V2` đúng là **không được dùng**, nhưng file `app_v2.xml` vẫn được nạp qua **đường quét thư mục chung**. Kết luận "app_v2.xml không được parse" của 05.6B là **sai ở trường hợp tổng quát**.

## 1. Hai đường nạp

| Đường | Cơ chế | File |
|---|---|---|
| Trực tiếp (V1) | ghép chuỗi `partition + "/etc/config/app.xml"` rồi `FileHelper.isFileReadable` | `app.xml` |
| Quét thư mục (V2) | `findXmlFile(Pair<root, label>)` | **mọi** `*.xml` trong `<root>/etc/config/` |

```java
private void findXmlFile(Pair<String,Integer> pair) {
    File configDir = new File(pair.first + "/etc/config");
    if (!configDir.exists() || !configDir.isDirectory()) { Slog.w(...); return; }
    if (!configDir.canRead()) { ... return; }
    for (File f : configDir.listFiles()) {
        if (!f.isFile()) continue;
        if (!f.getPath().endsWith(".xml")) { Slog.i("Non-xml file ..."); continue; }
        if (!f.canRead()) { ... continue; }
        mBlackAppXmlPartitionsV2.get(pair).add(f.getAbsolutePath());
    }
}
```

**Quét một cấp**, không đệ quy. Số nguyên trong `Pair` (10, 7, 6, 9, 8…) là **nhãn**, không phải độ sâu — `findXmlFile` không dùng nó để đi sâu.

## 2. Các root được quét (`ALL_CUSTOM_PARTITIONS`)

| Root | Nhãn |
|---|---|
| `OplusEnvironment.getMyStockDirectory()` | 10 |
| `OplusEnvironment.getMyProductDirectory()` | 7 |
| `my_product/cust` | 6 |
| `getMyRegionDirectory()` | 9 |
| `getMyCarrierDirectory()` | 8 |
| `getMyCompanyDirectory()` | 8 |
| `my_carrier/cust` | 6 |
| `getMyEngineeringDirectory()` | 6 |
| `MY_MANIFEST_ROOT` (mặc định `/my_manifest`) | 6 |

⇒ `/my_stock/etc/config/app_v2.xml` **nằm trong tập được quét** (một cấp, đuôi `.xml`). Nếu partition `my_stock` được mount và thư mục đọc được, file **được đưa vào danh sách và parse**.

## 3. Cú pháp parser (`parseAppState` + `parseOneItem`)

| Thành phần | Giá trị |
|---|---|
| Tag | `enable`, `disable`, `black`, `del_enable`, `del_disable` |
| Thuộc tính | `pkg`, `name`, `memory`, `priority` |
| Tag lạ | log `"parseAppState: unknown tag -> ..."` và bỏ qua |

```java
parseOneItem(parser, defaultPriority, targetMap, needApkName):
    name = attr("pkg");
    if (needApkName) { apkName = attr("name"); if (!empty) name = apkName + SPLIT + name; }
    priority = attr("priority") ?: defaultPriority;
    if (!targetMap.containsKey(name) || priority < targetMap.get(name)) targetMap.put(name, priority);
```

- **`priority` thấp hơn thắng** (ghi đè khi cùng khoá). Đây là **ưu tiên trong cùng một map**, không phải thứ tự nạp file.
- `del_enable` / `del_disable` **bắt buộc** có `name`, khoá = `name + SPLIT + pkg`.
- `memory`: nếu **có** thuộc tính, tách theo `,`, so với `getTotalProcMemInfoGB()`; không khớp ⇒ **bỏ item** (log `"memory total: ... not disable."`). Nếu **không có** thuộc tính ⇒ **không lọc**.
- `getTotalProcMemInfoGB()` đọc `/proc/meminfo` và **làm tròn lên** mốc gần nhất trong `{2,3,4,6,8,12,16,24}`.

## 4. Xử lý lỗi

- `parseSingleAppConfigXml` bọc `parseAppState` trong `try/catch Exception` → log → `closeQuietly` → **đi tiếp file sau**. XML hỏng **không** làm chết parser.
- `parseAppListFromFile` gặp `IOException` thì `printStackTrace()` rồi **rethrow** (khác nhánh trên).

## 5. File `/workspace/project/app_v2.xml` (đứng riêng)

| Thuộc tính | Giá trị |
|---|---|
| Kích thước | 1.608 byte, tạo 2026-12-30 14:26 |
| Root | `<app version="1.0">` |
| Tag dùng | `disable`, `del_disable` |
| Thuộc tính dùng | `pkg`, `priority`, `name` |

Đối chiếu schema: **khớp hoàn toàn** (tag + thuộc tính đều nằm trong tập parser hỗ trợ, kể cả `del_disable` + `priority`). Đây là bằng chứng file thuộc **cùng định dạng** với parser 1.0.12.

**Chưa chứng minh** được nó là file của **chính RMX3943**: trong `dump/` **không có** thư mục `my_stock/etc/config` (kiểm bằng `find`), nên không thể so hash với bản trên máy. ⇒ Giữ mức "khớp định dạng, chưa xác nhận nguồn gốc thiết bị".

## 6. Ảnh hưởng tới Blurnie

1. Muốn thêm/ bớt app bị disable trên máy này, đặt `app_v2.xml` vào `<partition>/etc/config/` là **đủ** — parser quét mọi `.xml`.
2. `priority` chỉ giải quyết xung đột **trong cùng map**; thứ tự nạp file **không** quyết định kết quả.
3. `memory` là cổng theo RAM — máy 6 GB sẽ khớp `memory="6"` và cả `memory="8"`? **Không**: so sánh là `memorylist.contains(totalMemory)` với `totalMemory` đã làm tròn lên, nên chỉ khớp đúng mốc.
