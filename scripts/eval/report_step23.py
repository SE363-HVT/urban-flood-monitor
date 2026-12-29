"""Generate the 3-page Vietnamese comparison and a scalable copy of Figure 2."""
from scripts.eval.phase_b_step23 import *
from html import escape
import shutil
audit=check()
reports=[load(out/(m+'.json')) for m in models]
rs=[v for r in reports for v in (r['reference_analysis'],r)]
def f(n):return ('%.2f'%n).replace('.',',')
def tbl(header,rows):
    return '<table><thead><tr>'+''.join('<th>'+str(s)+'</th>' for s in header)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'
def block(n,title,subtitle,body):
    return f'<section><header>RADI<span>NET</span>　 /　 NGHIÊN CỨU THỰC NGHIỆM <b>ĐỢT B　·　2.3</b></header><h1>{title}</h1><p class="sub">{subtitle}</p>{body}<footer>SE363　 /　 Phân tích lỗi trích xuất bộ ba　 ·　 29.12.2026<b>0{n}　 /　 03</b></footer></section>'
def h(s):return '<h2>'+s+'</h2>'
def note(s):return '<aside>'+s+'</aside>'
def p(s):return '<p>'+s+'</p>'
def figure():
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 393" width="1040" height="393" style="font-family:Segoe UI,Arial,sans-serif"><rect width="1040" height="393" fill="#f3f7fa"/>']
    def txt(x,y,s,size=18,color='#153454',anchor='middle',weight=500):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>')
    txt(25,32,'Strict F1 (%)',19,anchor='start',weight=700)
    for i,(color,lab) in enumerate([('#466898','M0 · Dữ liệu thật'),('#007867','M6 · Tăng cường')]):
        x=565+i*225
        svg.append(f'<rect x="{x}" y="17" width="19" height="17" rx="3" fill="{color}"/>')
        txt(x+26,32,lab,18,anchor='start')
    bins=list(rs[0]['opinion_length_curve'])+['sentence_no_comma','sentence_has_comma']
    labels=['1–2','3–4','5–7','8+','Không có','Có']
    for j,model in enumerate(models.values()):
        offset=520*j
        txt(offset+260,71,model,23,weight=700)
        for tick in [0,20,40,60]:
            y=309-tick*3.35
            svg.append(f'<path d="M{offset+40} {y}h462" stroke="#c3d1de"/>')
            txt(offset+31,y+5,tick,15,anchor='end')
        for i,tag in enumerate(bins):
            center=offset+76+72*i+24*(i>=4)+14*(i==5)
            txt(center,333,labels[i],15,weight=600)
            for idx,color in enumerate(['#466898','#007867']):
                r=rs[2*j+idx]
                v=r['opinion_length_curve'][tag]['strict']['f1'] if i<4 else r['comma_analysis']['by_sentence'][tag]['triplet_strict']['f1']
                x=center+(idx-.5)*32
                height=v*3.35
                svg.append(f'<rect x="{x-14}" y="{309-height}" width="28" height="{height}" fill="{color}" rx="2"/>')
                txt(x,303-height,('%.1f'%v).replace('.',','),13,color,weight=700)
        txt(offset+167,372,'Độ dài cụm mô tả (token)',17)
        txt(offset+426,372,'Dấu phẩy trong câu',16)
        svg.append(f'<path d="M{offset+336} 93v249" stroke="#91aabd" stroke-dasharray="4 4"/>')
    return ''.join(svg)+'</svg>'
css="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;background:#dce4eb;color:#173653;font:14px/1.45 'Segoe UI',Arial,sans-serif;font-variant-numeric:tabular-nums}section{width:210mm;height:297mm;position:relative;margin:8mm auto;padding:12mm 14mm;background:white;break-after:page}section:last-child{break-after:auto}header,footer{font-weight:600;letter-spacing:1px;font-size:12px;color:#46617b}header{border-bottom:2px solid #127c72;padding-bottom:10px}header span,h2{color:#007365}header b,footer b{float:right}footer{position:absolute;bottom:10mm;left:14mm;right:14mm;border-top:1px solid #ccdae1;padding-top:8px;letter-spacing:.3px}h1{font-size:27px;margin:13px 0 5px;line-height:1.25}h2{font-size:17px;margin:14px 0 6px}p{margin:6px 0}.sub{color:#456079;margin-bottom:12px}table{width:100%;border-collapse:collapse;font-size:13px}td,th{text-align:center;padding:5px 5px;border-bottom:1px solid #d8e3ea}td:first-child,th:first-child{text-align:left;padding-left:9px}th{background:#183c5c;color:white;font-weight:600}tr:nth-child(even){background:#f1f6f9}aside{margin:12px 0;padding:10px 13px;background:#e5f5ee;border-left:4px solid #007867}svg{width:100%;height:auto;display:block;margin:8px 0}.small{font-size:12.5px;color:#435971}.mat{display:grid;grid-template-columns:1fr 1fr;gap:8px 15px}.mat h3{margin:0 0 2px;font-size:14px}.mat td,.mat th{padding:4px}.mat td:first-child{font-weight:600}td.neg{color:#a23c18} section:nth-child(2) svg{width:87%;margin:5px auto}section:nth-child(n+2) td,section:nth-child(n+2) th{padding-top:3px;padding-bottom:3px}section:nth-child(n+2) p{line-height:1.36}section:nth-child(n+2) h2{margin-top:10px}section:nth-child(n+2) aside{margin:8px 0} @media print{body{background:white;print-color-adjust:exact;-webkit-print-color-adjust:exact}section{margin:0}}"""
a=p('Mỗi bộ ba gồm địa điểm, cụm mô tả và loại nhãn. Một dự đoán chỉ được tính đúng khi khớp chính xác cả ba thành phần. M0 dùng 5.504 câu thật. M6 giữ các câu này và thêm 1.651 câu cho PhoBERT hoặc 2.752 câu cho BARTpho. Cấu hình được chọn theo điểm trên tập phát triển.')
a+=h('Kết quả trên cùng 688 câu kiểm tra, gồm 959 bộ ba chuẩn')
labels=['PhoBERT · M0','PhoBERT · M6','BARTpho · M0','BARTpho · M6']
rows=[]
for label,r in zip(labels,rs):
    t=r['overall']['triplet_strict']
    rows.append([label,t['tp'],959-t['tp'],t['pred']-t['tp'],f(t['precision']),f(t['recall']),f(t['f1'])])
a+=tbl(['Mô hình','Đúng','Bỏ sót','Dự đoán sai','Precision %','Recall %','F1 %'],rows)
a+=p('Precision là tỷ lệ đúng trong số dự đoán. Recall là tỷ lệ tìm được trong 959 bộ ba chuẩn. F1 là trung bình điều hòa của hai tỷ lệ. Số đúng cộng số bỏ sót luôn bằng 959.')
a+=h('Bảng 7 · Số sự kiện lỗi theo nhóm')
def counts(n):
    return [r['error_taxonomy_e1_e6']['buckets'][n]['error_events'] if n else r['error_taxonomy_e1_e6']['total_error_events'] for r in rs]
def delta(c):
    return [c[0],c[1],f'{c[1]-c[0]:+d}',c[2],c[3],f'{c[3]-c[2]:+d}']
desc=['Địa điểm sai, thiếu hoặc dư bộ ba','Cụm mô tả lệch nhẹ','Cụm mô tả lệch nhiều','Ghép sai địa điểm và mô tả','Nhầm loại nhãn','Một bên không có bộ ba']
a+=tbl(['Nhóm lỗi','Pho M0','Pho M6','Thay đổi','BART M0','BART M6','Thay đổi'],[[n+' · '+s,*delta(counts(n))] for n,s in zip(names,desc)]+[['<b>Tổng sự kiện</b>',*delta(counts(None))]])
a+=p('Thay đổi = M6 trừ M0. Số âm nghĩa là ít lỗi hơn. Một sự kiện có thể gồm một bộ ba bị bỏ sót và một dự đoán sai. Vì vậy không cộng hai cột này để tính tổng sự kiện. Một câu có thể có nhiều sự kiện.')
a+=note('<b>PhoBERT giảm 88 sự kiện (11,47%), BARTpho giảm 63 (7,99%).</b> E1 giảm mạnh nhất ở cả hai mô hình. Với PhoBERT, số bộ ba dự đoán sai giảm 132 nhưng số bỏ sót tăng 14. BARTpho giảm 57 dự đoán sai và tìm đúng thêm 14 bộ ba.')
a+=h('Khi mô hình trả về danh sách rỗng')
a+=p('E6 gồm hai hướng. PhoBERT bỏ sót toàn bộ nội dung cần trích xuất ở 52 → 69 câu, tương ứng 76 → 101 bộ ba. BARTpho tăng từ 16 → 26 câu, tương ứng 21 → 34 bộ ba. Ở chiều ngược lại, dự đoán thừa trên câu không có nhãn giảm từ 38 → 29 bộ ba ở PhoBERT và 52 → 24 ở BARTpho.')
a+=p('Vì vậy, mức giảm 15 sự kiện E6 của BARTpho đến từ việc giảm 28 dự đoán thừa, trong khi số bộ ba bị bỏ sót ở nhóm này tăng 13.')
page1=block(1,'Thay đổi lỗi sau khi tăng cường dữ liệu','PhoBERT dùng M6 Top 3 ở tỷ lệ 30%. BARTpho dùng M6 Top 2 ở tỷ lệ 50%.',a)
svg=figure()
(out/'Hinh_2.svg').write_text(svg,'utf8')
a=h('Hình 2 · F1 theo số token trong cụm mô tả và dấu phẩy trong câu')+svg
a+=p('Bốn nhóm độ dài lần lượt có 373, 299, 232 và 55 bộ ba chuẩn, tổng cộng 959. Token là đơn vị tách bằng khoảng trắng. Độ dài tính riêng cho cụm chuẩn và cụm dự đoán. Hai cột cuối phân nhóm 688 câu theo việc có dấu phẩy ở bất kỳ vị trí nào trong câu.')
a+=note('Cả hai mô hình tăng F1 ở cả bốn nhóm độ dài. BARTpho tăng rõ nhất ở nhóm 5–7 token, từ 27,94% lên 32,49%. Cụm từ 8 token trở lên vẫn khó nhất, với F1 sau tăng cường đạt 25,00% ở PhoBERT và 18,18% ở BARTpho.')
a+=h('Bảng 8a · Strict F1 theo đặc điểm câu và nguồn đăng (%)')
rows=[]
for group,keys in [
 ('comma',[('sentence_no_comma','Không có dấu phẩy'),('sentence_has_comma','Có dấu phẩy')]),
 ('by_source_group',[('news','Báo chí'),('social','Mạng xã hội')]),
 ('by_platform',[('facebook','Mạng xã hội · Facebook'),('tiktok','Mạng xã hội · TikTok'),('youtube','Mạng xã hội · YouTube')]),
 ('by_prefix_doc_fallback',[('prefix_doc_fallback','Có thêm tiền tố'),('non_prefix_organic','Giữ nguyên đầu câu')])]:
    for k,label in keys:
        v=[(r['comma_analysis']['by_sentence'] if group=='comma' else r['provenance_slices'][group])[k] for r in rs]
        rows.append([label,v[0]['n_sentences'],*[f(q['triplet_strict']['f1']) for q in v]])
a+=tbl(['Nhóm','Số câu','Pho M0','Pho M6','BART M0','BART M6'],rows)
a+=p('Mỗi cách chia xét lại cùng 688 câu. Có 316 câu báo chí và 372 câu mạng xã hội, trong đó 227 + 138 + 7 = 372. Tiền tố là phần văn bản được bổ sung vào đầu câu. Chỉ có 7 câu YouTube nên điểm của nhóm này dễ thay đổi khi thêm một câu.')
a+=h('Dấu phẩy nằm trong câu hay trong cụm mô tả?')
a+=p('Trong 546 câu có dấu phẩy, PhoBERT tăng từ 44,63% lên 48,01% và BARTpho tăng từ 39,11% lên 41,77%. Riêng ở 142 câu không có dấu phẩy, PhoBERT giảm 6,00 điểm phần trăm. Chỉ 4 trong 959 cụm mô tả chuẩn chứa dấu phẩy bên trong. Không thể quy mọi lỗi E3 cho dấu phẩy.')
page2=block(2,'Nhóm câu nào thay đổi nhiều nhất?','Điểm càng cao, mô hình càng trích xuất chính xác cả ba thành phần.',a)
a=h('Bảng 8b · Nhãn chuẩn theo hàng, nhãn dự đoán theo cột')
a+='<div class="mat">'
pol=['NEG','NEU','POS']
for label,r in zip(labels,rs):
    matrix=r['polarity_confusion_matrix_3x3']
    n=sum(sum(v.values()) for v in matrix.values())
    a+=f'<div><h3>{label}　·　{n} cặp</h3>'+tbl(['Chuẩn',*pol],[[i,*[('<b>'+str(matrix[i][j])+'</b>') if i==j else matrix[i][j] for j in pol]] for i in pol])+'</div>'
a+='</div>'
a+=p('NEG chỉ tình trạng bất lợi, NEU chỉ thông tin trung tính, dự báo hoặc câu hỏi, POS chỉ tình trạng cải thiện hoặc giải pháp. Ma trận gồm các cặp khớp chính xác và các cặp E2, E5 có địa điểm trùng khớp, độ giao trên hợp (IoU) của cụm mô tả từ 0,5. IoU là số vị trí từ chung chia cho số vị trí thuộc ít nhất một trong hai cụm.')
a+=p('Mỗi cặp được tính một lần. Các ô ngoài đường chéo cộng lại bằng số lỗi E5. Có 66 bộ ba POS chuẩn. PhoBERT tìm đúng 21 → 15 bộ theo tiêu chí nghiêm ngặt, F1 giảm 30,00% → 25,00%. BARTpho tìm đúng 14 → 13 bộ nhưng số dự đoán POS giảm từ 85 xuống 74, F1 gần như giữ nguyên ở 18,54% → 18,57%.')
a+=h('Bảng 8c · Ví dụ lỗi thực tế sau tăng cường của PhoBERT')
a+=tbl(['Mã','Dòng test','Nhãn chuẩn và dự đoán'],[
 ['E1',1,'Bỏ sót “kênh Tẻ → dâng nhanh → NEG” trong câu có nhiều bộ ba.'],
 ['E2',1,'Đường Trần Xuân Soạn · “ngập” được mở rộng thành “ngập nhiều”.'],
 ['E3',4,'“chật vật qua những đoạn ngập nước” bị rút thành “ngập nước”.'],
 ['E4',82,'“tràn qua đê chắn” bị ghép với Thanh Đa thay vì sông Sài Gòn.'],
 ['E5',15,'“ngập mưa” mang nhãn NEU, mô hình trả về “ngập” với nhãn NEG.'],
 ['E6',9,'Câu có “TP. HCM → tăng nguy cơ ngập → NEU” nhưng dự đoán rỗng.']])
a+=p('Số dòng bắt đầu từ 1. E2 giữ đúng địa điểm và loại nhãn, IoU cụm mô tả từ 0,5 nhưng không trùng hoàn toàn. E3 giữ đúng địa điểm và có IoU dưới 0,5 sau khi xét lỗi ghép cặp.')
a+=h('Mức thay đổi F1 trên cùng tập kiểm tra')
a+=tbl(['Mô hình','Chênh lệch (điểm %)','Khoảng tin cậy 95%','p hai phía'],[['PhoBERT','+2,06','−0,94 đến +5,06','0,1696'],['BARTpho','+2,42','−0,63 đến +5,52','0,1154']])
a+=p('Lấy mẫu lại 10.000 lần theo cặp câu, seed 42. Chênh lệch tính trước khi làm tròn. Cả hai khoảng đều chứa 0 nên phép đo chưa phân biệt được mức tăng F1 với dao động do lấy mẫu ở ngưỡng 5%.')
page3=block(3,'Đối chiếu nhãn và các trường hợp sai','Một cặp chỉ vào ma trận khi mô hình nhận đúng địa điểm và mô tả đủ gần với nhãn chuẩn.',a)
page='<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><title>RadiNet · Phân tích lỗi trước và sau tăng cường</title><style>'+css+'</style><body>'+page1+page2+page3+'</body></html>'
src=out/'Bao_cao_2_3.html'
src.write_text(page,'utf8')
if '--pdf' in sys.argv:
    browser=shutil.which('google-chrome') or shutil.which('chromium') or r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        pdf=Path(td)/'report.pdf'
        subprocess.run([browser,'--headless','--no-first-run','--disable-gpu','--disable-extensions','--user-data-dir='+td+'/profile','--no-pdf-header-footer','--print-to-pdf='+str(pdf),src.resolve().as_uri()],check=True,timeout=55,capture_output=True)
        shutil.copyfile(pdf,src.with_suffix('.pdf'))
