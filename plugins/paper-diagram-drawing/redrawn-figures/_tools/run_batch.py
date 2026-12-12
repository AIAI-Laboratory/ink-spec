"""Chạy dựng + QA theo lô, lưu tiến độ sau mỗi hình để có thể chạy tiếp.

python3 run_batch.py [--batch-size 20] [--redo] [--ids id1,id2]
"""
import argparse, json, sys, time, traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qa_batch as Q  # noqa: E402
from status import decide  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--batch-size', type=int, default=20)
ap.add_argument('--redo', action='store_true')
ap.add_argument('--ids', default='')
args = ap.parse_args()

catalog = json.loads((Q.REF / 'catalog.json').read_text())
items = {i['id']: i for i in catalog}
todo = [item['id'] for item in catalog if item['svg']]
if args.ids:
    requested = [ident.strip() for ident in args.ids.split(',') if ident.strip()]
    unavailable = set(requested) - set(todo)
    if unavailable:
        ap.error(f"No SVG reference for: {', '.join(sorted(unavailable))}")
    todo = requested
prog = Q.load_progress()
if not args.redo:
    todo = [x for x in todo if prog.get(x, {}).get('status') not in ('EXACT', 'VISUAL_MATCH', 'NEEDS_REVIEW', 'NEEDS_SOURCE')
            or not (Q.ROOT / x / 'qa.json').exists()]
print(len(todo), 'hình cần xử lý')

chrome = Q.Chrome()
for b0 in range(0, len(todo), args.batch_size):
    batch = todo[b0:b0 + args.batch_size]
    t0 = time.time()
    for fid in batch:
        try:
            qa = Q.process(fid, items[fid], chrome)
        except Exception as e:
            qa = dict(id=fid, status='NEEDS_REVIEW', remaining_differences=['Lỗi khi dựng/kiểm tra: ' + repr(e)[:300]],
                      trace=traceback.format_exc()[-1500:])
        raw = dict(qa)
        decide(qa)
        (Q.ROOT / fid).mkdir(exist_ok=True)
        (Q.ROOT / fid / 'qa.json').write_text(json.dumps(qa, ensure_ascii=False, indent=2))
        (Q.ROOT / '_tools' / '_raw').mkdir(exist_ok=True)
        (Q.ROOT / '_tools' / '_raw' / f'{fid}.json').write_text(json.dumps(raw, ensure_ascii=False, default=str))
        prog[fid] = dict(status=qa['status'], reason=qa.get('status_reason', ''), qa=f'{fid}/qa.json',
                         updated=qa.get('checked_at'))
        Q.save_progress(prog)
        print(fid, qa['status'], qa.get('status_reason', '')[:120], flush=True)
    print(f'--- lô {b0 // args.batch_size + 1}: {len(batch)} hình, {time.time() - t0:.0f}s', flush=True)
chrome.close()
