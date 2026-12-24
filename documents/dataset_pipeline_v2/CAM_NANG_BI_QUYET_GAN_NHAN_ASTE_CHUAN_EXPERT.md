# CẨM NANG BÍ QUYẾT GÁN NHÃN ASTE CHUYÊN SÂU (EXPERT ANNOTATION MANUAL — v2.1)
> **Dự án:** Nghiên cứu Khoa học — Giám sát Ngập lụt Đô thị TP.HCM bằng Khai phá Tri thức Đa phương thức (`RadiNet` / Multimodal ASTE)  
> **Phiên bản:** **v2.1 (Chuẩn Quốc tế — Anti-Greedy Core Opinion & Controlled Multi-Triplet Splitting)**  
> **Cơ sở nâng cấp:** Kế thừa 110 mẫu vàng chuyên gia (`v1.0`) và chuẩn hóa theo chuẩn học thuật (*Polish-ASTE* LREC-COLING 2024; *UIT-ViSD4SA* PACLIC 2021) nhằm trị dứt điểm lỗi **gán Opinion quá tham lam** (kéo lấn qua dấu phẩy `,`/`;` sang mệnh đề bổ nghĩa phụ hoặc lời bình luận thứ cấp — nguyên nhân làm Strict Triplet F1 tụt sâu từ `50.07%` xuống `32.15%`), đồng thời **KHÔNG ép cắt ngắn cơ học** các cụm Opinion dài tự nhiên, trọn nghĩa của tiếng Việt.  
>
> 🔥 **TÔN CHỈ TỐI THƯỢNG (DÀNH CHO CHUYÊN GIA & AI AGENT):**  
> *"ĐỌC HẾT CÂU + HIỂU TRỌN VẸN NGỮ CẢNH + LẤY TRỌN Ý CHÍNH MỘT MỆNH ĐỀ (DÀI HỢP LÝ VẪN GIỮ NGUYÊN, TUYỆT ĐỐI KHÔNG THAM LAM KÉO DÍNH MỆNH ĐỀ BỔ NGHĨA SAU DẤU PHẨY VÀ TỪ RÌA THỪA)!"*

---

## I. NGUYÊN TẮC VÀNG VỀ ASPECT (TARGET ENTITY — LOCATION-ANCHORED)

Aspect là **Thực thể mục tiêu** (địa điểm, tuyến đường, công trình hạ tầng thoát nước hoặc thủy văn) mà câu văn hướng tới để mô tả tình trạng ngập hoặc đánh giá khả năng thoát nước. Khi bóc tách Aspect, bắt buộc tuân thủ 5 điều sau:

### 1. Bóc tách tinh gọn – Cắt sạch từ rác ở đầu và đuôi
* **Sai lầm thường gặp**: Cắt dính cả trạng từ, liên từ hoặc vị từ vào tên đường.
* **Quy chuẩn sửa đổi**:
  - ❌ `Trần Xuân Soạn thường xuyên xảy ra tình trạng` → **`Trần Xuân Soạn`**
  - ❌ `51 vào để xử lý điểm` → **`quốc lộ 51`**
  - ❌ `D5 thường xuyên diễn ra tình trạng` → **`đường D5`**
  - ❌ `Thị Nghè 2 nha` → **`Thị Nghè 2`**

### 2. Tách riêng các tuyến đường bị ghép (Compound Aspects)
* Khi tác giả liệt kê nhiều con đường trong một cụm câu, **phải tách thành các bộ triplet độc lập**:
  - ❌ Gộp chung: `Lã Xuân Oai và Nguyễn Duy Trinh`
  - ✅ Tách riêng:
    - Triplet 1: Aspect = **`Lã Xuân Oai`**
    - Triplet 2: Aspect = **`Nguyễn Duy Trinh`**

### 3. Bảo toàn tiền tố nhận diện hạ tầng và địa vật trọng điểm
* Khi câu văn nhấn mạnh công trình, chợ, cầu, ngã tư hoặc dự án, phải lấy đủ tiền tố định danh để mô hình học đúng kiểu thực thể:
  - ✅ **`cầu Bình Triệu`** (không cắt trơ trọi `Bình Triệu`)
  - ✅ **`cầu Ba Son`** (không cắt cụt `Ba Son`)
  - ✅ **`chợ Thủ Đức`** (không nhầm với địa danh phường)
  - ✅ **`dự án nạo vét các tuyến rạch thoát nước`**
  - ✅ **`Dự án Giải quyết ngập do triều giai đoạn 1`** (không cắt cụt `Dự án Giải quyết`)

### 4. Bóc tách không gian đa cấp độ (Multi-Level Spatial Grounding)
* Nếu câu có cả tên đường và tên phường/xã, phải tạo các triplet tương ứng để phục vụ bản đồ GIS:
  - Ví dụ: *"Tại đường Hồ Học Lãm (phường An Lạc)... ngập sâu"*
    - Triplet 1: Aspect = **`Hồ Học Lãm`** (`LOCATION_STREET`)
    - Triplet 2: Aspect = **`An Lạc`** (`LOCATION_ADMIN`)

### 5. Tuyệt đối không gán Aspect rác / Phi thực thể & Xử lý câu rỗng `[]`
* ❌ CẤM gán các từ như: `ùn tắc`, `nước dâng`, `trời mưa`, `tình trạng` làm Aspect.
* Nếu câu **không liên quan ngập lụt tại TP.HCM** (quảng cáo, ngập ở tỉnh khác như Hà Nội/Đà Nẵng, spam/meme không có trạng thái ngập) → bắt buộc gán rỗng **`[]`**.
* Nếu câu mô tả hiện tượng ngập chung toàn TP.HCM mà không nhắc tên đường cụ thể:
  - Nếu trong câu có chữ `TPHCM` / `TP HCM` / `Sài Gòn` → Aspect là **`TPHCM`** / **`TP HCM`** / **`Sài Gòn`** (`grounding_provenance: "SPAN_MATCHED"`).
  - Nếu câu trích ra từ bài báo nói về TP.HCM nhưng câu đó không có tên địa danh → Kích hoạt kế thừa toàn bài: Aspect là **`TP. Hồ Chí Minh`** (`grounding_provenance: "DOC_FALLBACK"`).

---

## II. NGUYÊN TẮC VÀNG VỀ OPINION v2.1 (ANTI-GREEDY CORE OPINION & CONTROLLED SPLITTING)

Opinion là **cụm vị từ / tính từ / mệnh đề lõi trọn vẹn một ý chính**, biểu đạt đầy đủ tính chất, mức độ ngập lụt, tác động thực tế hoặc trạng thái phục hồi — **KHÔNG cắt cụt mất cường độ, và KHÔNG tham lam kéo lấn sang ý bổ nghĩa/mệnh đề phụ phía sau dấu phẩy**.

### 1. Nguyên tắc Độ dài Theo Ngữ nghĩa (Semantic-Clause-First — KHÔNG Cắt Cứng Theo Số Token)
* **KHÔNG áp trần cứng số token (không cấm Opinion `8–10` token nếu đó là 1 ý chính liền mạch tự nhiên!).**
  - ✅ **Hợp lệ dù `8–10` token (1 ý chính trọn vẹn, không dấu phẩy, không thừa):**
    - `ngập sâu hơn nửa bánh xe máy` (`7` tok)
    - `chưa đáp ứng khả năng tiêu thoát nước` (`8` tok)
    - `phải bì bõm lội nước dẫn xe qua` (`8` tok)
    - `giải quyết căn cơ tình trạng ngập do triều` (`9` tok)
* **HAI LỖI BỊ CẤM TUYỆT ĐỐI:**
  1. ❌ **Quá cộc lốc (Mất cường độ):** Cắt trơ trọi chữ `ngập` khi câu có định lượng rõ ràng (`ngập gần cả mét`, `ngập sâu lút bánh xe`, `ngập hơn nửa bánh xe`).
  2. ❌ **Tham lam đa mệnh đề (Greedy Comma-Stitching):** Kéo một Opinion dài lê thê **vắt qua dấu phẩy `,` / `;`** để ôm trọn cả mệnh đề bổ nghĩa phụ, nguyên nhân phụ, hoặc lời than vãn phía sau (ví dụ ❌ `ngập sâu 0,5m , hàng loạt xe chết máy , người dân khổ sở lội nước về nhà`).
* **Cờ kiểm tra mềm cho Agent & Chuyên gia (`Anti-Greedy Review Flag`):**
  - Bất cứ khi nào Opinion **chứa dấu `,` / `;`** HOẶC dài **`≥ 10` token**, Agent và Chuyên gia **bắt buộc tự hỏi**: *"Span này có đang tham lam ôm 2 mệnh đề hoặc dính phần bổ nghĩa/giải thích phụ không?"*
  - Nếu **CÓ** → Cắt bỏ phần bổ nghĩa thừa hoặc tách thành 2 triplet theo Mục II.3.
  - Nếu **KHÔNG** (đích thực là 1 cụm vị từ liền mạch bất khả phân) → **Giữ nguyên hợp lệ**.

### 2. Bảng Cắt Tỉa Ranh giới Chuẩn (Deterministic Boundary Trimming cho Người & AI Agent)
Để **2 annotator / AI Agent độc lập cắt ra đúng 1 biên Opinion giống hệt nhau**, áp dụng bảng cắt tỉa rìa trái/phải cố định dưới đây:

| Vị trí rìa | Thành phần BẮT BUỘC CẮT BỎ (Từ rìa thừa) | Thành phần BẮT BUỘC GIỮ LẠI (Lõi ngữ nghĩa) | Ví dụ chuẩn hóa (❌ Tham lam → ✅ Chuẩn v2.1) |
| :--- | :--- | :--- | :--- |
| **Rìa trái (Start)** | • Mốc thời gian (`sáng nay`, `chiều 28/9`, `hiện tại`, `mới đây`)<br>• Chủ ngữ lặp / đại từ (`người dân`, `các phương tiện`, `nhiều người`, `khu vực này`)<br>• Liên từ nguyên nhân–kết quả (`khiến`, `làm`, `do`, `nên`, `nhưng`, `tuy nhiên`)<br>• Cụm vỏ rỗng (`xảy ra tình trạng`, `tình trạng`, `ghi nhận cảnh`, `rơi vào cảnh`)<br>• Trợ từ tình thái rìa trái không mang cường độ (`phải`, `bị`, `được`) khi vị từ phía sau đã trọn nghĩa | • Động từ / tính từ / danh-vị từ lõi (`ngập`, `rút`, `chết máy`, `quá tải`, `cảnh báo`, `khô ráo`)<br>• Phó từ phủ định / mức độ đứng sát trước lõi (`không còn`, `ít`, `chưa`, `vẫn còn`, `rất`, `nguy cơ`)<br>• Danh từ chủ thể gắn chết với trạng thái khi thiếu nó sẽ tối nghĩa (`nước rút nhanh`, `nước tràn vào nhà`, `hàng loạt xe chết máy`) | ❌ `chiều nay khiến xảy ra tình trạng ngập sâu nửa bánh xe` → ✅ **`ngập sâu nửa bánh xe`**<br>❌ `nhiều người dân phải dắt bộ xe chết máy` → ✅ **`dắt bộ xe chết máy`** *(cắt `phải`)*<br>❌ `hiện tại nước vẫn chưa rút` → ✅ **`nước vẫn chưa rút`** |
| **Rìa phải (End)** | • Dấu câu cuối (`,`, `.`, `!`, `?`, `;`, `:`)<br>• Tiểu từ cảm thán/khẩu ngữ dư thừa (`ghê`, `nha`, `nhé`, `luôn á`, `quá trời luôn nè`, `mọi người ơi`)<br>• Vế bổ nghĩa/giải thích/bình luận phía sau dấu phẩy<br>• Hashtag & tên báo (`#vnexpress`, `#tphcm`) | • Định lượng chiều sâu / phạm vi gắn trực tiếp (`0,5m`, `gần cả mét`, `hơn nửa bánh xe máy`, `hàng loạt`, `triệt để`, `nhanh`)<br>• Bổ ngữ đích bắt buộc của hành động (`tràn vào nhà`, `bì bõm lội nước`) | ❌ `ngập sâu 0,5m , nhìn mà thấy ngán ngẩm luôn á !` → ✅ **`ngập sâu 0,5m`**<br>❌ `nước rút nhanh ghê luôn á mọi người ơi` → ✅ **`nước rút nhanh`** *(cắt `ghê luôn á...`)* |

> **Quy ước chốt cứng từ `nước` ở rìa trái Opinion (chống lệch biên 2 annotator):**
> - **CẮT BỎ `nước`** khi đứng ngay trước động từ `ngập` (vì `ngập` đã hàm nghĩa nước): `nước ngập sâu nửa mét` → ✅ **`ngập sâu nửa mét`**.
> - **GIỮ LẠI `nước`** khi thiếu nó vị từ phía sau sẽ tối nghĩa/mất chủ thể thủy văn: ✅ **`nước rút nhanh`**, **`nước tràn vào nhà`**, **`nước vẫn chưa rút`**, **`nước lênh láng`**.

### 3. Quy tắc Xử lý Câu Dài Đa Vế: Chọn Ý Chính vs. Tách Đa Bộ ba Có Kiểm Soát (*Controlled Multi-Triplet Splitting*)

Khi gặp câu dài có nhiều vế ngăn cách bởi `,`, `;`, `khiến`, `làm`, `nhưng`, `tuy nhiên`, Agent và Chuyên gia chạy theo **Cây quyết định 2 nhánh** sau:

#### Nhánh A — CHỌN 1 Ý CHÍNH TRỌNG TÂM (Bỏ phần bổ nghĩa phụ sau dấu phẩy)
Áp dụng khi vế phía sau dấu phẩy chỉ là:
* **Lặp nghĩa / diễn giải bóng bẩy lại cùng một hiện tượng** (*"ngập sâu 0,5m , nước lênh láng khắp mặt đường"*);
* **Chi tiết bối cảnh phụ không tạo trạng thái ngập mới** (*"ngập nặng , khiến ai đi làm về cũng ướt sũng mệt mỏi"*);
* **Cảm thán / nhận xét cá nhân của người đăng** (*"ngập nửa bánh xe , sống ở đây khổ quá trời"*).
* **Thứ tự ưu tiên giữ ý chính:** `(1) Định lượng ngập/thoát nước cụ thể` **>** `(2) Trạng thái ngập/phục hồi lõi` **>** `(3) Tác động giao thông` **>** `(4) Cảm xúc chung`.
* *Ví dụ:* `"Đường Nguyễn Hữu Cảnh ngập sâu gần nửa mét , nước lênh láng khắp mặt đường khiến ai đi qua cũng ngao ngán ."`
  - ❌ Tham lam: `ngập sâu gần nửa mét , nước lênh láng khắp mặt đường khiến ai đi qua cũng ngao ngán`
  - ✅ v2.1 (1 Triplet ý chính, giữ trọn mức độ 6 tok): `("Nguyễn Hữu Cảnh", "ngập sâu gần nửa mét", NEG)`.

#### Nhánh B — TÁCH THÀNH 2–3 TRIPLET ĐỘC LẬP (*Cổng 4-Check Bắt Buộc*)
Chỉ được sinh thêm triplet chia sẻ cùng một Aspect khi thỏa mãn **ĐỒNG THỜI CẢ 4 ĐIỀU KIỆN**:
1. **Độc lập về Trục Thông tin (*Distinct Atomic Facet*):** Mỗi Opinion diễn đạt một trục trạng thái rõ ràng khác nhau trong 4 trục:
   - *Trục 1 — Mức độ ngập vật lý:* `ngập sâu lút bánh xe`, `ngập gần nửa mét`, `nước tràn vào nhà`
   - *Trục 2 — Hậu quả giao thông / sinh hoạt trực tiếp:* `hàng loạt xe chết máy`, `giao thông ùn tắc nghiêm trọng`, `dắt bộ cả cây số`
   - *Trục 3 — Phục hồi / Hiệu quả thoát nước:* `nước rút nhanh`, `đường đã khô ráo`, `chống ngập triệt để`
   - *Trục 4 — Cảnh báo / Quan trắc kỹ thuật:* `nguy cơ ngập mức cao`, `vượt mức báo động 3`
2. **Không chồng lấn & Không vắt qua dấu phẩy (*Non-Overlapping & Comma-Free*):** Các Opinion sau khi tách tách biệt hoàn toàn về chỉ số token và không có span nào chứa dấu `,`/`;`.
3. **Gắn trực tiếp vào cùng Aspect (*Direct Aspect Grounding*):** Mọi Opinion tách ra đều mô tả trực tiếp trạng thái/tác động tại **chính Aspect đó**.
4. **Không trùng lặp ngữ nghĩa & Giới hạn hợp lý (`≤ 3` Opinion/Aspect):** Tuyệt đối không tách `ngập` và `ngập sâu` thành 2 triplet; mỗi cặp `(Câu, Aspect)` chỉ giữ tối đa `3` Opinion (đa số là `1–2`).

> **Trường hợp BẮT BUỘC TÁCH — Đối lập cực tính trong cùng câu (`NEG` + `POS` hoặc `NEU` + `POS`):**  
> Nếu cùng một tuyến đường có 2 trạng thái trái ngược (ví dụ: *"Đường Huỳnh Tấn Phát chiều qua **ngập hơn nửa bánh xe** (`NEG`) nhưng sáng nay **nước đã rút sạch** (`POS`)"*), **BẮT BUỘC tách thành 2 triplet độc lập** để không làm mất nhãn `POS` hiếm.

### 4. Bảng Đối Chiếu Trực Quan Cho Chuyên Gia & AI Agent (Tham lam v1.0 vs. Chuẩn v2.1)

| Câu mẫu thực tế | ❌ Cách gán tham lam cũ (Gây rối model) | ✅ Cách gán chuẩn v2.1 (Trọn ý chính / Tách hợp lý) | Giải thích ngắn cho Agent |
| :--- | :--- | :--- | :--- |
| `Đường Mã Lò ngập sâu 0,5m , hàng loạt xe chết máy , giao thông ùn tắc kéo dài .` | 1 triplet dài 14 tok dính 2 dấu phẩy | Tách 2–3 triplet nguyên tử:<br>• `("Mã Lò", "ngập sâu 0,5m", NEG)`<br>• `("Mã Lò", "hàng loạt xe chết máy", NEG)`<br>• `("Mã Lò", "giao thông ùn tắc kéo dài", NEG)` | 3 trục/hậu quả độc lập tách qua dấu phẩy → Đạt Cổng 4-Check |
| `Đường Trần Xuân Soạn ngập sâu hơn nửa bánh xe máy , nhìn mà ngán ngẩm luôn á !` | `ngập sâu hơn nửa bánh xe máy , nhìn mà ngán ngẩm luôn á` | 1 triplet ý chính (7 tok):<br>• `("Trần Xuân Soạn", "ngập sâu hơn nửa bánh xe máy", NEG)` | Giữ trọn định lượng dài hợp lý; cắt bỏ vế cảm thán sau dấu `,` |
| `Hệ thống cống khu vực Thảo Điền chưa đáp ứng khả năng tiêu thoát nước khi mưa lớn .` | `chưa đáp ứng khả năng tiêu thoát nước khi mưa lớn` | 1 triplet ý chính (8 tok):<br>• `("Hệ thống cống", "chưa đáp ứng khả năng tiêu thoát nước", NEG)` | 8 token nhưng là 1 cụm vị từ liền mạch trọn nghĩa → **GIỮ NGUYÊN** |
| `Tại đường Nguyễn Văn Quá , sau khi nâng đường thì tình trạng ngập giảm hẳn so với trước .` | `sau khi nâng đường thì tình trạng ngập giảm hẳn so với trước` | 1 triplet ý chính (3 tok):<br>• `("Nguyễn Văn Quá", "ngập giảm hẳn", POS)` | Cắt vế nguyên nhân `sau khi nâng đường thì`, vỏ rỗng `tình trạng` & đuôi `so với trước` |
| `Triều cường trên sông Sài Gòn tiếp tục ở mức cao , có thể vượt mức báo động 3 .` | 1 triplet dài 12 tok dính dấu `,` | Tách 2 triplet kỹ thuật (`NEU`):<br>• `("sông Sài Gòn", "tiếp tục ở mức cao", NEU)`<br>• `("sông Sài Gòn", "có thể vượt mức báo động 3", NEU)` | 2 mệnh đề định lượng kỹ thuật độc lập ngăn cách bởi dấu `,` |

### 5. Gán đúng vị từ cho từng đối tượng chủ thể
* **Đối với cống rãnh, hệ thống thoát nước (`INFRASTRUCTURE_DRAINAGE`):**
  - Vị từ phải là: `quá tải`, `chưa đáp ứng khả năng tiêu thoát nước`, `tê liệt`, `hoạt động hiệu quả`, `chống ngập triệt để` (không gán `"ngập úng"` cho cống).
* **Đối với dòng nước / thủy văn (`HYDROLOGY`):**
  - `dâng cao`, `cuồn cuộn như lũ`, `vẫn chưa rút`, `rút rất chậm`, `vượt mức báo động 3`.

### 6. Cấm tuyệt đối gán Opinion là cụm danh từ chỉ vị trí như `"đoạn ngập"`
* ❌ **Sai lầm nghiêm trọng:** Gán `opinion: "đoạn ngập"`. `"Đoạn ngập"` là cụm danh từ chỉ phân đoạn không gian (*"xe di chuyển qua đoạn ngập"*), không phải vị từ mô tả trạng thái.
* ✅ **Quy chuẩn chính xác:**
  - Trong câu: *"Các phương tiện di chuyển qua đoạn ngập trên đường Trần Xuân Soạn"* → Aspect = `đường Trần Xuân Soạn`, Opinion = **`ngập`** (hoặc `di chuyển khó khăn` nếu câu có từ miêu tả sự khó khăn), tuyệt đối không để `"đoạn ngập"`.
  - Trong câu: *"nghiêng xe tháo nước khi đi qua đoạn ngập"* → Opinion = **`nghiêng xe tháo nước`**.

---

## III. NGUYÊN TẮC VÀNG VỀ POLARITY (SẮC THÁI CẢM XÚC & NGỮ CẢNH)

Không được thấy chữ `"ngập"` là vội vàng đánh nhãn `NEG`! Phải đọc hiểu trọn vẹn mục đích phát ngôn của câu văn:

| Nhãn Polarity | Ngữ cảnh ứng dụng | Ví dụ thực tế chuẩn v2.1 (trọn ý chính, không tham lam) |
| :---: | :--- | :--- |
| **`POS`**<br>*(Tích cực)* | 1. **Dự án, giải pháp chống ngập**: Dự án, công trình đầu tư, khơi thông kênh rạch, giải quyết dứt điểm ngập.<br>2. **Ý khen ngợi & Đánh giá tích cực**: Nước rút nhanh, thoát nước tốt, không còn ngập như trước.<br>3. **Trạng thái phục hồi**: Nước bắt đầu rút, hết ngập, đường xá khô ráo trở lại. | • `nước rút nhanh` / `nước rút lẹ`<br>• `thoát nước tốt` / `không còn ngập như trước`<br>• `giảm ngập rõ rệt` / `hạn chế ngập lụt`<br>• `chống ngập triệt để`<br>• `giải quyết căn cơ tình trạng ngập`<br>• `nước bắt đầu rút` / `đã khô ráo trở lại` |
| **`NEU`**<br>*(Trung tính)* | 1. **Dự báo khí tượng & Khuyến cáo**: Tin thời tiết cảnh báo đề phòng ngập, đỉnh triều mức cao.<br>2. **Đánh giá quy chuẩn**: Nguy cơ ngập mức độ vừa/nhẹ theo kỹ thuật.<br>3. **Hoạt động theo dõi / Kế hoạch**: Quan trắc điểm ngập, đề xuất phương án xử lý.<br>4. **Câu hỏi thắc mắc / Hỏi đường**: Người dân hỏi đường có ngập không. | • `đề phòng ngập úng`<br>• `cảnh báo nguy cơ ngập lụt`<br>• `có thể vượt mức báo động 3`<br>• `nguy cơ ngập ở mức vừa`<br>• `tiếp tục theo dõi điểm ngập`<br>• `có ngập không` |
| **`NEG`**<br>*(Tiêu cực)* | 1. **Hiện trường ngập úng thực tế**: Gây ngập đường, ngập nhà cửa, đồ đạc hư hỏng.<br>2. **Hậu quả giao thông**: Xe chết máy, người dân phải dắt bộ, bì bõm lội nước.<br>3. **Ách tắc & Quá tải**: Ùn tắc, hỗn loạn, hệ thống cống quá tải. | • `ngập sâu hơn nửa bánh xe máy`<br>• `nước tràn vào nhà`<br>• `hàng loạt xe chết máy`<br>• `bì bõm lội nước dắt xe`<br>• `giao thông ùn tắc nghiêm trọng`<br>• `chưa đáp ứng khả năng tiêu thoát nước` |

---

## IV. NGUYÊN TẮC VỀ ASPECT CATEGORY (PHÂN LOẠI THỰC THỂ)

* **`LOCATION_STREET`**: Tên đường, tuyến hẻm, cây cầu, ngã tư, hầm chui (`Lê Lai`, `Mã Lò`, `cầu Ba Son`, `cầu Bình Triệu`, `hầm chui Nguyễn Văn Linh`).
* **`LOCATION_ADMIN`**: Cấp Tỉnh/Thành phố (`TPHCM`, `TP. Hồ Chí Minh`, `Sài Gòn`) và cấp Phường/Xã theo Nghị quyết 1685 (`An Lạc`, `Bình Trị Đông`, `Thủ Đức`).  
  ⚠️ *Cấm kỵ*: Tuyệt đối không để `TPHCM` mang nhãn `LOCATION_STREET`!
* **`HYDROLOGY`**: Sông ngòi, kênh rạch, dòng nước (`sông Sài Gòn`, `rạch Thủ Đức`, `triều cường`, `đỉnh triều`).
* **`INFRASTRUCTURE_DRAINAGE`**: Cống thoát nước, trạm bơm, dự án nạo vét, hệ thống thoát nước đô thị (`hệ thống thoát nước`, `trạm bơm`, `Dự án chống ngập`).

---

## V. BẢNG MẪU ĐỐI SOÁT THỰC CHIẾN CHUẨN v2.1 (CASE STUDIES)

```json
// Mẫu 1: Ý khen ngợi / Nước rút nhanh (POS) — Tách 2 trạng thái độc lập ngăn cách bởi dấu phẩy
{
  "sentence": "Cơn mưa lớn vừa dứt thì nước rút nhanh ghê , đường Huỳnh Tấn Phát ráo hoảnh .",
  "aste_triplets": [
    {"aspect": "Huỳnh Tấn Phát", "opinion": "nước rút nhanh", "polarity": "POS", "aspect_category": "LOCATION_STREET"},
    {"aspect": "Huỳnh Tấn Phát", "opinion": "ráo hoảnh", "polarity": "POS", "aspect_category": "LOCATION_STREET"}
  ]
}

// Mẫu 2: Đánh giá nguy cơ theo dõi (NEU) — Tách riêng từng đường (Compound Aspect)
{
  "sentence": "Các tuyến Bình Quới , Lã Xuân Oai cũng được đánh giá có nguy cơ ngập ở mức vừa .",
  "aste_triplets": [
    {"aspect": "Bình Quới", "opinion": "nguy cơ ngập ở mức vừa", "polarity": "NEU", "aspect_category": "LOCATION_STREET"},
    {"aspect": "Lã Xuân Oai", "opinion": "nguy cơ ngập ở mức vừa", "polarity": "NEU", "aspect_category": "LOCATION_STREET"}
  ]
}

// Mẫu 3: Opinion dài hợp nghĩa (8 tok, liền mạch không dấu phẩy) — GIỮ NGUYÊN
{
  "sentence": "Hệ thống thoát nước tại chợ Thủ Đức chưa đáp ứng khả năng tiêu thoát nước khi mưa lớn .",
  "aste_triplets": [
    {"aspect": "Hệ thống thoát nước", "opinion": "chưa đáp ứng khả năng tiêu thoát nước", "polarity": "NEG", "aspect_category": "INFRASTRUCTURE_DRAINAGE"},
    {"aspect": "chợ Thủ Đức", "opinion": "chưa đáp ứng khả năng tiêu thoát nước", "polarity": "NEG", "aspect_category": "LOCATION_STREET"}
  ]
}

// Mẫu 4: Câu dài đa tác động — Tách 2 Triplet nguyên tử theo Cổng 4-Check (Mức độ + Hậu quả)
{
  "sentence": "Đường Mã Lò ( phường Bình Trị Đông ) nước ngập sâu lút bánh xe khiến hàng loạt xe chết máy .",
  "aste_triplets": [
    {"aspect": "Mã Lò", "opinion": "ngập sâu lút bánh xe", "polarity": "NEG", "aspect_category": "LOCATION_STREET"},
    {"aspect": "Mã Lò", "opinion": "hàng loạt xe chết máy", "polarity": "NEG", "aspect_category": "LOCATION_STREET"},
    {"aspect": "Bình Trị Đông", "opinion": "ngập sâu lút bánh xe", "polarity": "NEG", "aspect_category": "LOCATION_ADMIN"}
  ]
}

// Mẫu 5: Đối lập cực tính trong cùng câu (NEG + POS) — BẮT BUỘC tách 2 Triplet
{
  "sentence": "Đường Nguyễn Văn Quá chiều qua ngập hơn nửa bánh xe nhưng sáng nay nước đã rút hết .",
  "aste_triplets": [
    {"aspect": "Nguyễn Văn Quá", "opinion": "ngập hơn nửa bánh xe", "polarity": "NEG", "aspect_category": "LOCATION_STREET"},
    {"aspect": "Nguyễn Văn Quá", "opinion": "nước đã rút hết", "polarity": "POS", "aspect_category": "LOCATION_STREET"}
  ]
}

// Mẫu 6: Câu hỏi thăm tình hình (NEU) — Cắt từ rìa thừa đầu/cuối câu
{
  "sentence": "Mọi người cho hỏi hôm nay đường Tô Ngọc Vân có ngập không ạ ?",
  "aste_triplets": [
    {"aspect": "Tô Ngọc Vân", "opinion": "có ngập không", "polarity": "NEU", "aspect_category": "LOCATION_STREET"}
  ]
}

// Mẫu 7: Câu ngoài phạm vi / Quảng cáo / Không ở TP.HCM → Rỗng []
{
  "sentence": "Nhận sửa chữa máy bơm nước tại nhà giá rẻ khu vực Hà Nội , liên hệ ngay !",
  "aste_triplets": []
}
```

---

## VI. CHECKLIST BẮT BUỘC TRƯỚC KHI LƯU RECORD (CHUYÊN GIA & AI AGENT)

1. [ ] **100% Verbatim & Không Hashtag:** Tất cả Aspect (`SPAN_MATCHED`) và Opinion phải là chuỗi con nguyên văn trong câu sạch (không dính `#vnexpress`, `#tphcm`, `#tintuc`).
2. [ ] **Không sót thực thể & Đúng câu rỗng `[]`:** Kiểm tra đủ đường/cầu/phường; nếu ngoài phạm vi ngập TP.HCM bắt buộc trả `[]`.
3. [ ] **Không dính từ rác đầu/đuôi:** Aspect cắt sạch động từ/trạng từ thừa; Opinion đã qua **Bảng cắt tỉa rìa** (bỏ mốc thời gian, liên từ `khiến/làm`, tiểu từ `nha/nhé`, dấu câu).
4. [ ] **Đạt chuẩn Chống Tham lam v2.1 (Anti-Greedy):**
   - Opinion **không vắt qua dấu phẩy `,`/`;`** để ôm thêm mệnh đề bổ nghĩa phụ.
   - Dài `8–10` token vẫn **hợp lệ** nếu là 1 cụm vị từ liền mạch tự nhiên bảo toàn cường độ; tuyệt đối không lấy danh từ `"đoạn ngập"`.
5. [ ] **Đạt Cổng 4-Check nếu tách nhiều Triplet:** Các Opinion cùng Aspect phải độc lập trục thông tin, không chồng lấn, không lặp nghĩa, tối đa `≤ 3` Opinion/Aspect; bắt buộc tách nếu câu có 2 cực tính đối lập (`NEG` + `POS`).
6. [ ] **Đúng ngữ cảnh Polarity & Chỉ số Token 0-based:** Dự án/rút nước/khen → `POS`; dự báo/cảnh báo/hỏi → `NEU`; ngập thực tế/hậu quả → `NEG`. Kiểm tra đúng quy ước chỉ số đóng 0-based ở Mục VII.

---

## VII. QUY CHUẨN ADAPTER CHUYỂN ĐỔI SANG ĐỊNH DẠNG ASTE-V2 (SEMEVAL / EMNLP 2020 INDEX FORMAT)

### 1. Tôn chỉ cốt lõi: Bảo toàn 100% ngữ nghĩa & Phương pháp gán nhãn
* **Nguyên tắc bất biến**: Phương pháp gán nhãn của nhóm **hoàn toàn thống nhất** theo Mục I đến Mục VI trong Cẩm nang này.
* **Vai trò của Adapter**: Adapter chỉ là tầng chuyển đổi hình thức biểu diễn (**Representation Format Adapter**) sang tệp phẳng đánh chỉ số token chuẩn Xu et al. (EMNLP 2020):
  ```text
  tokenized_sentence####[([t_start, ..., t_end], [o_start, ..., o_end], 'POL'), ...]
  ```
* **Quy ước Tokenization & Indexing (Bất biến):**
  - Tách token theo **âm tiết / khoảng trắng (whitespace/syllable-level)**, dấu câu (`,`, `.`, `!`, `?`, `;`, `:`, `(`, `)`) tách thành token riêng (`Punctuation Isolation`).
  - Chỉ số **0-based, đóng hai đầu (inclusive endpoints)**: ví dụ `[10, 11, 12, 13]`.
  - Câu rỗng không có triplet biểu diễn tường minh bằng `####[]`.

### 2. Cơ chế Tiền tố hóa Ngữ cảnh (Context Prefix Injection) cho DOC_FALLBACK
* Đối với các triplet có `grounding_provenance == "DOC_FALLBACK"`, Adapter bổ sung tiền tố ngữ cảnh:
  `Tại TP. Hồ Chí Minh , <câu_gốc>`
* Vị trí của Aspect `TP. Hồ Chí Minh` luôn nằm tại **`[1, 2, 3, 4]`** (token `0` là `"Tại"`, token `5` là `","`).

### 3. Bảng Minh họa Xác định Chỉ số Token Chính xác Tuyệt đối
Xét câu văn ví dụ:
* *Câu gốc*: `"Sáng 11/9, khi nước bắt đầu rút, chị tranh thủ dọn bùn đất."`
* *Aspect*: `TP. Hồ Chí Minh` (`DOC_FALLBACK`) | *Opinion*: `nước bắt đầu rút` | *Polarity*: `POS`

```text
Tại TP. Hồ Chí Minh , Sáng 11/9 , khi nước bắt đầu rút , chị tranh thủ dọn bùn đất .####[([1, 2, 3, 4], [10, 11, 12, 13], 'POS')]
```

⚠️ **Lưu ý kiểm soát chất lượng tự động (Auto-Validator QA):**
1. **Reverse Assertion 100%:** Ghép các token tại `[start, ..., end]` phải trùng khớp nguyên văn từng ký tự với Aspect/Opinion gốc.
2. **Anti-Greedy Soft Guard v2.1:** Script kiểm định chỉ **gắn cờ rà soát (`needs_anti_greedy_review`)** khi Opinion chứa dấu `,`/`;` hoặc dài `≥ 10` token — **KHÔNG xóa hay tự động cắt cụt** các câu Opinion dài hợp nghĩa.

---

## VIII. LỊCH SỬ CẬP NHẬT GUIDELINE & FAQ THEO 4 VÒNG PILOT (`v2.1 → v2.3-final`)

> **Quy tắc cập nhật:** Sau khi cả 2 đã nộp bài, chấm IAA và họp phân xử 100% dòng lệch trong `r{k}_disagreements.csv`, Thuận chủ trì (Hưng duyệt) cập nhật trực tiếp các quy ước vừa thống nhất vào bảng dưới đây **TRƯỚC** khi bắt đầu vòng tiếp theo. Riêng sau `R3`, **ĐÓNG BĂNG `v2.3-final`** và **KHÔNG sửa** trong suốt quá trình chạy `R4` và GĐ `[6]`!

| Phiên bản | Thời điểm áp dụng | Nguồn phân xử | Các quy ước / FAQ bổ sung & Ví dụ chốt cứng | Trạng thái |
| :---: | :--- | :--- | :--- | :---: |
| **`v2.1`** | Trước **`R1`** (`100` câu) | Thiết kế nền sau Stage-0 | Ban hành Anti-Greedy Core Opinion (không ép trần cứng `≤ 7` token, cấm kéo qua dấu `,`/`;`), Bảng cắt tỉa rìa, quy ước chữ `nước` ở rìa trái, và Cổng 4-Check tách đa triplet. | ✅ Đang dùng |
| **`v2.2`** | Sau phân xử **`R1`** → áp dụng cho **`R2`** (`100` câu) | `data/audit/iaa_4rounds/round_1/r1_adjudication_notes.md` | *(Chờ điền sau khi họp phân xử `R1` — ghi rõ Top 3 lỗi lệch biên & cách xử lý thống nhất)* | ⏳ Chờ `R1` |
| **`v2.3`** | Sau phân xử **`R2`** → áp dụng cho **`R3`** (`100` câu) | `data/audit/iaa_4rounds/round_2/r2_adjudication_notes.md` | *(Chờ điền sau khi họp phân xử `R2` — bổ sung các ngoại lệ biên còn lệch)* | ⏳ Chờ `R2` |
| **`v2.3-final`** | Sau phân xử **`R3`** → **ĐÓNG BĂNG** cho **`R4`** (`100` câu) & GĐ **`[6]`** (`1,432` câu) | `data/audit/iaa_4rounds/round_3/r3_adjudication_notes.md` | *(Chờ điền sau khi họp phân xử `R3` — chốt toàn bộ ngoại lệ cuối và khóa cứng luật!)* | ⏳ Chờ `R3` |
