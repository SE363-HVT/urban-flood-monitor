"""Phase B, group approval and automated QA. No individual human votes inferred."""
from scripts.dataset.phase_b_release import *
from scripts.dataset.phase_b_pack import rowtext
import re
from collections import Counter
def reason(n,row):
 s=row['text']
 if re.search(r'Ảnh\s*:|Video\s*:|©|nguồn\s*:|phóng viên|Báo (Tuổi|Tiền)|Dân trí|VietNamNet|vnexpress|tài khoản|tiểu thương.*nói| - Tuổi Trẻ| - Thanh Niên|ghi nhận của|theo lời',s,re.I):return 'Dễ gán sai phát ngôn hoặc nguồn tin có thật'
 if re.search(r'Cơm mưa|tưd khi|nhiều con đường [A-ZĐ]|Trận mưa lớn vào ngày hôm qua|đường này.*đường |ảnh hưởng của bão',s):return 'Câu bị lỗi hoặc không nhất quán sau thay thế'
 if n=='m2_short' and re.search('tìm ra|xác nhận|kết hợp.*khô ráo|hình ảnh|cảnh khu|đã.*trở lại.*lịch sử',s,re.I):return 'Ngữ cảnh còn mô tả sự kiện cũ'
 return ''

dest=work/'gpu_pilot'
def pilot():
    key=load(work/'review_key.json')
    if key['version']!='cdf75a6de13a7f86':raise ValueError('Unexpected approval version')
    pools={};summary={}
    for n in names:
        path=work/(n+'.json')
        assert digest(path)==key['hashes'][n]
        raw=load(path)
        ids=set(key['ids'][n])
        assert len(ids)==100
        excluded={f'{n}-{i}':reason(n,r) for i,r in enumerate(raw,1) if reason(n,r)}
        pools[n]=[r for i,r in enumerate(raw,1) if f'{n}-{i}' not in excluded]
        summary[n]=dict(original=len(raw),retained=len(pools[n]),ks=ks(pools[n]),auto_retained_in_sample=100-len(ids.intersection(excluded)),excluded=excluded)
    return pools,summary
def build():
    if dest.exists():raise FileExistsError(dest)
    pools,summary=pilot()
    with tempfile.TemporaryDirectory(dir=work) as temp:
        root=Path(temp)/'gpu_pilot'
        root.mkdir()
        for n,rows in pools.items():
            meta=package(n,rows,root)
            meta.update(status='PILOT_GROUP_APPROVAL_ONLY',individual_human_rate=None)
            dump(root/('aste_v2_aug_'+n)/'split_metadata.json',meta)
            dump(root/(n+'.json'),rows)
        dump(root/'qa.json',dict(sample_version='cdf75a6de13a7f86',approval='Thuận accepted suggestions collectively after a preliminary review. No item-level human vote recorded.',human_accept_rate=None,methods=summary))
        root.rename(dest)
def mix(dev,out):
    if out.exists():raise FileExistsError(out)
    pools,summary=pilot()
    for n,rows in pools.items():
        p=dest/('aste_v2_aug_'+n)
        assert load(dest/(n+'.json'))==rows
        assert (p/'train_triplets.txt').read_text('utf8').splitlines()[5504:]==[rowtext(r) for r in rows]
        for file,h in load(p/'split_metadata.json')['files_sha256'].items():
            assert digest(p/file)==h
    order,scores=rank(pools,dev,['phobert_base_v2','bartpho_syllable'])
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root=Path(tmp)/'m6'
        root.mkdir()
        trials={}
        for name,status,rows in mixes(pools,order):
            trials[name]=status
            if 'blocked' not in status:
                package(name,rows,root)
                dump(root/(name+'.json'),rows)
        dump(root/'selection.json',dict(order=order,scores=scores,trials=trials))
        root.rename(out)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--dev-dir',type=Path)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.dev_dir and args.out:mix(args.dev_dir,args.out)
    elif args.dev_dir or args.out:parser.error('Need both --dev-dir and --out')
    else:build()
