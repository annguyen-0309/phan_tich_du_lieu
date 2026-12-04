from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'KeHoachThucHien_PT10_BAN_MOI.docx'

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)

def set_cell_text(cell, text, bold=False):
    cell.text = ''
    p = cell.paragraphs[0]
    run = p.add_run(str(text))
    run.bold = bold
    run.font.name = 'Times New Roman'
    run.font.size = Pt(11)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

doc = Document()
section = doc.sections[0]
section.top_margin = Cm(2)
section.bottom_margin = Cm(2)
section.left_margin = Cm(3)
section.right_margin = Cm(2)

styles = doc.styles
styles['Normal'].font.name = 'Times New Roman'
styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
styles['Normal'].font.size = Pt(13)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('KẾ HOẠCH THỰC HIỆN ĐỀ TÀI')
r.bold = True; r.font.name = 'Times New Roman'; r.font.size = Pt(16)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('PT10 – PHÂN TÍCH HÀNH VI XEM PHIM VÀ GỢI Ý DỰA TRÊN LUẬT KẾT HỢP')
r.bold = True; r.font.name = 'Times New Roman'; r.font.size = Pt(14)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('BẢN CẬP NHẬT: KÈM DANH MỤC SẢN PHẨM VÀ MỐC KIỂM TRA')
r.bold = True; r.font.name = 'Times New Roman'; r.font.size = Pt(12)

info = doc.add_table(rows=4, cols=2)
info.alignment = WD_TABLE_ALIGNMENT.CENTER
info.style = 'Table Grid'
info_data = [
    ('Học phần', 'Phân tích và trực quan hóa dữ liệu – Mã học phần 004759'),
    ('Mã đề tài', 'PT10'),
    ('Bộ dữ liệu', 'MovieLens 1M – GroupLens'),
    ('Thời gian thực hiện', '15 tuần theo kế hoạch học kỳ'),
]
for i, row in enumerate(info_data):
    set_cell_text(info.cell(i,0), row[0], True); shade(info.cell(i,0), 'D9EAF7')
    set_cell_text(info.cell(i,1), row[1])

doc.add_paragraph()
p = doc.add_paragraph()
r = p.add_run('1. Mục tiêu thực hiện')
r.bold = True; r.font.size = Pt(14)
for text in [
    'Hoàn thành quy trình CRISP-DM từ hiểu nghiệp vụ, hiểu dữ liệu, chuẩn bị dữ liệu đến đánh giá và triển khai.',
    'Phân tích các phim thường được người dùng thích cùng nhau bằng Apriori tự cài và đối chiếu với mlxtend.',
    'Xây dựng mô hình phân lớp, phân cụm người dùng và đồ thị phim; tạo dashboard tương tác.',
    'Chuẩn bị đầy đủ mã nguồn chạy lại được, dữ liệu/đầu ra phân tích và nội dung phục vụ báo cáo chuyên đề.'
]:
    doc.add_paragraph(text, style='List Bullet')

p = doc.add_paragraph()
r = p.add_run('2. Kế hoạch theo tuần')
r.bold = True; r.font.size = Pt(14)

headers = ['Tuần', 'Nội dung học / giai đoạn', 'Công việc của nhóm PT10', 'Sản phẩm / mốc kiểm tra']
rows = [
    ('1–2', 'Chương 1: Tổng quan; D1', 'Lập nhóm, đăng ký PT10; xác định bối cảnh dịch vụ xem phim, người dùng kết quả và 3 câu hỏi nghiệp vụ.', 'Phiếu đăng ký đề tài; phân công sơ bộ.'),
    ('3', 'D1 – Hiểu nghiệp vụ', 'Chốt câu hỏi: phim thích cùng nhau, nhóm khán giả, dự đoán người dùng thích phim. Xác định tiêu chí thành công và kế hoạch CRISP-DM.', 'Đề cương 2 trang gồm bối cảnh, câu hỏi, dữ liệu và tiêu chí đánh giá.'),
    ('4', 'Chương 2.1 – D2', 'Tải MovieLens 1M; đọc 3 bảng ratings, users, movies; kiểm tra nguồn, cấu trúc, kiểu dữ liệu, thang đo, thiếu và trùng.', 'Báo cáo sức khỏe dữ liệu ban đầu.'),
    ('5–6', 'Chương 2.2–2.4 – D3', 'Tích hợp 3 bảng; xử lý thiếu/trùng; tổng quát hóa tuổi và thể loại; chuẩn hóa điểm theo người dùng; tạo nhãn thích; giảm chiều bằng SVD.', 'Pipeline tiền xử lý chạy được; bảng sức khỏe trước/sau.'),
    ('7', 'Kết thúc D2–D3', 'Kiểm tra lại dữ liệu sau xử lý, ghi lý do từng quyết định và lưu dữ liệu/đầu ra trung gian.', 'Mốc 1: báo cáo sức khỏe dữ liệu và pipeline tiền xử lý.'),
    ('8–9', 'Chương 3 – D4a', 'Tạo giao dịch phim người dùng thích; tự cài Apriori; khảo sát min_support/min_confidence; tính lift, Kulczynski và IR.', 'Bảng tập mục phổ biến và luật kết hợp; kết quả khảo sát ngưỡng.'),
    ('10', 'Kết thúc D4a', 'Đối chiếu Apriori tự cài với mlxtend; chọn ít nhất 5 luật có ý nghĩa; chuẩn bị biểu đồ mạng phim.', 'Mốc 2: luật kết hợp đã đánh giá.'),
    ('11–12', 'Chương 4 – D4b', 'Tạo đặc trưng người dùng–phim; chia train/test đúng quy trình; chạy Decision Stump, Naive Bayes tự cài và Logistic Regression; dùng k-fold.', 'Kết quả precision, recall, F1, ROC-AUC; ma trận nhầm lẫn và ROC/PR.'),
    ('13', 'Kết thúc D4b', 'Phân tích lỗi, so sánh mô hình và kiểm tra nguy cơ rò rỉ dữ liệu.', 'Mốc 3: kết quả phân lớp/dự đoán.'),
    ('14', 'Chương 5 – D4c', 'Phân cụm người dùng theo thể loại bằng K-Means và phân cụm phân cấp; chọn k bằng elbow/silhouette; dựng đồ thị phim và centrality.', 'Bảng điểm cụm, chân dung cụm, đồ thị phim.'),
    ('15', 'D5–D6: Đánh giá và triển khai', 'Tổng hợp 13 biểu đồ; hoàn thiện dashboard có bộ lọc; trả lời câu hỏi nghiệp vụ; viết khuyến nghị, hạn chế và kiểm tra mã chạy lại.', 'Bản thảo nội dung; dashboard; mã nguồn và dữ liệu đầu ra hoàn chỉnh.'),
    ('Trước thi', 'Hoàn thiện sản phẩm', 'Rà soát README, requirements, nguồn dữ liệu, phân công, khai báo AI; luyện trình bày và chạy minh họa.', 'Nộp sản phẩm chính thức chậm nhất 7 ngày trước buổi thi.'),
]
table = doc.add_table(rows=1, cols=4)
table.style = 'Table Grid'; table.alignment = WD_TABLE_ALIGNMENT.CENTER
for j, h in enumerate(headers):
    set_cell_text(table.cell(0,j), h, True); shade(table.cell(0,j), '1F4E78')
    for run in table.cell(0,j).paragraphs[0].runs: run.font.color.rgb = __import__('docx').shared.RGBColor(255,255,255)
for row in rows:
    cells = table.add_row().cells
    for j, value in enumerate(row): set_cell_text(cells[j], value)

doc.add_paragraph()
p = doc.add_paragraph()
r = p.add_run('3. Phân công gợi ý')
r.bold = True; r.font.size = Pt(14)
assign = doc.add_table(rows=1, cols=4); assign.style = 'Table Grid'; assign.alignment = WD_TABLE_ALIGNMENT.CENTER
for j,h in enumerate(['Thành viên', 'Giai đoạn chính', 'Nhiệm vụ', 'Sản phẩm phụ trách']):
    set_cell_text(assign.cell(0,j),h,True); shade(assign.cell(0,j),'D9EAF7')
for row in [
    ('Thành viên 1', 'D1–D3', 'Nghiệp vụ, tải/tích hợp và làm sạch dữ liệu', 'Health report, tiền xử lý'),
    ('Thành viên 2', 'D4a', 'Apriori tự cài, khảo sát ngưỡng, đánh giá luật', 'Rules, đối chiếu mlxtend'),
    ('Thành viên 3', 'D4b', 'Phân lớp và đánh giá mô hình', 'Naive Bayes tự cài, k-fold, ROC/PR'),
    ('Thành viên 4', 'D4c–D6', 'Phân cụm, đồ thị, dashboard và tích hợp', 'Clustering, graph, Streamlit'),
]:
    cells=assign.add_row().cells
    for j,value in enumerate(row): set_cell_text(cells[j],value)

doc.add_paragraph()
p = doc.add_paragraph()
r = p.add_run('4. Danh sách kiểm tra trước khi nộp')
r.bold = True; r.font.size = Pt(14)
for text in [
    'Đủ 3 câu hỏi nghiệp vụ và tiêu chí thành công định lượng.',
    'Có health_before, health_after và giải thích quyết định tiền xử lý.',
    'Apriori tự cài khớp mlxtend; có lift, Kulczynski, IR và ít nhất 5 luật được diễn giải.',
    'Có ít nhất 2 mô hình phân lớp, Naive Bayes tự cài, k-fold và các độ đo phù hợp.',
    'Có K-Means, phân cụm phân cấp, elbow, silhouette và đồ thị phim.',
    'Có tối thiểu 10 biểu đồ lập trình và dashboard một màn hình có bộ lọc.',
    'Mã nguồn chạy lại từ đầu; README, requirements và khai báo sử dụng AI đầy đủ.'
]:
    doc.add_paragraph(text, style='List Bullet')

doc.add_page_break()
p = doc.add_paragraph()
r = p.add_run('5. Danh mục sản phẩm cần bàn giao')
r.bold = True; r.font.size = Pt(14)
products = [
    ('Mã nguồn pipeline', 'src/run_pipeline.py', 'Chạy toàn bộ D1–D6 từ đầu đến cuối.'),
    ('Thuật toán Apriori tự cài', 'src/apriori_custom.py', 'Sinh tập mục phổ biến và luật kết hợp.'),
    ('Thuật toán phân lớp tự cài', 'src/classifier_custom.py', 'Decision Stump và Gaussian Naive Bayes tự cài.'),
    ('Dashboard', 'dashboard/app.py', 'Dashboard Streamlit tiếng Việt, có bộ lọc động.'),
    ('Dữ liệu gốc', 'data/raw/ml-1m.zip', 'MovieLens 1M từ GroupLens.'),
    ('Kết quả tiền xử lý', 'outputs/health_before.json; outputs/health_after.json', 'Sức khỏe dữ liệu trước và sau xử lý.'),
    ('Kết quả luật', 'outputs/rules_custom.csv; outputs/top_5_rules.csv', 'Luật tự cài và 5 luật nổi bật.'),
    ('Đối chiếu thuật toán', 'outputs/apriori_comparison.json', 'So sánh Apriori tự cài với mlxtend.'),
    ('Kết quả phân lớp', 'outputs/classification_metrics.json', 'Naive Bayes, Logistic Regression, k-fold, ROC-AUC.'),
    ('Kết quả phân cụm/đồ thị', 'outputs/cluster_scores.csv; outputs/movie_centrality.csv', 'Elbow, silhouette, cụm và phim trung tâm.'),
    ('Biểu đồ', 'outputs/figures/', 'Tối thiểu 10 biểu đồ PNG; hiện có 13 biểu đồ.'),
    ('Hướng dẫn chạy', 'README.md; requirements.txt', 'Môi trường và lệnh chạy lại dự án.'),
]
product_table=doc.add_table(rows=1, cols=3); product_table.style='Table Grid'; product_table.alignment=WD_TABLE_ALIGNMENT.CENTER
for j,h in enumerate(['Sản phẩm','Đường dẫn','Nội dung / mục đích']):
    set_cell_text(product_table.cell(0,j),h,True); shade(product_table.cell(0,j),'1F4E78')
    for run in product_table.cell(0,j).paragraphs[0].runs: run.font.color.rgb = __import__('docx').shared.RGBColor(255,255,255)
for row in products:
    cells=product_table.add_row().cells
    for j,value in enumerate(row): set_cell_text(cells[j],value)

p = doc.add_paragraph()
r = p.add_run('6. Bảng mốc kiểm tra và tiêu chí nghiệm thu')
r.bold = True; r.font.size = Pt(14)
checks = [
    ('Mốc 1 – Tuần 7', 'D2–D3', 'health_before/after; thiếu, trùng, chuyển hóa, chuẩn hóa, SVD', 'Đã thực hiện', 'Chạy pipeline và kiểm tra 2 file health.'),
    ('Mốc 2 – Tuần 10', 'D4a', 'Apriori tự cài, mlxtend, khảo sát ngưỡng, lift/Kulczynski/IR', 'Đã thực hiện', 'apriori_comparison.json phải có only_custom=0, only_mlxtend=0.'),
    ('Mốc 3 – Tuần 13', 'D4b', 'Naive Bayes tự cài, Logistic Regression, k-fold, ROC/PR', 'Đã thực hiện', 'classification_metrics.json có custom_gaussian_nb và five_fold_cv.'),
    ('Mốc 4 – Tuần 15', 'D4c–D6', 'K-Means, phân cấp, elbow, silhouette, đồ thị, dashboard', 'Đã thực hiện', 'cluster_scores.csv, 13 PNG và dashboard Streamlit.'),
    ('Trước ngày thi', 'Hoàn thiện', 'README, requirements, phân công, khai báo AI, luyện trình bày', 'Cần nhóm bổ sung', 'Kiểm tra máy khác/Google Colab và đóng gói file nộp.'),
]
check_table=doc.add_table(rows=1, cols=5); check_table.style='Table Grid'; check_table.alignment=WD_TABLE_ALIGNMENT.CENTER
for j,h in enumerate(['Mốc','Giai đoạn','Nội dung kiểm tra','Trạng thái','Cách xác nhận']):
    set_cell_text(check_table.cell(0,j),h,True); shade(check_table.cell(0,j),'D9EAF7')
for row in checks:
    cells=check_table.add_row().cells
    for j,value in enumerate(row): set_cell_text(cells[j],value)

doc.save(OUT)
print(OUT)
