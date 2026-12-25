# CẨM NANG BÍ QUYẾT GÁN NHÃN ASTE CHUYÊN SÂU (EXPERT ANNOTATION MANUAL — v2.2)
> **Dự án:** Nghiên cứu Khoa học — Giám sát Ngập lụt Đô thị TP.HCM bằng Khai phá Tri thức Đa phương thức (`RadiNet` / Multimodal ASTE)  
> **Phiên bản:** **v2.2 (Cập nhật sau phân xử Round 1 — 25/12/2026 | Anti-Greedy Core Opinion, Chuẩn hóa Biên Aspect & Context-First Empty Gate)**  
> **Cơ sở nâng cấp:** Kế thừa 110 mẫu vàng chuyên gia (`v1.0`), chuẩn hóa Anti-Greedy (`v2.1`, *Polish-ASTE* LREC-COLING 2024; *UIT-ViSD4SA* PACLIC 2021) và chuẩn hóa tiếp **`v2.2`** từ biên bản phân xử `33` câu lệch của Pilot Round 1 (`Triplet Strict F1 = 84.29%`, `Empty κ = 0.9357`, `Polarity κ = 0.9668`) nhằm bịt dứt điểm các điểm lệch biên còn lại giữa 2 annotator & AI Agent mà **KHÔNG ép cắt cơ học** hay **lọc oan câu theo từ khóa**.  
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

### 2. Tách riêng các tuyến đường bị ghép & Cụm giao lộ (Compound Aspects — `v2.2`)
* Khi tác giả liệt kê nhiều con đường trong một cụm câu hoặc viết dạng giao lộ `Giao lộ A - B`, **phải tách thành các bộ triplet độc lập** để phục vụ định vị GIS:
  - ❌ Gộp chung: `Lã Xuân Oai và Nguyễn Duy Trinh` hoặc `Giao lộ Tô Ngọc Vân - Linh Đông`
  - ✅ Tách riêng:
    - `Lã Xuân Oai` & `Nguyễn Duy Trinh`
    - `Tô Ngọc Vân` & `Linh Đông` *(chốt từ `R1_043`)*

### 3. Bảo toàn tiền tố hạ tầng thực — CẮT tiền tố hành chính & định ngữ hướng dòng (`v2.2`)
* **GIỮ LẠI tiền tố hạ tầng / địa vật trọng điểm** để mô hình phân biệt đúng kiểu thực thể:
  - ✅ **`cầu Bình Triệu`** (không cắt trơ trọi `Bình Triệu`)
  - ✅ **`cầu Ba Son`** (không cắt cụt `Ba Son`)
  - ✅ **`chợ Thủ Đức`** (không nhầm với địa danh phường)
  - ✅ **`nắp cống`**, **`hệ thống cống thoát nước`**, **`hầm chui HC1 - 02`**, **`quốc lộ 1K`**, **`Tỉnh lộ 43`**
  - ✅ **`dự án nạo vét các tuyến rạch thoát nước`**
  - ✅ **`Dự án Giải quyết ngập do triều giai đoạn 1`** (không cắt cụt `Dự án Giải quyết`)
* **CẮT BỎ tiền tố hành chính & định ngữ hướng dòng** trước tên địa danh / sông (`v2.2`, chốt từ `R1_045, 075, 085, 095`):
  - ❌ `thành phố Thủ Đức` / `TP Thủ Đức` / `Thành phố Thủ Đức` → ✅ **`Thủ Đức`**
  - ❌ `phường Phú Thuận` / `xã Nhà Bè` → ✅ **`Phú Thuận`** / **`Nhà Bè`**
  - ❌ `hạ lưu sông Sài Gòn` / `thượng lưu sông Sài Gòn` → ✅ **`sông Sài Gòn`**

### 4. Bóc tách không gian đa cấp độ & Quy tắc Địa danh trong ngoặc `( phường X )` (`v2.2`)
* Nếu câu có cả tên đường và tên phường/xã/khu vực (theo Nghị quyết 1685), tạo triplet cho cả 2 cấp độ nhưng **áp dụng chặt quy tắc phân tầng (khớp Mẫu 4, chốt từ `R1_041, 065, 083, 099`)**:
  - **Tuyến đường cụ thể (`LOCATION_STREET`):** Nhận **đủ các trục thông tin** xảy ra trực tiếp trên tuyến đường (mức ngập + hậu quả giao thông + phục hồi).
  - **Phường / Xã / TP nằm trong ngoặc đơn `( phường Phú Thuận )`, `( phường An Hội Đông )`, `( TP Thủ Đức )` (`LOCATION_ADMIN`):** **CHỈ nhận trục ngập / rút nước vật lý chính** (ví dụ: `ngập lênh láng`, `bắt đầu rút dần`, `ngập sâu gần nửa mét`) — **KHÔNG nhân bản thêm trục giao thông phụ** (`di chuyển khó khăn`, `xe chết máy`, `giao thông bị chia cắt`) đã gán cho tuyến đường.
  - **Không gán đơn vị quận cũ đã giải thể** (`quận 7`, `Q. Gò Vấp cũ`) khi câu đã có tên đường hoặc phường mới cụ thể (chốt từ `R1_047, 065`).
  - **Ưu tiên địa bàn cụ thể thay vì fallback `TP. Hồ Chí Minh`:** Theo NQ 1685, `Bình Dương` (Dĩ An, Thuận An...) và `Bà Rịa - Vũng Tàu` cũ là địa bàn hợp lệ của TP.HCM mới; nếu câu có tiền tố fallback `Tại TP. Hồ Chí Minh , ( Bình Dương cũ ) ...` → chọn **`Bình Dương`** thay vì `TP. Hồ Chí Minh` (chốt từ `R1_034`).

### 5. Tuyệt đối không gán Aspect rác & Cổng lọc câu rỗng `[]` theo Ngữ nghĩa – Ngữ cảnh (`v2.2` — Context-First Empty Gate)
* ❌ CẤM gán các từ như: `ùn tắc`, `nước dâng`, `trời mưa`, `tình trạng` làm Aspect.
* ⚠️ **NGUYÊN TẮC BẮT BUỘC KHI QUYẾT ĐỊNH CÂU RỖNG `[]` (DÀNH CHO CHUYÊN GIA & AI AGENT):**
  - **TUYỆT ĐỐI CẤM lọc cứng / quét máy móc bằng danh sách từ khóa cố định** (như chỉ tìm đúng 4 từ `ngập / nước / triều / cống` rồi vội gán `[]` khi không thấy!). Agent **BẮT BUỘC phải đọc trọn vẹn cả câu và hiểu đúng ngữ cảnh thực tế** trước khi kết luận `[]` để tránh lọc oan những câu mang thông tin ngập/thoát nước giá trị.
  - **CHỈ gán `[]`** khi sau khi đọc hết câu, **cả nghĩa đen lẫn ngữ cảnh** hoàn toàn thuộc 1 trong 3 nhóm sau:
    1. **Thời tiết / giao thông chung chung KHÔNG hề có tín hiệu úng ngập, thoát nước hay hệ quả của nước ngập:**  
       - Ví dụ chuẩn `R1_040`: *"Tại TP. Hồ Chí Minh , Lượng phương tiện đông vào giờ tan tầm , cộng với thời tiết bất lợi khiến việc di chuyển của người dân hết sức vất vả ."* → **`[]`** *(chỉ nói kẹt xe giờ tan tầm + thời tiết bất lợi chung chung, có thể là mưa gió/lạnh bình thường, không có tín hiệu úng ngập hay thoát nước)*.
    2. **Quảng cáo, mua bán, bảo hành dịch vụ, spam / meme không mô tả hiện trạng ngập/thoát nước:**  
       - Ví dụ: *"bảo hành công trình thi công cầu cống , lắp đặt ống nước từ 4 - 6 năm"*, *"Có Nên Mua Xe Ngập Dù Giá RẺ ... Hotline..."* → **`[]`**.
    3. **Sự việc diễn ra hoàn toàn ngoài địa bàn TP.HCM mới** (vd: ngập ở Hà Nội, Hà Đông, Đà Nẵng, Vĩnh Long... không liên quan TP.HCM) → **`[]`**.
  - ✅ **CÁC TRƯỜNG HỢP GIÁ TRỊ — KHÔNG ĐƯỢC LỌC OAN SANG `[]` (dù câu KHÔNG xuất hiện đúng chữ `ngập / nước / triều / cống`):**
    1. **Mô tả trực quan / ẩn dụ úng ngập rõ ngữ cảnh:** *"Đường Huỳnh Tấn Phát **biến thành sông**"*, *"hẻm **lênh láng**, bà con **lội bì bõm** dắt bộ"*, *"khu dân cư **chìm nghỉm** sau cơn mưa lớn"* → **VẪN GÁN NHÃN (`NEG`)**.
    2. **Trạng thái phục hồi / thoát úng sau mưa ngập:** *"Đường Trần Xuân Soạn đã **rút sạch**, **khô ráo trở lại**"*, *"hầm chui đã **thông thoáng trở lại** sau trận mưa chiều qua"* → **VẪN GÁN NHÃN (`POS`)**.
    3. **Hành động & hạ tầng tiêu thoát / phòng chống úng ngập:** *"**khai thông các hố ga** đường Bình Chiểu"*, *"**vận hành máy bơm công suất lớn** cứu khu Thảo Điền"*, *"**nạo vét kênh rạch** giúp giảm úng"* → **VẪN GÁN NHÃN (`POS` / `NEU` / `NEG` tùy ngữ cảnh)**.
* **Quy tắc lấy địa danh toàn thành phố:**
  - Nếu câu mô tả hiện tượng ngập chung toàn TP.HCM mà không nhắc tên đường/địa bàn con cụ thể và trong câu có chữ `TPHCM` / `TP HCM` / `Sài Gòn` → Aspect là **`TPHCM`** / **`TP HCM`** / **`Sài Gòn`** (`grounding_provenance: "SPAN_MATCHED"`).
  - Nếu câu có tiền tố kế thừa toàn bài `Tại TP. Hồ Chí Minh , ...` và không có địa bàn con hợp lệ nào khác → Aspect là **`TP. Hồ Chí Minh`** (`[1, 2, 3, 4]`, `grounding_provenance: "DOC_FALLBACK"`).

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
| **Rìa trái (Start)** | • Mốc thời gian (`sáng nay`, `chiều 28/9`, `hiện tại`, `mới đây`)<br>• Chủ ngữ lặp / đại từ (`người dân`, `các phương tiện`, `nhiều người`, `khu vực này`)<br>• Liên từ nguyên nhân–kết quả (`khiến`, `làm`, `do`, `nên`, `nhưng`, `tuy nhiên`)<br>• Cụm vỏ rỗng (`xảy ra tình trạng`, `tình trạng`, `ghi nhận cảnh`, `rơi vào cảnh`)<br>• Trợ từ / động từ đệm rìa trái không mang cường độ (`phải`, `bị`, `được`, **`có`** trước `nguy cơ`, **`giúp`** trước `giảm thiểu` — `v2.2`)<br>• Tác nhân thời tiết đứng đầu cụm cảnh báo (`MƯA LỚN` trước `CÓ THỂ KẾT HỢP TRIỀU CƯỜNG GÂY NGẬP` — `v2.2`) | • Động từ / tính từ / danh-vị từ lõi (`ngập`, `rút`, `chết máy`, `quá tải`, `cảnh báo`, `khô ráo`)<br>• Phó từ phủ định / mức độ đứng sát trước lõi (`không còn`, `ít`, `chưa`, `vẫn còn`, `rất`, `nguy cơ`)<br>• Danh từ chủ thể gắn chết với trạng thái khi thiếu nó sẽ tối nghĩa (`nước rút nhanh`, `nước tràn vào nhà`, `hàng loạt xe chết máy`) | ❌ `chiều nay khiến xảy ra tình trạng ngập sâu nửa bánh xe` → ✅ **`ngập sâu nửa bánh xe`**<br>❌ `có nguy cơ ngập` / `giúp giảm thiểu ngập` → ✅ **`nguy cơ ngập`** / **`giảm thiểu ngập`** (`R1_019, 059, 070`)<br>❌ `MƯA LỚN CÓ THỂ KẾT HỢP TRIỀU CƯỜNG GÂY NGẬP` → ✅ **`CÓ THỂ KẾT HỢP TRIỀU CƯỜNG GÂY NGẬP`** (`R1_073`) |
| **Rìa phải (End)** | • Dấu câu cuối (`,`, `.`, `!`, `?`, `;`, `:`)<br>• Tiểu từ cảm thán/khẩu ngữ dư thừa (`ghê`, `nha`, `nhé`, `luôn á`, `quá trời luôn nè`, `mọi người ơi`)<br>• **Mốc thời gian ở cuối cụm** (`giờ tan làm`, `sau giờ làm` — `v2.2`)<br>• **Hình ảnh ví von kéo dài ở đuôi** sau lõi hành động đã trọn nghĩa (`vượt qua biển nước` sau `hì hục đẩy xe chết máy` — `v2.2`)<br>• Vế bổ nghĩa/giải thích/bình luận phía sau dấu phẩy<br>• Hashtag & tên báo (`#vnexpress`, `#tphcm`) | • Định lượng chiều sâu / phạm vi gắn trực tiếp (`0,5m`, `gần cả mét`, `hơn nửa bánh xe máy`, `hàng loạt`, `triệt để`, `nhanh`)<br>• Bổ ngữ đích bắt buộc của hành động (`tràn vào nhà`, `bì bõm lội nước`) | ❌ `lội nước giờ tan làm` → ✅ **`lội nước`** (`R1_100`)<br>❌ `hì hục đẩy xe chết máy vượt qua biển nước` → ✅ **`hì hục đẩy xe chết máy`** (`R1_097`)<br>❌ `nước rút nhanh ghê luôn á mọi người ơi` → ✅ **`nước rút nhanh`** |

> **Quy ước chốt cứng bổ sung từ `v2.2` (chống lệch biên 2 annotator):**
> - **Chữ `nước` ở rìa trái:** **CẮT BỎ `nước`** trước động từ `ngập` (`nước ngập sâu nửa mét` → ✅ **`ngập sâu nửa mét`**); **GIỮ LẠI `nước`** khi thiếu sẽ tối nghĩa (✅ **`nước rút nhanh`**, **`nước tràn vào nhà`**, **`nước vẫn chưa rút`**, **`nước lênh láng`**).
> - **Liệt kê nhiều chủ thể bị ngắt bởi dấu phẩy trước vị từ** (vd: `"có ít nhất 2 xe buýt , 2 ô tô con chết máy"` — `R1_068`): **KHÔNG** cắt lệch lấy nửa sau (`2 ô tô con chết máy`, vì bỏ sót `2 xe buýt`), mà lấy gọn vị từ lõi bao quát (**`chết máy`**).
> - **Câu khuyến cáo 2 vế cùng trục `NEU` ngăn cách bởi `;`** (vd: `"chủ động theo dõi thông tin dự báo ... ; đồng thời chủ động các biện pháp phòng ngừa ..."` — `R1_081`): ưu tiên chọn **mệnh đề khuyến cáo chính đầu tiên trước dấu `;`** (`chủ động theo dõi thông tin dự báo`).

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
>
> **Danh mục Tiết chế Tách Triplet Phụ (chốt cứng ở `v2.2` từ `13` ca lệch Round 1):**
> - ❌ **KHÔNG tách lẻ làm triplet phụ:**
>   1. *Bổ ngữ thời lượng / so sánh đứng riêng bị mơ hồ:* `kéo dài nhiều ngày`, `kéo dài hơn`, `nặng hơn nhiều` (`R1_006, 033, 046`).
>   2. *Thông số đỉnh triều dính dấu phẩy thập phân* (`đạt đỉnh xấp xỉ 1 , 8m`) khi câu đã có lõi cảnh báo ngập (`Nguy cơ ngập úng đô thị diện rộng`, `R1_002`).
>   3. *Nguyên nhân khí tượng thuần túy* (`triều cường dâng cao`) gắn làm Opinion của địa bàn khi đã có `nguy cơ ngập` (`R1_019`).
>   4. *Ẩn dụ báo chí chung chung trong ngoặc kép* (`" thất thủ "`) khi câu đã có hậu quả thực tế (`R1_022`).
>   5. *Chi tiết sinh hoạt / giao thông nhẹ rời ngữ cảnh* (`ngủ trên võng`, `hơi đông xe` — `R1_009, 024`).
>   6. *Cụm cuối câu bị cắt cụt do lỗi dữ liệu crawl* (`khó khăn h` — `R1_043`).
> - ✅ **ĐƯỢC TÁCH hợp lệ:**
>   1. *Thực thể hạ tầng riêng bị sự cố* (`nắp cống | bung | NEG` bên cạnh `chợ Thủ Đức` — `R1_062`).
>   2. *Hậu quả sinh hoạt nghiêm trọng tự đứng vững thuộc Trục 2* (`sơ tán 113 người` — `R1_035`).
>   3. *Các mục tiêu chống ngập định lượng độc lập đều mang cực tính `POS`* (`giải quyết triệt để các điểm ngập đô thị` + `giảm 50 % thiệt hại do ngập lụt` — `R1_052`).
>   4. *Câu hỏi thăm tình hình `NEU` độc lập ở đầu bài* (`Tphcm | khu vực nào ko ngập | NEU` — `R1_091`).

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
| **`NEU`**<br>*(Trung tính)* | 1. **Dự báo khí tượng & Khuyến cáo**: Tin thời tiết cảnh báo đề phòng ngập, đỉnh triều mức cao.<br>2. **Đánh giá quy chuẩn**: Nguy cơ ngập mức độ vừa/nhẹ theo kỹ thuật.<br>3. **Hoạt động theo dõi / Kế hoạch**: Quan trắc điểm ngập, đề xuất phương án xử lý.<br>4. **Câu hỏi thắc mắc / Hỏi đường**: Người dân hỏi đường có ngập không.<br>5. **Bài báo đặt câu hỏi nghi vấn / phản biện hiệu quả công trình** (`v2.2`, chốt từ `R1_049`): Nêu giải pháp nhưng tiêu đề nghi vấn và kèm bất cập thực tế (*"CHỐNG NGẬP HAY 'ĐUỔI' NGẬP ?"*, dân phải dựng bao cát/cầu thang → không gán `POS`). | • `đề phòng ngập úng`<br>• `cảnh báo nguy cơ ngập lụt`<br>• `có thể vượt mức báo động 3`<br>• `nguy cơ ngập ở mức vừa`<br>• `tiếp tục theo dõi điểm ngập`<br>• `có ngập không` / `khu vực nào ko ngập`<br>• `nâng nền gần 2 mét để chống ngập` *(trong bài phản biện)* |
| **`NEG`**<br>*(Tiêu cực)* | 1. **Hiện trường ngập úng thực tế**: Gây ngập đường, ngập nhà cửa, đồ đạc hư hỏng.<br>2. **Hậu quả giao thông / sinh hoạt nghiêm trọng**: Xe chết máy, người dân phải dắt bộ, bì bõm lội nước, sơ tán dân.<br>3. **Ách tắc, quá tải & Bất cập kỹ thuật dưới chuẩn** (`v2.2`, chốt từ `R1_039`): Ùn tắc, cống quá tải/bung nắp, cao độ hạ tầng **thấp hơn mức tối thiểu** quy định. | • `ngập sâu hơn nửa bánh xe máy`<br>• `nước tràn vào nhà`<br>• `hàng loạt xe chết máy`<br>• `sơ tán 113 người`<br>• `giao thông ùn tắc nghiêm trọng`<br>• `chưa đáp ứng khả năng tiêu thoát nước`<br>• `thấp hơn mức tối thiểu 2m` |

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
| **`v2.1`** | Trước **`R1`** (`100` câu) | Thiết kế nền sau Stage-0 | Ban hành Anti-Greedy Core Opinion (không ép trần cứng `≤ 7` token, cấm kéo qua dấu `,`/`;`), Bảng cắt tỉa rìa, quy ước chữ `nước` ở rìa trái, và Cổng 4-Check tách đa triplet. | ✅ Đã xong (`R1`: `84.29%`) |
| **`v2.2`** | Sau phân xử **`R1`** (`25/12/2026`) → áp dụng cho **`R2`** (`100` câu) | `data/audit/iaa_4rounds/round_1/r1_adjudication_notes.md` | Chốt 5 nhóm quy ước từ `33` ca lệch R1 (`21` Thuận / `12` Hưng): **(1) Biên Aspect:** cắt `phường/xã/quận/TP/thành phố` & `hạ lưu/thượng lưu`, ưu tiên địa bàn cụ thể NQ 1685 thay fallback, bỏ quận cũ đã giải thể, tách `Giao lộ A - B`; **(2) Địa danh trong ngoặc `( phường X )`:** theo Mẫu 4, chỉ nhận trục ngập/rút vật lý chính, không nhân bản trục giao thông phụ; **(3) Tiết chế tách Triplet phụ:** bỏ bổ ngữ thời lượng/so sánh mờ hồ (`kéo dài hơn`, `nặng hơn nhiều`), ẩn dụ `"thất thủ"`, chi tiết nhẹ (`hơi đông xe`, `ngủ trên võng`), giữ thực thể hạ tầng riêng (`nắp cống`) & hậu quả lớn (`sơ tán 113 người`); **(4) Rìa Opinion:** cắt thêm `có`, `giúp`, `MƯA LỚN`, `giờ tan làm`, `vượt qua biển nước`, xử lý liệt kê `,` (`chết máy`) & khuyến cáo `;`; **(5) Empty Gate Context-First & Polarity biên:** CẤM lọc cứng bằng từ khóa (phải đọc trọn ngữ cảnh, không lọc oan `biến thành sông`, `khô ráo trở lại`, `khai thông hố ga`); hạ tầng dưới chuẩn tối thiểu → `NEG`, bài phản biện hiệu quả → `NEU`. | ✅ Đang dùng (`R2`) |
| **`v2.3`** | Sau phân xử **`R2`** → áp dụng cho **`R3`** (`100` câu) | `data/audit/iaa_4rounds/round_2/r2_adjudication_notes.md` | *(Chờ điền sau khi họp phân xử `R2` — bổ sung các ngoại lệ biên còn lệch)* | ⏳ Chờ `R2` |
| **`v2.3-final`** | Sau phân xử **`R3`** → **ĐÓNG BĂNG** cho **`R4`** (`100` câu) & GĐ **`[6]`** (`1,432` câu) | `data/audit/iaa_4rounds/round_3/r3_adjudication_notes.md` | *(Chờ điền sau khi họp phân xử `R3` — chốt toàn bộ ngoại lệ cuối và khóa cứng luật!)* | ⏳ Chờ `R3` |
