# redrawn-figures

Các hình sơ đồ kiến trúc được dựng lại dưới dạng SVG có thể chỉnh sửa. Mỗi hình có một chương trình Python độc lập.
Phạm vi gồm 305 hình đã chốt trong danh mục ứng viên. [So sánh 305 hình](compare.html).

## Cấu trúc

```
<id>/draw.py                 chương trình dựng hình, chạy độc lập
<id>/fig.svg|pdf|png         kết quả (PNG 300 dpi; PDF vector, đúng khổ pt của hình gốc)
<id>/assets/                 chỉ các vùng hình gốc vốn là ảnh raster (ảnh chụp, render, heatmap…)
<id>/qa.json                 kết quả kiểm tra: nguồn đã dùng, các phép so, chỗ đã sửa, sai khác còn lại
<id>/qa_compare_print.png    trên: bản in · giữa: bản dựng · dưới: vùng lệch (xanh = thiếu, đỏ = thừa)
<id>/qa_overlay_vs_print.png chồng lớp bản in / bản dựng
<id>/qa_diff_vs_reference_svg.png  pixel khác so với SVG tham chiếu (đỏ)
progress.json                trạng thái theo id (dùng để chạy tiếp)
report.json                  tổng hợp theo trạng thái
_tools/                      công cụ dựng + QA (transpile.py, qa_batch.py, run_batch.py, status.py, fonts.py, overrides/)
```

## Sửa một hình

Mở `<id>/draw.py`. Phần đầu file gồm:

- `CANVAS`: khổ và viewBox (1 đơn vị = 1 pt như trang PDF).
- `PALETTE`: mọi màu tô và màu nét. Đổi một mã màu thì mọi phần tử dùng màu đó đổi theo.
- `FONTS`: chồng font của từng khối chữ. Tên font gốc trong PDF đứng đầu, sau đó là font cùng metric.
- `LABELS`: nội dung từng dòng chữ. Nếu đổi độ dài một nhãn, chữ sẽ được đặt từ điểm đầu dòng.

`build()` dựng các khối, đường nối, mũi tên, chữ và ký hiệu theo đúng thứ tự lớp, transform và vùng cắt của hình gốc.
Chạy `python3 draw.py` để ghi ra fig.svg, fig.pdf và fig.png.

Renderer được dùng theo thứ tự: Chrome/Chromium qua `playwright` (khớp bản in nhất; bản giao được render bằng cách này),
sau đó `rsvg-convert`, `cairosvg`, rồi `pymupdf`. PyMuPDF bỏ qua nét đứt (`stroke-dasharray`) và vị trí từng ký tự,
nên chỉ dùng khi không có renderer nào khác. Lưu ý: điều này cũng đúng với cách xuất PDF/PNG trong draw.py mẫu.

## Trạng thái

- **EXACT**: draw.py chạy lại được. Bản dựng trùng từng pixel với SVG tham chiếu khi render cùng điều kiện
  (Chrome, cùng kích thước pixel với bản in, nền trắng, cùng chồng font), và kiểm tra chéo bằng rsvg-convert cũng trùng.
  Chữ, số phần tử, màu, ảnh nhúng, thứ tự lớp và thuộc tính trùng hoàn toàn. Hình đã được duyệt bằng mắt với bản in
  và lệch so với bản in không quá 1,5% pixel (dung sai 2 px).
- **VISUAL_MATCH**: bố cục và hình học trùng SVG tham chiếu, nhưng có chỗ khác có chủ ý để khớp bản in.
  Thường là SVG trích từ PDF bị sai mã font (chỉ số, ký hiệu toán, chữ ghép ft/ti, dấu mũ/ngã), thiếu ảnh raster
  hoặc có ảnh nhúng kém nét. Mỗi chỗ sửa được ghi trong `qa.json → corrections_vs_reference_svg`;
  file sửa nằm ở `_tools/overrides/<id>.json`.
- **Hình chỉ có ảnh raster (229 hình, nguồn `anh-lon/` trong catalog mới)**: không có vector gốc nên không thể EXACT.
  `_tools/raster2svg.py` dựng lại: chữ OCR hai lượt và chỉ thành `<text>` khi vẽ lại khớp từng ký tự với ảnh gốc;
  khối/đường/mũi tên/ký hiệu vector hoá theo lớp màu (path/rect, nền chuyển màu thành linearGradient);
  vùng ảnh chụp/render nhúng nguyên trạng. QA so với ảnh tham chiếu ở cùng kích thước: lệch nét (dung sai 2px)
  và lệch màu/vùng (ảnh làm mờ σ=2). VISUAL_MATCH khi lệch nét ≤3% và lệch màu ≤0,8% không có vùng lệch tập trung;
  còn lại NEEDS_REVIEW kèm toạ độ vùng lệch.
  Ảnh so sánh: `qa_compare_reference.png`, `qa_overlay_vs_reference.png`.

## Chạy lại / chạy tiếp

```
python3 _tools/run_batch.py            # hình có SVG
python3 _tools/run_raster.py --redo    # hình chỉ có ảnh raster
python3 _tools/run_batch.py --redo --ids <id1>,<id2>
```

Cần: Python 3, `pymupdf`, `pillow`, `numpy`, `opencv-python`, `scikit-image`, `vtracer`, `pytesseract` + tesseract, `playwright` + Chrome, `rsvg-convert`.
