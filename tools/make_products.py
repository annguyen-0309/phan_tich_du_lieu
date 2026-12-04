from pathlib import Path
import json
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'san_pham_moc_kiem_tra'; OUT.mkdir(exist_ok=True)
R=ROOT/'outputs'
S=json.loads((R/'summary.json').read_text(encoding='utf-8'))
H=json.loads((R/'health_before.json').read_text(encoding='utf-8'))
A=json.loads((R/'health_after.json').read_text(encoding='utf-8'))
C=json.loads((R/'apriori_comparison.json').read_text(encoding='utf-8'))
M=json.loads((R/'classification_metrics.json').read_text(encoding='utf-8'))

def new(title):
    d=Document(); sec=d.sections[0]; sec.top_margin=Cm(2); sec.bottom_margin=Cm(2); sec.left_margin=Cm(3); sec.right_margin=Cm(2)
    d.styles['Normal'].font.name='Times New Roman'; d.styles['Normal'].font.size=Pt(13)
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run(title); r.bold=True; r.font.size=Pt(16)
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('Đề tài PT10 – Phân tích hành vi xem phim và gợi ý dựa trên luật kết hợp').bold=True
    return d
def h(d,x):
    p=d.add_paragraph(); r=p.add_run(x); r.bold=True; r.font.size=Pt(14)
def text(d,x): d.add_paragraph(x)
def bullets(d,items):
    for x in items: d.add_paragraph(x,style='List Bullet')
def table(d,heads,rows):
    t=d.add_table(rows=1,cols=len(heads)); t.style='Table Grid'
    for i,x in enumerate(heads): t.cell(0,i).text=str(x)
    for row in rows:
        cells=t.add_row().cells
        for i,x in enumerate(row): cells[i].text=str(x)

# 01 Phieu dang ky
d=new('PHIẾU ĐĂNG KÝ ĐỀ TÀI BÁO CÁO CHUYÊN ĐỀ')
table(d,['Mục','Thông tin'],[('Học phần','Phân tích và trực quan hóa dữ liệu – 004759'),('Mã đề tài','PT10'),('Tên đề tài','Phân tích hành vi xem phim và gợi ý dựa trên luật kết hợp'),('Lớp / Nhóm','................................................'),('Nhóm trưởng','................................................'),('Thành viên','1. ................  2. ................  3. ................  4. ................'),('Dashboard','Streamlit'),('Dữ liệu','MovieLens 1M – GroupLens')])
h(d,'Mô tả đề tài'); text(d,'Phân tích các phim thường được người dùng thích cùng nhau, phân khúc người dùng và dự đoán khả năng người dùng thích một phim.'); text(d,'Nhóm trưởng ký: ....................................    Ngày: ....../....../2026')
d.save(OUT/'01_PhieuDangKyDeTai_PT10.docx')

# 02 De cuong
d=new('ĐỀ CƯƠNG ĐỀ TÀI PT10')
h(d,'Bối cảnh'); text(d,'Một dịch vụ xem phim muốn cải thiện gợi ý dựa trên hành vi đánh giá. Nhóm sử dụng MovieLens 1M để tìm phim thường được thích cùng nhau, nhận diện nhóm khán giả và dự đoán người dùng thích phim.')
h(d,'Câu hỏi nghiệp vụ và tiêu chí'); table(d,['Câu hỏi','Tiêu chí'],[('Phim nào thường được thích cùng nhau?','Ít nhất 5 luật có lift > 1; dùng Kulczynski và IR.'),('Có những nhóm khán giả nào?','So sánh K-Means và phân cụm phân cấp; có elbow và silhouette.'),('Có dự đoán được người dùng thích phim không?','Ít nhất 2 mô hình; có precision, recall, F1, ROC-AUC và k-fold.')])
h(d,'Dữ liệu và phương pháp'); text(d,f'MovieLens 1M có {S["n_ratings"]:,} đánh giá, {S["n_users"]:,} người dùng và {S["n_movies"]:,} phim. Nhóm tích hợp ratings, users, movies; tạo giao dịch từ phim được đánh giá từ 4 sao; chuẩn hóa điểm theo người dùng; dùng Apriori, phân lớp, phân cụm và đồ thị phim.')
h(d,'Sản phẩm'); bullets(d,['Mã nguồn chạy lại được và requirements.txt.','Bảng kết quả CSV/JSON, 13 biểu đồ PNG và dashboard Streamlit.','Các minh chứng Mốc 1, Mốc 2, Mốc 3 và Mốc 4 trong thư mục này.'])
d.save(OUT/'02_DeCuong_2Trang_PT10.docx')

# 03 Health
d=new('BÁO CÁO SỨC KHỎE DỮ LIỆU BAN ĐẦU – MỐC 1')
table(d,['Bảng','Số dòng'],[('Ratings',H['ratings_rows']),('Users',H['users_rows']),('Movies',H['movies_rows']),('Trùng sau tích hợp',H['duplicates'])])
h(d,'Đối chiếu sau xử lý'); table(d,['Chỉ tiêu','Trước','Sau'],[('Số dòng',H['ratings_rows'],A['rows']),('Trùng theo khóa đánh giá',H['duplicates'],A['duplicates']),('Thiếu dữ liệu','Xem health_before.json','Xem health_after.json'),('Chuẩn hóa điểm','Chưa có','Đã có theo từng user')])
h(d,'Quyết định xử lý'); bullets(d,['Tích hợp theo user_id và movie_id.','So sánh điền trung bình/trung vị; chọn trung vị cho số và mode cho biến phân loại.','Tạo liked = 1 nếu rating >= 4.','Tổng quát hóa tuổi, tách thể loại và giảm chiều bằng SVD.'])
text(d,'Tệp minh chứng: outputs/health_before.json, outputs/health_after.json, outputs/missing_strategy_comparison.json, outputs/descriptive_statistics.csv, outputs/numeric_correlation.csv.')
d.save(OUT/'03_BaoCaoSucKhoeDuLieu_Moc1_PT10.docx')

# 04 Pipeline
d=new('PIPELINE TIỀN XỬ LÝ – MỐC 1')
h(d,'Lệnh chạy'); text(d,'cd D:\\ptdl\\cuoiki\npython -m pip install -r requirements.txt\npython src\\run_pipeline.py')
h(d,'Các bước'); bullets(d,['Đọc và tích hợp ba bảng MovieLens 1M.','Kiểm tra thiếu, trùng và thống kê mô tả.','So sánh hai chiến lược điền thiếu.','Chuẩn hóa điểm theo từng người dùng.','Tạo nhãn thích, nhóm tuổi, thể loại và ma trận người dùng–thể loại.','Giảm chiều bằng SVD.'])
text(d,'Mã nguồn: src/run_pipeline.py. Kết quả: outputs/health_before.json và outputs/health_after.json.')
d.save(OUT/'04_PipelineTienXuLy_Moc1_PT10.docx')

# 05 Rules
d=new('LUẬT KẾT HỢP ĐÃ ĐÁNH GIÁ – MỐC 2')
table(d,['Chỉ tiêu','Kết quả'],[('Số giao dịch',S['n_transactions']),('Số luật sau lọc',S['n_rules_custom']),('Apriori tự cài',C['custom_itemsets']),('mlxtend',C['mlxtend_itemsets']),('Tập mục chung',C['common_itemsets']),('Chênh lệch support lớn nhất',C['max_support_difference'])])
h(d,'Tiêu chí đạt'); bullets(d,['Apriori tự cài khớp mlxtend.','Có khảo sát min_support/min_confidence.','Có support, confidence, lift, Kulczynski và IR.','Có 5 luật nổi bật trong top_5_rules.csv.'])
text(d,'Tệp: src/apriori_custom.py, outputs/apriori_comparison.json, outputs/rule_threshold_survey.csv, outputs/rules_custom.csv, outputs/top_5_rules.csv.')
d.save(OUT/'05_LuatKetHop_Moc2_PT10.docx')

# 06 Classification
d=new('KẾT QUẢ PHÂN LỚP – MỐC 3')
h(d,'Mô hình'); bullets(d,['Decision Stump tự cài.','Gaussian Naive Bayes tự cài trong src/classifier_custom.py.','Logistic Regression đối chiếu.','Stratified 5-fold, precision, recall, F1, ROC-AUC, confusion matrix, ROC và PR.'])
h(d,'Kết quả k-fold'); table(d,['Độ đo','Giá trị'],[(k,v) for k,v in M.get('five_fold_cv',{}).items()])
text(d,'Tệp: outputs/classification_metrics.json và outputs/figures/06_confusion_matrix.png, 12_roc_curve.png, 13_precision_recall_curve.png.')
d.save(OUT/'06_PhanLop_Moc3_PT10.docx')

# 07 Clustering dashboard
d=new('PHÂN CỤM, ĐỒ THỊ VÀ DASHBOARD – MỐC 4')
table(d,['Chỉ tiêu','Kết quả'],[('Thuật toán tốt nhất',S.get('best_cluster_algorithm','K-Means')),('Số cụm',S['best_k']),('Silhouette',round(S['best_silhouette'],4)),('Phương sai SVD giữ lại',round(S['explained_variance_svd'],4)),('Số biểu đồ',13)])
h(d,'Sản phẩm bàn giao'); bullets(d,['K-Means và Agglomerative Clustering; cluster_scores.csv.','Đồ thị phim và movie_centrality.csv.','Dashboard dashboard/app.py, tiếng Việt và có bộ lọc động.','13 biểu đồ trong outputs/figures/.'])
text(d,'Lệnh chạy dashboard: streamlit run dashboard\\app.py')
d.save(OUT/'07_PhanCum_DoThi_Dashboard_Moc4_PT10.docx')

print(OUT)
