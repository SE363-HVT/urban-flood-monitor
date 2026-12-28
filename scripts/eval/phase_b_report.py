"""Summarize the real-only baseline and the separate augmentation approval stage."""
from pathlib import Path
import json,html
root=Path('results/v2_experiments/phase_b')
def read(p):return json.loads((root/p).read_bytes())
def num(x):return f'{x:.2f}'.replace('.',',')
def table(headers,rows):
    return '<table><thead><tr>'+''.join(f'<th>{h}</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table>'
def section(i,title,content):
    return f'<section><header>RADI<span>NET</span>　 /　 ĐỢT B　　 •　　 PHÂN TÍCH DỮ LIỆU <em>{i:02} / 04</em></header><h1>{title}</h1>{content}</section>'
labels=dict(xlmr_base='XLM-R',ensemble_phobert_bartpho='Ensemble',phobert_base_v2='PhoBERT',vit5_base='ViT5',mt5_base='mT5',bilstm_crf='BiLSTM-CRF',bartpho_syllable='BARTpho',heuristic='Heuristic')
overview=[];errors=[];length=[];detail=[]
for x in read('step21/length.json'):
    key=x['model'];name=labels[key]
    r=read('step21/'+key+'.json');o=r['overall'];s=o['triplet_strict'];c=r['bootstrap_95ci']['triplet_strict_f1']
    overview.append([name,s['tp'],s['pred'],num(s['precision']),num(s['recall']),num(s['f1']),num(c['ci95_low'])+' – '+num(c['ci95_high']),num(o['triplet_iou50']['f1'])])
    t=r['error_taxonomy_e1_e6']
    errors.append([name]+[v['error_events'] for v in t['buckets'].values()]+[t['total_error_events']])
    length.append([name]+[num(o['per_polarity'][p]['strict']['f1']) for p in ('NEG','NEU','POS')]+[num(x['length'][k]['triplet_strict']['f1']) for k in ('<40','40+')]+[num(r['provenance_slices']['by_source_group'][k]['triplet_strict']['f1']) for k in ('news','social')])
    detail.append([name]+[num(v['strict']['f1']) for v in r['opinion_length_curve'].values()]+[num(v['triplet_strict']['f1']) for v in r['comma_analysis']['by_sentence'].values()])
def order(rows):return sorted(rows,key=lambda v:list(labels.values()).index(v[0]))
pages=[section(1,'Mô hình nhận diện đúng bao nhiêu bộ ba?',"""
<p>Một bộ ba gồm <b>đối tượng, cụm mô tả và sắc thái</b>. Chẳng hạn, trong câu “Đường A ngập sâu”, đối tượng là “Đường A”, cụm mô tả là “ngập sâu” và nhãn NEG chỉ tình trạng bất lợi.</p>
<aside>Trên cùng 688 câu thật với 959 bộ ba chuẩn, XLM-R đạt F1 khớp chính xác cao nhất trong tám đầu ra Real-only, ở mức <b>46,50%</b>. PhoBERT nhận diện lớp phục hồi và giảm ngập tốt nhất, với F1 lớp POS đạt <b>30,00%</b>.</aside>
<h2>1. Kết quả trước khi bổ sung dữ liệu tổng hợp</h2>"""+table(['Mô hình','Đúng','Dự đoán','P (%)','R (%)','F1 (%)','Khoảng 95%','IoU F1 (%)'],order(overview))+"""
<p>“Đúng” đếm các bộ ba khớp toàn bộ với nhãn chuẩn. P là tỷ lệ đúng trong số bộ dự đoán. R là tỷ lệ tìm thấy trong 959 bộ chuẩn. F1 là trung bình điều hòa của P và R. Khi dùng IoU, cả hai cụm từ phải có tỷ lệ giao trên hợp từ 0,5 trở lên và nhãn phải đúng.</p>
<p>Mỗi hàng đánh giá lại cùng tập câu, vì thế không cộng số bộ giữa các mô hình. Ensemble kết hợp PhoBERT với BARTpho. Heuristic là phương pháp dùng luật ở bảng chính Đợt A.</p>
<h2>2. Cách đọc khoảng tin cậy</h2><p>Mỗi lần lấy mẫu lại chọn 688 câu có hoàn lại rồi tính F1. Khoảng 95% lấy hai mốc 2,5% và 97,5% của 10.000 lần tính với seed 42. Đây là khoảng cho từng mô hình. Chênh lệch thứ hạng chưa phải kiểm định so sánh theo cặp.</p>""")]
pages.append(section(2,'Lỗi nào xuất hiện nhiều nhất?',"""
<aside>E1 đứng đầu ở cả tám mô hình. Với PhoBERT, nhóm này có <b>389 trên 767 sự kiện</b>, gồm 237 dự đoán thừa, 81 bộ bị bỏ sót và 71 trường hợp lệch ranh giới đối tượng.</aside>
<h2>3. Số sự kiện theo sáu nhóm lỗi</h2>"""+table(['Mô hình','E1','E2','E3','E4','E5','E6','Tổng'],order(errors))+"""
<p>Cộng sáu cột E1 đến E6 được tổng số sự kiện trong từng hàng. Một câu có thể có nhiều bộ ba. Một sự kiện có thể ghép một bộ dự đoán sai với một bộ chuẩn bị bỏ sót. Vì vậy tổng sự kiện không nhất thiết bằng 688 câu hay 959 bộ chuẩn.</p>
<h2>4. Ý nghĩa từng nhóm</h2>
<p><b>E1 · Đối tượng và bộ ba thừa hoặc thiếu.</b> Ví dụ ở câu đầu, PhoBERT lấy “kênh” thay cho “kênh Tẻ”. Nhóm này còn bao gồm các bộ thừa hoặc thiếu chưa ghép được với nhau.</p>
<p><b>E2 · Lệch nhẹ cụm mô tả.</b> Ở câu thứ hai, PhoBERT bỏ từ “nước” trong “nước dâng ngập mặt đường khoảng 20 - 30cm”. Đối tượng và sắc thái vẫn đúng.</p>
<p><b>E3 · Sai nhiều ở cụm mô tả.</b> Đối tượng trùng nhưng IoU cụm mô tả dưới 0,5. E3 cũng có thể xuất hiện trong câu không có dấu phẩy.</p>
<p><b>E4 · Ghép sai.</b> Mô hình nhận ra hai cụm đã có trong câu nhưng ghép nhầm địa điểm với mô tả của nơi khác.</p>
<p><b>E5 · Sai sắc thái.</b> Đối tượng đúng và mô tả khớp hoặc gần khớp, nhưng nhãn bị đổi.</p>
<p><b>E6 · Nhầm câu có hoặc không có bộ ba.</b> Mô hình bỏ hết thông tin cần lấy hoặc tạo bộ ba cho câu có nhãn chuẩn rỗng.</p>"""))
pages.append(section(3,'Câu dài và lớp ít mẫu ảnh hưởng ra sao?',"""
<h2>5. F1 khớp chính xác theo từng nhóm (%)</h2>"""+table(['Mô hình','NEG','NEU','POS','&lt; 40','≥ 40','Báo chí','MXH'],order(length))+"""
<p>Có 761 bộ NEG (tình trạng bất lợi), 132 NEU (thông tin trung tính, dự báo hoặc câu hỏi) và 66 POS (phục hồi hoặc giảm ngập), tổng cộng 959 bộ. Báo chí có 316 câu và mạng xã hội có 372 câu.</p>
<p>Ngưỡng 40 được dùng để mô tả độ dài toàn câu theo các đơn vị tách bằng khoảng trắng. Nhóm ngắn có 520 câu và nhóm dài có 168 câu. Đây là cách chia phục vụ phân tích, không phải ngưỡng vận hành.</p>
<aside>F1 nhóm câu dài thấp hơn ở cả tám mô hình. Với PhoBERT, F1 giảm từ 49,59% xuống 38,93%, tương ứng <b>10,66 điểm phần trăm</b>. Trong 66 bộ POS chuẩn, PhoBERT nhận diện đúng 21 bộ trên 74 dự đoán POS.</aside>
<h2>6. F1 theo độ dài cụm mô tả và dấu phẩy (%)</h2>"""+table(['Mô hình','1–2','3–4','5–7','8+','Không phẩy','Có phẩy'],order(detail))+"""
<p>Bốn cột đầu chia theo độ dài cụm mô tả với lần lượt 373, 299, 232 và 55 bộ chuẩn. Hai cột cuối chia toàn câu theo dấu phẩy với 142 câu không có và 546 câu có. Mỗi cách chia dùng lại tập gốc nên không cộng các tỷ lệ F1.</p>"""))
stats=read('stats.json')
aug=[]
for k,label in [('m1','M1 lọc'),('m2_short','M2 ngắn'),('m3','M3'),('m4','M4'),('m5','M5')]:
    info=stats[k];a=read('audit.json')[k]
    aug.append([label,info['n'],5504+info['n'],f"{info['ks']:.4f}".replace('.',','),a['audit']['errors'],a['audit']['review_records']-1677])
pages.append(section(4,'Dữ liệu tăng cường đang chờ duyệt',"""
<p>Chỉ bổ sung vào 5.504 câu huấn luyện. Tập phát triển và tập kiểm tra đều có 688 câu thật, được giữ nguyên từng byte. Mỗi phương pháp tạo một bộ riêng.</p>"""+table(['Bộ','Câu thêm','Tổng train','KS','Lỗi chỉ số','Câu thêm cần rà'],aug)+"""
<p>KS đo khoảng cách lớn nhất giữa hai phân phối tích lũy độ dài cụm mô tả, so phần bổ sung với dữ liệu huấn luyện thật. Mức yêu cầu là dưới 0,25. Cột cuối chỉ đếm câu bổ sung có cảnh báo từ công cụ kiểm tra, không đồng nghĩa với sai nhãn. Tập gốc có 1.677 câu được công cụ gắn cờ.</p>
<p><b>M1.</b> Bản chuyên gia gốc có 2.483 câu thêm, KS 0,2764. Bản lọc giảm bớt các câu tập trung ở độ dài 4, giữ lại nhiều cụm ngắn. Kết quả huấn luyện M1 cũ không đại diện cho bản lọc.</p>
<p><b>M2.</b> Nếu mọi cụm mới dài 3–6 đơn vị thì 0% dài tối đa 2, trong khi tập thật có 37,86%. Bản gốc đạt KS 0,3786. Biến thể trình duyệt cho phép thêm cụm dài 2, chẳng hạn “hết ngập”.</p>
<p><b>M3.</b> Đổi tên đường cùng độ dài, dùng PhoBERT dự đoán từ ngữ cảnh ngoài hai cụm. Mô hình được giới hạn trong các nhóm từ thay thế và được phép giữ từ ban đầu.</p>
<p><b>M4.</b> Viết câu mới từ cặp đối tượng và mô tả POS hoặc NEU có trong tập thật, giữ nguyên văn và nhãn. <b>M5.</b> Sinh 126 câu, bộ kiểm tra quy tắc giữ 124 câu, gồm 10 câu không có bộ ba. Đây là kiểm chứng tự động bằng quy tắc, chưa có lượt chấm bằng mô hình thứ hai.</p>
<aside>Phiếu duyệt gồm 100 câu mỗi phương pháp. Tỷ lệ chấp nhận được tính sau khi người duyệt xác nhận từng nhóm. M6 sẽ chọn các phương pháp theo điểm trên tập phát triển, không dùng điểm kiểm tra.</aside>"""))
style="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;color:#16314d;font:11pt/1.48 Arial;background:#edf1f5}section{width:210mm;min-height:296mm;background:white;padding:15mm 16mm;margin:0 auto 10px;break-after:page}section:last-child{break-after:auto}header{font-size:9pt;color:#52677d;font-weight:bold;border-bottom:2px solid #10766e;padding-bottom:9px}span,b{color:#006c62}em{float:right}h1{font-size:20pt;line-height:1.2}h2{font-size:13pt}aside{padding:11px 15px;background:#e6f5f0;border-left:4px solid #018572}table{border-collapse:collapse;width:100%;font-size:9.6pt}td,th{padding:5px 4px;text-align:center}th{background:#15395b;color:white}td:first-child,th:first-child{text-align:left;padding-left:8px}tr:nth-child(even){background:#f0f5f9}p{margin:10px 0}@media print{body,section{margin:0}*{-webkit-print-color-adjust:exact}}"""
(root/'Tong_hop_B1_B2.html').write_text('<!doctype html><html lang="vi"><meta charset="utf-8"><title>RadiNet · Bước 2.1 và 2.2</title><style>'+style+'</style>'+''.join(pages)+'</html>','utf8')
