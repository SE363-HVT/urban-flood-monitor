# CẨM NANG BÍ QUYẾT GÁN NHÃN ASTE CHUYÊN SÂU (EXPERT ANNOTATION MANUAL — v2.3-final 🔒)
> **Dự án:** Nghiên cứu Khoa học — Giám sát Ngập lụt Đô thị TP.HCM bằng Khai phá Tri thức Đa phương thức (`RadiNet` / Multimodal ASTE)  
> **Phiên bản:** **v2.3-final 🔒 (ĐÓNG BĂNG CỨNG sau phân xử Round 3 — 26/12/2026 | CẤM sửa đổi trong suốt Round 4 & GĐ `[6]`)**  
> **Cơ sở nâng cấp & đóng băng:** Kế thừa 110 mẫu vàng (`v1.0`), chuẩn hóa Anti-Greedy (`v2.1`), tinh chỉnh sau phân xử R1 (`v2.2`, `Triplet Strict F1 = 84.29%`), R2 (`v2.3`, `Triplet Strict F1 = 85.71%`, `Aspect Strict = 99.12%`, `Polarity κ = 1.0000`) và **chốt cứng toàn bộ ngoại lệ cuối thành `v2.3-final`** từ biên bản phân xử `23` câu lệch của Pilot Round 3 (`Triplet Strict F1 = 83.04%`, `Triplet IoU≥0.5 = 91.81%`, `Opinion Strict = 87.59%`, **`Empty κ = 1.0000`**, `Polarity κ = 0.9851`).  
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

### 3. Bảo toàn tiền tố hạ tầng thực — CẮT tiền tố hành chính & định ngữ hướng dòng (`v2.2 → v2.3`)
* **GIỮ LẠI tiền tố hạ tầng / địa vật trọng điểm** để mô hình phân biệt đúng kiểu thực thể:
  - ✅ **`cầu Bình Triệu`** (không cắt trơ trọi `Bình Triệu`)
  - ✅ **`cầu Ba Son`** (không cắt cụt `Ba Son`)
  - ✅ **`chợ Thủ Đức`** (không nhầm với địa danh phường)
  - ✅ **`nắp cống`**, **`nắp hố ga`**, **`hệ thống cống thoát nước`**, **`hầm chui HC1`**, **`trạm Phú An`**, **`quốc lộ 1K`**, **`Tỉnh lộ 43`**
  - ✅ **`dự án nạo vét các tuyến rạch thoát nước`**
  - ✅ **`Dự án Giải quyết ngập do triều giai đoạn 1`** (không cắt cụt `Dự án Giải quyết`)
* **Yêu cầu định danh rõ với hạ tầng `INFRASTRUCTURE_DRAINAGE` (`v2.3`, chốt từ `R2_092`):**
  - Chỉ gán thực thể hạ tầng khi có danh định rõ ràng (`nắp hố ga`, `nắp cống`, `hệ thống thoát nước`, `hệ thống cống`, `trạm bơm`, `dự án chống ngập`); **KHÔNG** gán danh từ chung trơ trọi thiếu đuôi định danh như `hệ thống` đứng một mình.
* **CẮT BỎ tiền tố hành chính, cụm phương hướng chung & định ngữ hướng dòng** trước tên địa danh / sông (`v2.2 → v2.3-final`, chốt từ `R1_045, 075, 085, 095`, `R3_018, 073, 075`):
  - ❌ `thành phố Thủ Đức` / `TP Thủ Đức` / `Thành phố Thủ Đức` → ✅ **`Thủ Đức`**
  - ❌ `phường Phú Thuận` / `xã Nhà Bè` → ✅ **`Phú Thuận`** / **`Nhà Bè`**
  - ❌ `hạ lưu sông Sài Gòn` / `thượng lưu sông Sài Gòn` → ✅ **`sông Sài Gòn`**
  - ❌ `khu nam TP. HCM` → ✅ **`TP. HCM`** (`R3_075`); không gán cụm phương hướng chung không phải địa danh GIS như `Tây Bắc thành phố` (`R3_018`).
  - ✅ **GIỮ trọn tên hệ thống lưu vực sông liên hợp viết bằng gạch nối:** `vùng hạ lưu sông hệ thống sông Sài Gòn - Đồng Nai` → **`sông Sài Gòn - Đồng Nai`** (`R3_073`).

### 4. Bóc tách không gian đa cấp độ & Quy tắc Phân tầng Mẫu 4 mở rộng (`v2.2 → v2.3`)
* Nếu câu có cả tên đường/công trình và tên phường/xã/khu vực (theo Nghị quyết 1685), tạo triplet cho các cấp độ tương ứng nhưng **áp dụng chặt quy tắc phân tầng (khớp Mẫu 4, chốt từ `R1_041, 065, 083, 099` và mở rộng ở `v2.3` từ `R2_080, 096`)**:
  - **Tuyến đường / công trình cụ thể xảy ra sự cố trực tiếp (`LOCATION_STREET`, vd `Cao Thị Chính`, `Kha Vạn Cân`, `Quốc lộ 50`, `hầm chui HC1`):** Nhận **đủ các trục thông tin** (mức ngập + hậu quả giao thông + phục hồi).
  - **Địa danh hành chính (`LOCATION_ADMIN`) trong ngoặc `( phường Phú Thuận )`, `( TP Thủ Đức )`, HOẶC liệt kê cùng tuyến đường (`Bình Hưng , Bình Chánh , Quận 8 và Quốc lộ 50` — `R2_096`), HOẶC 2 tuyến đường đóng vai trò định vị nút giao cho công trình chính (`hầm chui HC1 tại nút giao Nguyễn Văn Linh - Nguyễn Hữu Thọ` — `R2_080`):** **CHỈ nhận trục ngập / rút nước vật lý chính** (`ngập`, `ngập lênh láng`, `bắt đầu rút dần`, `ngập đến khoảng 30 - 40cm`) — **KHÔNG nhân bản thêm trục giao thông phụ** (`di chuyển khó khăn`, `xe chết máy`, `khó khăn cho người tham gia giao thông`).
  - **Không gán đơn vị quận cũ đã giải thể** (`quận 7`, `Q. Gò Vấp cũ`, `Q. Phú Nhuận`) khi câu đã có tên đường hoặc phường mới cụ thể (chốt từ `R1_047, 065`, `R2_025, 080`). *(Chỉ giữ khi địa danh cũ được liệt kê độc lập như một khu vực riêng không có đường/phường thay thế, và nhớ cắt chữ `cũ`, vd `Quận 8 cũ` → `Quận 8` ở `R2_096`.)*
  - **Ưu tiên địa bàn cụ thể thay vì fallback `TP. Hồ Chí Minh`:** Theo NQ 1685, `Bình Dương` (Dĩ An, Thuận An, Tân Hiệp, Tân Khánh...) và `Bà Rịa - Vũng Tàu` cũ là địa bàn hợp lệ của TP.HCM mới; nếu câu có tiền tố fallback `Tại TP. Hồ Chí Minh , ( Bình Dương cũ ) ...` → chọn **`Bình Dương`** thay vì `TP. Hồ Chí Minh` (chốt từ `R1_034`, `R2_058`).

### 5. Tuyệt đối không gán Aspect rác & Cổng lọc câu rỗng `[]` theo Ngữ nghĩa – Ngữ cảnh (`v2.2 → v2.3` — Context-First Empty Gate)
* ❌ CẤM gán các từ như: `ùn tắc`, `nước dâng`, `trời mưa`, `tình trạng`, `hệ thống` *(trơ trọi)* làm Aspect.
* ⚠️ **NGUYÊN TẮC BẮT BUỘC KHI QUYẾT ĐỊNH CÂU RỖNG `[]` (DÀNH CHO CHUYÊN GIA & AI AGENT — ĐỌC TRỌN NGỮ CẢNH, TUYỆT ĐỐI CẤM LỌC CỨNG BẰNG TỪ KHÓA!):**
  - **TUYỆT ĐỐI CẤM quét máy móc bằng danh sách từ khóa cố định** (tuyệt đối KHÔNG bao giờ dùng quy tắc nông kiểu *"không thấy chữ ngập / nước / mưa / triều / cống → lập tức bỏ `[]`"*!). Cách làm máy móc đó sẽ **lọc oan rất nhiều câu giàu giá trị** dùng ngôn ngữ đời thường, ẩn dụ trực quan, mô tả phục hồi hoặc hạ tầng tiêu thoát nước.
  - **Quy trình bắt buộc 2 bước trước khi kết luận `[]`:**
    1. **Đọc trọn cả câu và suy luận theo ngữ cảnh thực tế:** Tự hỏi *"Xét cả nghĩa đen, hình ảnh mô tả trực quan lẫn hành động/hạ tầng trong câu, nội dung này có đang phản ánh tình trạng ngập lụt, úng đọng, triều cường, nước tràn/chảy xiết, trạng thái phục hồi sau ngập, hay vận hành/sự cố hạ tầng tiêu thoát nước tại TP.HCM mới hay không?"*
    2. **Phân biệt rành mạch giữa sự cố giao thông/xe cộ đơn lẻ không có ngữ cảnh ngập vs. sự cố đi kèm ngữ cảnh ngập trực quan:**
       - *Vì sao `R2_072` ("Phụ huynh chở con loay hoay khi xe bị chết máy trên đường Nguyễn Bình ( huyện Nhà Bè ) .") gán `[]`?* **Không phải** vì thiếu vài từ khóa cố định, mà vì **toàn bộ ngữ cảnh câu chỉ nói một chiếc xe bị chết máy đơn lẻ trên đường** (có thể do hỏng máy, hết xăng, lỗi kỹ thuật thường nhật) — hoàn toàn không có bất kỳ chi tiết ngữ nghĩa hay bối cảnh hiện trường nào chỉ ra nguyên nhân ngập/úng hay thoát nước. Gán `NEG` cho loại câu này sẽ làm mô hình nhầm mọi vụ xe hỏng bình thường thành ngập.
  - **CHỈ gán `[]`** khi sau khi đọc hết câu, **cả nghĩa đen lẫn ngữ cảnh** hoàn toàn thuộc 1 trong 4 nhóm sau:
    1. **Thời tiết / kẹt xe / sự cố xe đơn lẻ KHÔNG hề có dấu hiệu ngữ nghĩa về úng ngập, thoát nước hay hệ quả của nước ngập:**  
       - Ví dụ chuẩn `R1_040`: *"Lượng phương tiện đông vào giờ tan tầm , cộng với thời tiết bất lợi khiến việc di chuyển của người dân hết sức vất vả ."* → **`[]`**.  
       - Ví dụ chuẩn `R2_001, R2_012`: *"Khu vực Hàng Xanh ùn tắc kéo dài , dòng xe ken đặc..."*; *"mưa lớn xảy ra vào giờ tan tầm ... gây ra tình trạng ùn tắc giao thông..."* → **`[]`**.  
       - Ví dụ chuẩn `R2_072`: *"Phụ huynh chở con loay hoay khi xe bị chết máy trên đường Nguyễn Bình ( huyện Nhà Bè ) ."* → **`[]`** *(xe chết máy đơn lẻ, 0 tín hiệu ngữ cảnh ngập/úng)*.
    2. **Quảng cáo, mua bán nhà đất, tìm phòng trọ, bảo hành dịch vụ, mẹo sửa xe chung chung, spam / meme không mô tả hiện trạng ngập:**  
       - Ví dụ: rao bán nhà *"Hẻm Xe Hơi - 60m2 - 3PN - không ngập nước"* (`R2_006`), tìm phòng trọ `~6Tr` (`R2_018`), mẹo thợ kiểm tra nhớt/lọc gió/bugi (`R2_073`), câu cụt chỉ còn tên dự án không có vị từ (`R2_023`), lý lịch khởi công dự án 10 năm không có đánh giá (`R2_042`).
    3. **Sự việc diễn ra hoàn toàn ngoài địa bàn TP.HCM mới** (vd: ngập ở Hà Nội / Hoàng Mai / Thanh Xuân / Hà Đông, Vĩnh Long, đèo Mẹ Bồng Con – Đồng Nai `R2_065`...) → **`[]`**.
    4. **Câu hoàn toàn không có bất kỳ địa danh / hạ tầng cụ thể hay tiền tố TP.HCM nào để neo Aspect** (vd `R2_100`: *"Chiều qua 22_09 các con đường đều ngập sâu..."*) → **`[]`**.
  - ✅ **CÁC TRƯỜNG HỢP GIÁ TRỊ — TUYỆT ĐỐI KHÔNG ĐƯỢC LỌC OAN SANG `[]` (dù câu KHÔNG xuất hiện bất kỳ chữ nào trong nhóm `ngập / nước / mưa / triều / cống`):**
    1. **Mô tả trực quan / ẩn dụ úng ngập rõ ngữ cảnh (có hoặc không kèm xe chết máy):** *"Đường Huỳnh Tấn Phát **biến thành sông**, hàng loạt xe chết máy"*, *"hẻm **lênh láng**, bà con **lội bì bõm** dắt bộ"*, *"khu dân cư **chìm nghỉm** sau trận giông tối qua"*, *"xe bị **thủy kích** trên đường Nguyễn Hữu Cảnh"* (`R2_046`) → **BẮT BUỘC GÁN NHÃN (`NEG`)**.
    2. **Trạng thái phục hồi / thoát úng sau ngập không lặp chữ `ngập`:** *"Đường Trần Xuân Soạn đã **rút sạch**, **khô ráo trở lại**"*, *"hầm chui đã **thông thoáng trở lại** sau trận mưa chiều qua"* → **BẮT BUỘC GÁN NHÃN (`POS`)**.
    3. **Hành động & sự cố hạ tầng tiêu thoát / phòng chống úng:** *"**khai thông các hố ga** đường Bình Chiểu"*, *"**bung nắp hố ga**"* (`R2_092`), *"**vận hành máy bơm công suất lớn** cứu khu Thảo Điền"*, *"**nạo vét kênh rạch** giúp giảm úng"* → **BẮT BUỘC GÁN NHÃN (`POS` / `NEU` / `NEG` tùy ngữ cảnh)**.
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
* **Cờ kiểm tra mềm cho Agent & Chuyên gia (`Anti-Greedy Review Flag` — TUYỆT ĐỐI KHÔNG CẮT CỤT HAY BỎ CÂU THEO SỐ TOKEN!):**
  - Bất cứ khi nào Opinion **chứa dấu `,` / `;`** HOẶC dài **`≥ 10` token**, Agent và Chuyên gia **bắt buộc tự hỏi**: *"Span này có đang tham lam ôm 2 mệnh đề, dính phần vỏ hành động mở đầu chung chung, hoặc dính phần bổ nghĩa/giải thích phụ không?"*
  - **Cảnh báo chống hiểu nhầm cho AI Agent (`v2.3-final`, chốt từ `R3_014`):** **KHÔNG BAO GIỜ được bỏ câu sang rỗng `[]` hay cắt cụt máy móc một span chỉ vì nó dài `≥ 10` hoặc `≥ 12` token!** Quy tắc tinh gọn chỉ áp dụng khi bên trong một cụm chỉ đạo/giải pháp dài có *phần vỏ hành động chung mở đầu* (`đảm bảo an toàn nhằm ...`) nối với *vế mục tiêu trực diện đã tự đủ ngữ nghĩa ngập lụt* (`tránh xảy ra tai nạn khi ngập úng`, `8` tok — `R3_014`) → khi đó ưu tiên lấy gọn vế mục tiêu trực diện gắn thẳng với ngập. Ngược lại, **nếu toàn bộ cụm dài (`8–12+` token) đích thực là 1 ý chính liền mạch bất khả phân** (cắt đi sẽ mất nghĩa cốt lõi, thiếu chủ thể hoặc đảo cực tính, vd `triển khai rất nhiều các công trình nhằm chống ngập` ở `R3_037`), **BẮT BUỘC GIỮ NGUYÊN hợp lệ**.
  - Nếu span thực sự kéo dính mệnh đề bổ nghĩa phụ sau dấu `,` → Cắt bỏ phần bổ nghĩa thừa hoặc tách thành 2 triplet theo Mục II.3.

### 2. Bảng Cắt Tỉa Ranh giới Chuẩn (Deterministic Boundary Trimming cho Người & AI Agent)
Để **2 annotator / AI Agent độc lập cắt ra đúng 1 biên Opinion giống hệt nhau**, áp dụng bảng cắt tỉa rìa trái/phải cố định dưới đây:

| Vị trí rìa | Thành phần BẮT BUỘC CẮT BỎ (Từ rìa thừa) | Thành phần BẮT BUỘC GIỮ LẠI (Lõi ngữ nghĩa) | Ví dụ chuẩn hóa (❌ Tham lam → ✅ Chuẩn v2.1) |
| :--- | :--- | :--- | :--- |
| **Rìa trái (Start)** | • Mốc thời gian thời điểm (`sáng nay`, `chiều 28/9`, `hiện tại`, `mới đây`)<br>• Chủ ngữ lặp / đại từ (`người dân`, `các phương tiện`, `nhiều người`, `khu vực này`)<br>• Liên từ nguyên nhân–kết quả (`khiến`, `làm`, `do`, `nên`, `nhưng`, `tuy nhiên`)<br>• Cụm vỏ rỗng (`xảy ra tình trạng`, `tình trạng`, `ghi nhận cảnh`, `rơi vào cảnh`)<br>• Trợ từ / động từ đệm / phó từ mềm / thời thể rìa trái không đổi cực tính (`phải`, `bị`, `được`, **`đã`**, **`đang`**, **`có`** trước **`nguy cơ` và `khả năng`** *(vẫn giữ `có thể`)*, **`hầu như`** trước `chết máy`, **`giúp`** trước `giảm thiểu`, **`tập trung`** trước `xử lý`, **`có thể làm`** trước `tăng nguy cơ`, **`thường xuyên`** trước `theo dõi` — `v2.2 → v2.3-final`)<br>• Tác nhân thời tiết đứng đầu cụm cảnh báo (`MƯA LỚN` trước `CÓ THỂ KẾT HỢP TRIỀU CƯỜNG GÂY NGẬP` — `v2.2`) | • Động từ / tính từ / danh-vị từ lõi (`ngập`, `rút`, `chết máy`, `quá tải`, `cảnh báo`, `khô ráo`, **`xếp mức ngập vừa`** — giữ động từ phân loại `xếp` làm tín hiệu `NEU`, `R3_081`)<br>• Phó từ phủ định / hạn chế / mức độ / tương lai đổi sắc thái sát trước lõi (`không còn`, `ít`, `chưa`, `vẫn còn`, **`chỉ`** trong `chỉ được làm dở dang` / `chỉ ngập nhẹ`, `sẽ bị`, `rất`, `nguy cơ`, `khả năng`)<br>• **Định lượng thời lượng ngập kéo dài** (`bốn ngày ngập liên tiếp` — `v2.3`, khác với mốc giờ) & **hành động giải pháp liền mục tiêu `POS`** (`nạo vét để giảm ngập` — `v2.3`)<br>• Danh từ chủ thể & định lượng quy mô gắn chết với trạng thái (`nước rút nhanh`, `nước tràn vào nhà`, `hàng loạt xe chết máy`, `nhiều nhà dân thấp hơn mặt đường`, **`hàng chục hộ dân ngập sâu`** — `R3_053`) | ❌ `có khả năng bị ngập` → ✅ **`khả năng bị ngập`** (`R3_027`)<br>❌ `hầu như chết máy` → ✅ **`chết máy`** (`R3_089`)<br>❌ `đã ngập` / `tập trung xử lý 50 vị trí ngập nặng` → ✅ **`ngập`** / **`xử lý 50 vị trí ngập nặng`** (`R2_036, 037`)<br>✅ **GIỮ:** **`chỉ được làm dở dang`** (`R3_061`), **`hàng chục hộ dân ngập sâu`** (`R3_053`), **`xếp mức ngập vừa`** (`R3_081`) |
| **Rìa phải (End)** | • Dấu câu cuối (`,`, `.`, `!`, `?`, `;`, `:`)<br>• Tiểu từ cảm thán/khẩu ngữ dư thừa (`ghê`, `nha`, `nhé`, `luôn á`, `quá trời luôn nè`, `mọi người ơi`)<br>• **Mốc thời gian & cụm so sánh thời điểm ở cuối cụm** (`giờ tan làm`, `sau giờ làm`, **`so với trước`**, **`hơn mọi năm`** — `v2.2 → v2.3-final`)<br>• **Hình ảnh ví von / động từ dư gắn đuôi ví von / cụm bối cảnh lặp ở đuôi** sau lõi hành động đã trọn nghĩa (`vượt qua biển nước` sau `hì hục đẩy xe chết máy`; `trong dòng nước` sau `chật vật di chuyển`; **`ĐI`** trước `NHƯ KIẾN` sau `DẮT XE` — `v2.2 → v2.3-final`)<br>• Vế bổ nghĩa/giải thích/bình luận phía sau dấu phẩy<br>• Hashtag & tên báo (`#vnexpress`, `#tphcm`) | • Định lượng chiều sâu / phạm vi gắn trực tiếp (`0,5m`, `gần cả mét`, `hơn nửa bánh xe máy`, `hàng loạt`, `triệt để`, `nhanh`)<br>• Bổ ngữ đích bắt buộc của hành động (`tràn vào nhà`, `tràn vào hàng quán`, `bì bõm lội nước`) | ❌ `nước đã dâng sâu và lan rộng hơn mọi năm` → ✅ **`nước đã dâng sâu và lan rộng`** (`R3_076`)<br>❌ `NỐI ĐUÔI NHAU DẮT XE ĐI` *(trước `NHƯ KIẾN`)* → ✅ **`NỐI ĐUÔI NHAU DẮT XE`** (`R3_034`)<br>❌ `chật vật di chuyển trong dòng nước` → ✅ **`chật vật di chuyển`** (`R2_091`) |

> **Quy ước chốt cứng bổ sung từ `v2.2 → v2.3` (chống lệch biên 2 annotator):**
> - **Chữ `nước` ở rìa trái:** **CẮT BỎ `nước`** trước động từ `ngập` (`nước ngập sâu nửa mét` → ✅ **`ngập sâu nửa mét`**); **GIỮ LẠI `nước`** khi thiếu sẽ tối nghĩa (✅ **`nước rút nhanh`**, **`nước tràn vào nhà`**, **`nước vẫn chưa rút`**, **`nước lênh láng`**).
> - **Liệt kê nhiều chủ thể bị ngắt bởi dấu phẩy trước vị từ** (vd: `"có ít nhất 2 xe buýt , 2 ô tô con chết máy"` — `R1_068`; `"nhiều vật dụng , thiết bị điện tử bị hư hỏng"` — `R2_019`): **KHÔNG** cắt lệch lấy nửa sau, mà lấy gọn vị từ lõi bao quát (**`chết máy`**, **`hư hỏng`**).
> - **Câu khuyến cáo 2 vế cùng trục `NEU` ngăn cách bởi `;`** (vd: `R1_081`): ưu tiên chọn **mệnh đề khuyến cáo chính đầu tiên trước dấu `;`** (`chủ động theo dõi thông tin dự báo`); nếu câu nhiều vế có 1 vế nêu trực tiếp ngập/triều cường (`R2_030, 038, 060`), ưu tiên vế chứa trực tiếp tín hiệu ngập/triều cường.
> - **Tin dự báo `NEU` tránh gây nhiễu `NEG/NEU` (`v2.3`, chốt từ `R2_050`):** Ưu tiên chọn cụm có từ khóa dự báo/cảnh báo tường minh (**`dự báo đạt đỉnh`**, **`vượt báo động 3 từ 10 - 29 cm`**); **KHÔNG** tách riêng cụm mô tả độ sâu ngập bị cắt mất chữ `nguy cơ` (`ngập sâu 40 - 60 cm`) gán nhãn `NEU` vì rất dễ khiến mô hình nhầm với `NEG`.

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
>   5. *Chi tiết sinh hoạt / nghề nghiệp / giao thông nhẹ rời ngữ cảnh* (`ngủ trên võng`, `hơi đông xe`, `shipper phải tắt app` — `R1_009, 024`, `R3_074`) hoặc vế nhận định chung bị ngắt dấu phẩy (`ảnh hưởng đến đời sống , sinh hoạt` — `R3_039`).
>   6. *Cụm cuối câu bị cắt cụt do lỗi dữ liệu crawl* (`khó khăn h` — `R1_043`) hoặc bóc lẻ 1 chữ `ngập` nằm trong cụm danh từ (`điểm ngập`, `CANH NƯỚC NGẬP` — `R3_013, 040`) khi câu đã có lõi chính khác.
>   7. *Nhân bản quá 2 trục khi liệt kê từ 3 tuyến đường trở lên* (`v2.3`, chốt từ `R1_065, R2_086`): ưu tiên giữ 2 trục chính (`ngập` + `xe chết máy`), không nhân thêm vế thứ 3 cùng trục giao thông (`bì bõm dắt bộ`) gây phình 12 triplets.
> - ✅ **ĐƯỢC TÁCH / ƯU TIÊN hợp lệ:**
>   1. *Thực thể hạ tầng riêng có định danh rõ bị sự cố* (`nắp cống | bung | NEG` — `R1_062`; `nắp hố ga | bung | NEG` — `R2_092`).
>   2. *Hậu quả vật lý / sinh hoạt trực tiếp nghiêm trọng* (`sơ tán 113 người` — `R1_035`; `sóng đánh lật hết rào chắn` + `nước tràn vào hàng quán` — `R2_047`; `Nhiều căn nhà chìm sâu` ưu tiên hơn `ngập` trơn — `R2_062`).
>   3. *Các mục tiêu chống ngập định lượng độc lập đều mang cực tính `POS`* (`giải quyết triệt để các điểm ngập đô thị` + `giảm 50 % thiệt hại do ngập lụt` — `R1_052`) và *đối lập cực tính trong cùng câu `NEU + NEG`* (`Đặng Thùy Trâm`: `nâng nền hơn 1m để chống ngập | NEU` + `nhiều nhà dân thấp hơn mặt đường | NEG` — `R2_076`).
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

### 6. Cấm tuyệt đối gán Opinion là cụm danh từ chỉ vị trí như `"đoạn ngập"`, `"điểm ngập"`, `"khu vực ngập"` (`v2.3`)
* ❌ **Sai lầm nghiêm trọng:** Gán `opinion: "đoạn ngập"` hoặc `"hàng loạt điểm ngập"` (`R2_070`). Đây là cụm danh từ chỉ phân đoạn/vị trí không gian, không phải vị từ mô tả trạng thái.
* ✅ **Quy chuẩn chính xác:**
  - Trong câu: *"Các phương tiện di chuyển qua đoạn ngập trên đường Trần Xuân Soạn"* hoặc *"Sở Xây dựng TPHCM nói gì về hàng loạt điểm ngập..."* (`R2_070`) → Opinion = **`ngập`** (`NEG`), tuyệt đối không để `"đoạn ngập"` / `"hàng loạt điểm ngập"`.
  - Nếu câu **đã có hậu quả lõi cụ thể** gắn với cụm vị trí đó (vd `R2_046`: *"phương tiện tham gia giao thông vào khu vực ngập bị thủy kích"*), chỉ cần lấy hậu quả lõi (**`thủy kích`**), không cần bóc thêm chữ `ngập` rời rạc từ `"khu vực ngập"`.
  - Trong câu: *"nghiêng xe tháo nước khi đi qua đoạn ngập"* → Opinion = **`nghiêng xe tháo nước`**.

---

## III. NGUYÊN TẮC VÀNG VỀ POLARITY (SẮC THÁI CẢM XÚC & NGỮ CẢNH)

Không được thấy chữ `"ngập"` là vội vàng đánh nhãn `NEG`! Phải đọc hiểu trọn vẹn mục đích phát ngôn của câu văn:

| Nhãn Polarity | Ngữ cảnh ứng dụng | Ví dụ thực tế chuẩn v2.1 (trọn ý chính, không tham lam) |
| :---: | :--- | :--- |
| **`POS`**<br>*(Tích cực)* | 1. **Dự án, giải pháp & mốc tiến độ chống ngập**: Dự án, công trình đầu tư, khơi thông kênh rạch, mốc hoàn thành/vận hành cụ thể (`chốt thời điểm hoàn thành`, `SẼ VẬN HÀNH` — `R1_007, R3_019`), giải quyết dứt điểm ngập. *(Không gán `POS` cho tên tiêu đề bài báo nêu vấn đề như `Lời giải căn cơ cho bài toán chống ngập` — `R3_064`.)*<br>2. **Ý khen ngợi & Đánh giá tích cực**: Nước rút nhanh, thoát nước tốt, không còn ngập như trước.<br>3. **Trạng thái phục hồi**: Nước bắt đầu rút, hết ngập, đường xá khô ráo trở lại. | • `nước rút nhanh` / `nước rút lẹ`<br>• `thoát nước tốt` / `không còn ngập như trước`<br>• `giảm ngập rõ rệt` / `hạn chế ngập lụt`<br>• `chống ngập triệt để` / `chốt thời điểm hoàn thành`<br>• `giải quyết căn cơ tình trạng ngập`<br>• `nước bắt đầu rút` / `đã khô ráo trở lại` |
| **`NEU`**<br>*(Trung tính)* | 1. **Dự báo khí tượng & Khuyến cáo**: Tin thời tiết cảnh báo đề phòng ngập, đỉnh triều mức cao.<br>2. **Đánh giá & xếp hạng quy chuẩn**: Nguy cơ ngập mức độ vừa/nhẹ theo kỹ thuật (giữ động từ phân loại `xếp mức ngập vừa` — `R3_081`).<br>3. **Hoạt động theo dõi / Kế hoạch**: Quan trắc điểm ngập, đề xuất phương án xử lý.<br>4. **Câu hỏi thắc mắc / Hỏi đường**: Người dân hỏi đường có ngập không.<br>5. **Bài báo đặt câu hỏi nghi vấn / phản biện hiệu quả công trình** (`v2.2`, chốt từ `R1_049`): Nêu giải pháp nhưng tiêu đề nghi vấn và kèm bất cập thực tế (*"CHỐNG NGẬP HAY 'ĐUỔI' NGẬP ?"*, dân phải dựng bao cát/cầu thang → không gán `POS`). | • `đề phòng ngập úng`<br>• `cảnh báo nguy cơ ngập lụt`<br>• `có thể vượt mức báo động 3`<br>• `nguy cơ ngập ở mức vừa` / `xếp mức ngập vừa`<br>• `tiếp tục theo dõi điểm ngập`<br>• `có ngập không` / `khu vực nào ko ngập`<br>• `nâng nền gần 2 mét để chống ngập` *(trong bài phản biện)* |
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
| **`v2.2`** | Sau phân xử **`R1`** (`25/12/2026`) → áp dụng cho **`R2`** (`100` câu) | `data/audit/iaa_4rounds/round_1/r1_adjudication_notes.md` | Chốt 5 nhóm quy ước từ `33` ca lệch R1 (`21` Thuận / `12` Hưng): **(1) Biên Aspect:** cắt `phường/xã/quận/TP/thành phố` & `hạ lưu/thượng lưu`, ưu tiên địa bàn cụ thể NQ 1685 thay fallback, bỏ quận cũ đã giải thể, tách `Giao lộ A - B`; **(2) Địa danh trong ngoặc `( phường X )`:** theo Mẫu 4, chỉ nhận trục ngập/rút vật lý chính, không nhân bản trục giao thông phụ; **(3) Tiết chế tách Triplet phụ:** bỏ bổ ngữ thời lượng/so sánh mờ hồ (`kéo dài hơn`, `nặng hơn nhiều`), ẩn dụ `"thất thủ"`, chi tiết nhẹ (`hơi đông xe`, `ngủ trên võng`), giữ thực thể hạ tầng riêng (`nắp cống`) & hậu quả lớn (`sơ tán 113 người`); **(4) Rìa Opinion:** cắt thêm `có`, `giúp`, `MƯA LỚN`, `giờ tan làm`, `vượt qua biển nước`, xử lý liệt kê `,` (`chết máy`) & khuyến cáo `;`; **(5) Empty Gate Context-First & Polarity biên:** CẤM lọc cứng bằng từ khóa (phải đọc trọn ngữ cảnh, không lọc oan `biến thành sông`, `khô ráo trở lại`, `khai thông hố ga`); hạ tầng dưới chuẩn tối thiểu → `NEG`, bài phản biện hiệu quả → `NEU`. | ✅ Đã xong (`R2`: `85.71%`) |
| **`v2.3`** | Sau phân xử **`R2`** (`26/12/2026`) → áp dụng cho **`R3`** (`100` câu) | `data/audit/iaa_4rounds/round_2/r2_adjudication_notes.md` | Chốt 3 nhóm quy ước từ `21` ca lệch R2 (`16` Thuận / `5` Hưng; `Aspect Strict = 99.12%`, `Polarity κ = 1.0000`): **(1) Rìa Opinion:** cắt rìa trái `đã`, `đang`, `tập trung`, `thường xuyên`, `có thể làm` (khi đã có `nguy cơ`) và cắt rìa phải `trong dòng nước` sau `chật vật di chuyển`; GIỮ định lượng thời lượng (`bốn ngày ngập liên tiếp`) & cụm giải pháp + mục tiêu (`nạo vét để giảm ngập`); **(2) Chọn lõi Opinion & Chống danh từ vị trí:** không bóc thêm `ngập` từ `khu vực ngập` khi đã có lõi `thủy kích` (`R2_046`), cấm `hàng loạt điểm ngập` (`R2_070`), ưu tiên cường độ ngập cụ thể (`Nhiều căn nhà chìm sâu` > `ngập` — `R2_062`) & hậu quả vật lý trực tiếp hiện trường (`sóng đánh lật hết rào chắn` — `R2_047`), tin dự báo `NEU` chọn cụm có từ dự báo tường minh (`dự báo đạt đỉnh` — `R2_050`) tránh gây nhiễu `NEG/NEU`; **(3) Hạ tầng định danh rõ, Mở rộng Mẫu 4 & Empty Gate Context-First:** không gán danh từ chung trơ trọi `hệ thống` (`R2_092`), mở rộng Mẫu 4 cho địa danh hành chính liệt kê cùng đường (`R2_096`) & 2 đường định vị nút giao (`R2_080`), giữ 2 trục chính khi liệt kê ≥3 đường (`R2_086`), giải thích sâu nguyên tắc đọc trọn ngữ cảnh của Empty Gate (phân biệt `R2_072` xe chết máy đơn lẻ không có ngữ cảnh ngập vs các câu dùng hình ảnh trực quan/phục hồi/hạ tầng bắt buộc giữ nhãn). | ✅ Đã xong (`R3`: `83.04%` / `IoU-50: 91.81%` / `Empty κ: 1.0000`) |
| **`v2.3-final`** | Sau phân xử **`R3`** (`26/12/2026`) → **ĐÓNG BĂNG CỨNG** cho **`R4`** (`100` câu) & GĐ **`[6]`** (`1,432` câu) | `data/audit/iaa_4rounds/round_3/r3_adjudication_notes.md` | Chốt 4 vi-quy tắc cuối từ `23` ca lệch R3 (`17` Thuận / `6` Hưng; `Empty κ = 1.0000`, `Triplet IoU≥0.5 = 91.81%`, `Polarity κ = 0.9851`) & **KHÓA CỨNG KHÔNG SỬA**: **(1) Rìa Opinion:** mở rộng cắt `có` trước cả `nguy cơ` và `khả năng` (`R3_027`, giữ `có thể`), cắt `hầu như` (`R3_089`), cắt `hơn mọi năm` (`R3_076`) & `ĐI` trước `NHƯ KIẾN` (`R3_034`); GIỮ phó từ hạn chế (`chỉ được làm dở dang`, `chỉ ngập nhẹ` — `R3_061, 070`) & quy mô hộ dân (`hàng chục hộ dân ngập sâu` — `R3_053`); **(2) Biên Aspect:** cắt cụm phương hướng chung không định vị GIS (`khu nam`, `Tây Bắc thành phố` — `R3_018, 075`), giữ tên hệ thống sông liên hợp (`sông Sài Gòn - Đồng Nai` — `R3_073`); **(3) Tiết chế tách & Mệnh đề chỉ đạo dài (CẤM bỏ câu/cắt cụt cứng theo số token!):** không bóc lẻ `ngập` trong danh ngữ (`điểm ngập`, `CANH NƯỚC NGẬP` — `R3_013, 040`), bỏ vế chung ngắt `,` (`ảnh hưởng đến đời sống , sinh hoạt` — `R3_039`) & chi tiết nghề nghiệp (`shipper phải tắt app` — `R3_074`); với câu chỉ đạo dài chỉ bỏ phần vỏ hành động chung mở đầu (`đảm bảo an toàn nhằm...`) khi vế mục tiêu phía sau đã đủ nghĩa ngập (`tránh xảy ra tai nạn khi ngập úng` — `R3_014`), còn cụm dài liền mạch bất khả phân (`8–12+` tok) **BẮT BUỘC giữ nguyên**; **(4) Polarity `POS/NEU`:** mốc hoàn thành/vận hành dự án chống ngập → `POS` (`R3_019`), không gán `POS` cho tiêu đề bài báo nêu vấn đề (`R3_064`), giữ động từ phân loại `xếp` làm tín hiệu `NEU` (`xếp mức ngập vừa` — `R3_081`). | 🔒 **ĐÃ ĐÓNG BĂNG (`R4` & `[6]`)** |
