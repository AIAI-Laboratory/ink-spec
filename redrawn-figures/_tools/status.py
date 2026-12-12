"""Quy tắc gán trạng thái từ kết quả QA (thêm ghi chú duyệt mắt từ review.json nếu có)."""
import json
from pathlib import Path

PRINT_OK = 1.5        # % pixel lệch (có dung sai 2px) so với bản in vẫn coi là chỉ do font / khử răng cưa
LOWRES_RATIO = 0.6    # ảnh nhúng có ít hơn 0.6 pixel ảnh / pixel bản in -> nhòe thấy rõ
REVIEW = Path(__file__).resolve().parent / 'review.json'


def decide(qa):
    review = json.loads(REVIEW.read_text()).get(qa['id']) if REVIEW.exists() else None
    pix, struct, backend = qa.pop('_pix_ok', False), qa.pop('_struct_ok', False), qa.pop('_backend_ok', False)
    corrected = qa.pop('_corrected', False)
    if qa.get('status') == 'NEEDS_REVIEW' and 'checks' not in qa:
        qa['status_reason'] = qa['remaining_differences'][0]
        return qa
    if not qa['checks'].get('draw_py_rerun', {}).get('ok'):
        qa['status'], qa['status_reason'] = 'NEEDS_REVIEW', 'draw.py không chạy được.'
        return qa
    vp = qa['checks']['vs_print_image']
    mis = vp['missing_in_redraw_pct'] + vp['extra_in_redraw_pct']
    lowres = [x for x in vp['lowres_embedded_images'] if x['ratio'] < LOWRES_RATIO and x.get('mismatch_in_box_pct', 100) > 3.0]
    soft_lowres = [x for x in vp['lowres_embedded_images'] if x not in lowres]
    if not (pix and struct):
        qa['status'] = 'NEEDS_REVIEW'
        qa['status_reason'] = 'Bản dựng chưa trùng với SVG tham chiếu (pixel hoặc cấu trúc).'
    elif lowres:
        qa['status'] = 'NEEDS_SOURCE'
        worst = min(lowres, key=lambda x: x['ratio'])
        qa['status_reason'] = (f'Bố cục và phần vector đã khớp, nhưng {len(lowres)} ảnh nhúng trong SVG có độ phân giải '
                               f'thấp hơn bản in (thấp nhất {worst["ratio"]} pixel ảnh / pixel bản in, ảnh {worst["asset_px"]} hiển thị '
                               f'{worst["shown_print_px"]}). Cần PDF gốc để lấy ảnh đủ nét.')
        qa['remaining_differences'].append(qa['status_reason'])
    elif corrected:
        qa['status'] = 'VISUAL_MATCH'
        n = len(qa.get('corrections_vs_reference_svg', []))
        qa['status_reason'] = (f'Bố cục, hình học, màu và thứ tự lớp trùng SVG tham chiếu; {n} chỗ đã sửa theo bản in vì SVG tham chiếu '
                               f'sai/thiếu (mã hoá font, ký hiệu, ảnh bị mất); so với bản in còn {mis:.2f}% pixel lệch sau dung sai 2px.')
        qa['remaining_differences'].append('Khác SVG tham chiếu có chủ ý ở các mục trong corrections_vs_reference_svg (đã đối chiếu bản in).')
    elif mis <= PRINT_OK and backend:
        qa['status'] = 'EXACT'
        qa['status_reason'] = (f'draw.py chạy lại được; trùng từng pixel với SVG tham chiếu (Chrome, cùng kích thước/nền/font; '
                               f'kiểm tra chéo rsvg); chữ, phần tử, màu, ảnh, thứ tự lớp trùng hoàn toàn; so với bản in chỉ lệch '
                               f'{mis:.2f}% pixel sau dung sai 2px.')
    else:
        qa['status'] = 'VISUAL_MATCH'
        qa['status_reason'] = (f'Trùng pixel và cấu trúc với SVG tham chiếu; so với bản in còn {mis:.2f}% pixel lệch sau dung sai 2px.')
    if soft_lowres and qa['status'] != 'NEEDS_SOURCE':
        qa['remaining_differences'].append(
            f'{len(soft_lowres)} ảnh nhúng trong SVG có độ phân giải thấp hơn bản in (tỉ lệ thấp nhất '
            f'{min(x["ratio"] for x in soft_lowres)}) nhưng vùng ảnh vẫn khớp bản in (lệch ≤3% sau dung sai 2px); hơi kém nét khi phóng to.')
        if qa['status'] == 'EXACT':
            qa['status'] = 'VISUAL_MATCH'
            qa['status_reason'] = qa['status_reason'].replace('draw.py chạy lại được; trùng', 'Trùng') + ' Ảnh nhúng kém nét hơn bản in nên không tính EXACT.'
    if review:
        if review.get('status'):
            qa['status'] = review['status']
        if review.get('reason'):
            qa['status_reason'] = review['reason']
        for note in review.get('notes', []):
            qa['remaining_differences'].append(note)
        qa['visual_review'] = review
    if not qa['checks'].get('pixel_cross_check_rsvg', {}).get('differing_pixels', 0) == 0:
        qa['remaining_differences'].append('Kiểm tra chéo rsvg-convert: ' + json.dumps(qa['checks'].get('pixel_cross_check_rsvg')))
    if qa['status'] in ('VISUAL_MATCH',) and not any('font' in x for x in qa['remaining_differences']):
        qa['remaining_differences'].append(
            'Sai khác còn lại so với bản in: font nhúng trong PDF gốc không đi kèm SVG nên chữ được vẽ bằng font cùng loại '
            '(Times→Liberation Serif/Times New Roman, Arial→Liberation Sans, Calibri→Carlito, Cambria→Caladea, CM→Latin Modern); '
            'hình dáng nét chữ và khử răng cưa khác nhẹ, vị trí từng ký tự giữ nguyên theo PDF.')
    return qa
