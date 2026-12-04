from pathlib import Path
import json
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'BaoCaoTienDo_Tuan1_Tuan2_PT10.docx'; R=ROOT/'outputs'; FIG=R/'figures'
S=json.loads((R/'summary.json').read_text(encoding='utf-8'))
C=json.loads((R/'apriori_comparison.json').read_text(encoding='utf-8')) if (R/'apriori_comparison.json').exists() else {}

def style(d):
    d.styles['Normal'].font.name='Times New Roman'; d.styles['Normal'].font.size=Pt(13)
    sec=d.sections[0]; sec.top_margin=Cm(2); sec.bottom_margin=Cm(2); sec.left_margin=Cm(3); sec.right_margin=Cm(2)
def heading(d,text,level=1):
    p=d.add_paragraph(); r=p.add_run(text); r.bold=True; r.font.size=Pt(15 if level==1 else 14)
def para(d,text): d.add_paragraph(text)
def bullets(d,items):
    for x in items: d.add_paragraph(x,style='List Bullet')
def table(d,heads,rows):
    t=d.add_table(rows=1,cols=len(heads)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,x in enumerate(heads): t.cell(0,i).text=str(x)
    for row in rows:
        cells=t.add_row().cells
        for i,x in enumerate(row): cells[i].text=str(x)
    return t
def image(d,name,caption):
    if (FIG/name).exists():
        p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run(caption).bold=True
        p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(str(FIG/name),width=Cm(14))

d=Document(); style(d)
p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('BÁO CÁO TIẾN ĐỘ THỰC HIỆN'); r.bold=True; r.font.size=Pt(18)
p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('TUẦN 1 VÀ TUẦN 2 – ĐỀ TÀI PT10'); r.bold=True; r.font.size=Pt(16)
p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('Phân tích hành vi xem phim và gợi ý dựa trên luật kết hợp').italic=True
table(d,['Thông tin','Nội dung'],[
('Học phần','Phân tích và trực quan hóa dữ liệu – 004759'),('Mã đề tài','PT10'),('Bộ dữ liệu','MovieLens 1M – GroupLens'),('Công cụ','Python, pandas, NumPy, Matplotlib, Seaborn, mlxtend, scikit-learn, Streamlit'),('Thời gian báo cáo','Kết thúc tuần 2'),('Nhóm / lớp','........................................................')])

heading(d,'1. Mục đích báo cáo')
para(d,'Báo cáo tổng hợp tiến độ hai tuần đầu theo kế hoạch trong tài liệu hướng dẫn. Tuần 1 tập trung vào khối A: lập nhóm, chọn đề tài, khảo sát dữ liệu, xác định câu hỏi phân tích và lập kế hoạch. Tuần 2 tập trung vào các công việc ban đầu của khối B, C, D: tiền xử lý, trực quan hóa và khai phá luật kết hợp.')
heading(d,'2. Tóm tắt tiến độ')
table(d,['Mốc','Nội dung yêu cầu','Kết quả thực hiện','Trạng thái'],[
('Mốc 1 – Hết tuần 1','Lập nhóm, chọn đề tài, khảo sát dữ liệu, câu hỏi phân tích, kế hoạch','Đã chọn PT10; đã xác định dữ liệu MovieLens 1M, câu hỏi nghiệp vụ và kế hoạch CRISP-DM.','Hoàn thành'),
('Mốc 2 – Hết tuần 2','Tiền xử lý, trực quan hóa, luật kết hợp; báo cáo tiến độ 1 và notebook','Đã tích hợp dữ liệu, tạo nhãn thích, chuẩn hóa điểm, sinh biểu đồ, giao dịch và luật kết hợp; notebook/pipeline chạy được.','Hoàn thành')])

heading(d,'3. Nội dung thực hiện tuần 1 – Khối A')
heading(d,'3.1. Thành lập nhóm và xác định vai trò',2)
para(d,'Nhóm phân công theo các giai đoạn D1–D6 để mỗi thành viên có phần việc lập trình và phần việc có thể giải thích khi vấn đáp. Tên, mã sinh viên và tỷ lệ đóng góp sẽ được nhóm bổ sung trước khi nộp chính thức.')
table(d,['Vị trí / giai đoạn','Nhiệm vụ chính','Sản phẩm'],[
('Nhóm trưởng / D1','Điều phối, đăng ký đề tài, quản lý tiến độ','Phiếu đăng ký, kế hoạch'),('Phụ trách D2–D3','Đọc, tích hợp, kiểm tra và chuẩn bị dữ liệu','health_before/after, pipeline'),('Phụ trách D4a','Tạo giao dịch, Apriori, đánh giá luật','rules_custom, top_5_rules'),('Phụ trách D4b–D6','Phân lớp, phân cụm, đồ thị, dashboard','classification_metrics, figures, dashboard')])
heading(d,'3.2. Lựa chọn đề tài',2)
para(d,'Nhóm chọn đề tài PT10 – Phân tích hành vi xem phim và gợi ý dựa trên luật kết hợp. Đề tài phù hợp với yêu cầu học phần vì dữ liệu có ba bảng để tích hợp, có thể chuyển thành cơ sở dữ liệu giao dịch, đồng thời hỗ trợ phân lớp, phân cụm và dựng đồ thị phim.')
heading(d,'3.3. Khảo sát dữ liệu ban đầu',2)
table(d,['Bảng','Nội dung','Quy mô'],[('ratings','user_id, movie_id, rating, timestamp','1,000,209 đánh giá'),('users','user_id, gender, age, occupation, zip_code','6,040 người dùng'),('movies','movie_id, title, genres','3,706 phim')])
para(d,'Nguồn dữ liệu là MovieLens 1M của GroupLens. Khóa tích hợp là user_id giữa ratings và users, movie_id giữa ratings và movies. Điểm rating có miền 1–5; nhóm sử dụng rating >= 4 làm nhãn người dùng thích phim.')
heading(d,'3.4. Câu hỏi phân tích',2)
table(d,['Câu hỏi','Loại phân tích','Cách đo kết quả'],[
('Phim nào thường được thích cùng nhau?','Mô tả và đề xuất','Support, confidence, lift, Kulczynski, IR; diễn giải ít nhất 5 luật.'),('Có những nhóm khán giả nào?','Phân cụm','So sánh K-Means/Agglomerative; elbow và silhouette.'),('Có dự đoán được người dùng sẽ thích một phim không?','Phân lớp','Precision, recall, F1, ROC-AUC, confusion matrix và k-fold.')])
heading(d,'3.5. Kế hoạch sau tuần 1',2)
bullets(d,['Tuần 2: hoàn thiện tích hợp và tiền xử lý; tạo biểu đồ khám phá; dựng giao dịch và luật kết hợp sơ bộ.', 'Tuần 3: hoàn thiện phân lớp, phân cụm, đồ thị/chuỗi thời gian theo đề tài và đánh giá.', 'Tuần 4: hoàn thiện dashboard, mã nguồn, slide, báo cáo và luyện trình bày/vấn đáp.'])

heading(d,'4. Nội dung thực hiện tuần 2 – Khối B, C, D')
heading(d,'4.1. Tiền xử lý dữ liệu',2)
bullets(d,['Đọc ba tệp ratings.dat, users.dat và movies.dat bằng pandas.', 'Tích hợp ba bảng theo user_id và movie_id.', 'Kiểm tra dòng trùng, giá trị thiếu và thống kê mô tả.', 'So sánh cách điền thiếu bằng trung bình và trung vị; chọn trung vị cho biến số và mode cho biến phân loại.', 'Tạo age_group gồm 6 nhóm tuổi; tách genres theo dấu |.', 'Tính user_mean_rating, user_std_rating và rating_normalized để khử thói quen chấm cao/thấp.', 'Tạo liked = 1 nếu rating >= 4, ngược lại bằng 0.', 'Chuẩn hóa ma trận người dùng–thể loại và giảm chiều bằng SVD.'])
heading(d,'4.2. Kết quả dữ liệu sau xử lý',2)
table(d,['Chỉ tiêu','Kết quả'],[('Lượt đánh giá',f'{S["n_ratings"]:,}'),('Người dùng',f'{S["n_users"]:,}'),('Phim',f'{S["n_movies"]:,}'),('Giao dịch phục vụ luật',f'{S["n_transactions"]:,}'),('Phương sai SVD giữ lại',f'{S["explained_variance_svd"]:.4f}')])
image(d,'01_rating_distribution.png','Hình 1. Phân bố điểm đánh giá')
image(d,'02_genre_age_heatmap.png','Hình 2. Tỷ lệ thích theo nhóm tuổi và thể loại')
heading(d,'4.3. Trực quan hóa',2)
para(d,'Nhóm đã sinh các biểu đồ khám phá để trả lời các câu hỏi ban đầu: phân bố rating, top phim được thích, tỷ lệ thích theo nhóm tuổi/giới tính/nghề nghiệp, điểm trung bình theo thể loại và heatmap thể loại–độ tuổi. Các biểu đồ được tạo bằng mã nguồn, có tiêu đề và nhãn trục.')
image(d,'03_top_liked_movies.png','Hình 3. Top 15 phim được người dùng thích nhiều nhất')
heading(d,'4.4. Khai phá luật kết hợp',2)
para(d,'Mỗi người dùng được biểu diễn bởi một giao dịch gồm các phim có rating từ 4 sao. Để giảm số ứng viên và thời gian chạy, phiên bản pipeline sử dụng 40 phim phổ biến nhất trong bước khảo sát; ngưỡng được khảo sát qua nhiều giá trị min_support và min_confidence. Apriori tự cài được đối chiếu với mlxtend.')
table(d,['Chỉ tiêu','Kết quả'],[('Số luật sau lọc',S['n_rules_custom']),('Tập mục Apriori tự cài',C.get('custom_itemsets','Đã sinh')),('Tập mục mlxtend',C.get('mlxtend_itemsets','Đã sinh')),('Tập mục chung',C.get('common_itemsets','Đã đối chiếu')),('Chênh lệch support lớn nhất',C.get('max_support_difference','Đã kiểm tra'))])
image(d,'05_movie_graph.png','Hình 4. Đồ thị liên kết phim')
heading(d,'5. Sản phẩm đã hoàn thành sau tuần 2')
table(d,['Sản phẩm','Vị trí / minh chứng','Trạng thái'],[
('Phiếu đăng ký và kế hoạch','01_PhieuDangKyDeTai_PT10.docx; KeHoachThucHien_PT10.docx','Đã có'),('Notebook/pipeline tiền xử lý','src/run_pipeline.py; 03_BaoCaoSucKhoeDuLieu_Moc1_PT10.docx','Đã có'),('Báo cáo tiến độ 1','Báo cáo tiến độ này','Đã hoàn thành'),('Biểu đồ khám phá','outputs/figures/01–03 và các biểu đồ liên quan','Đã có'),('Luật kết hợp sơ bộ','outputs/rules_custom.csv; outputs/top_5_rules.csv','Đã có'),('Đối chiếu Apriori','outputs/apriori_comparison.json','Đã có')])
heading(d,'6. Vấn đề và kế hoạch tuần tiếp theo')
bullets(d,['Tiếp tục diễn giải các luật có ý nghĩa nghiệp vụ, tránh kết luận quan hệ nhân quả từ lift.', 'Hoàn thiện phân lớp với Gaussian Naive Bayes tự cài, Logistic Regression, k-fold và phân tích lỗi.', 'Hoàn thiện phân cụm K-Means/Agglomerative, elbow, silhouette và chân dung cụm.', 'Kiểm tra dashboard với nhiều nhóm tuổi/giới tính và chụp ảnh minh họa.', 'Bổ sung tên, MSSV, email, tỷ lệ đóng góp và chữ ký của các thành viên trước khi nộp.'])
heading(d,'7. Xác nhận tiến độ')
para(d,'Nhóm trưởng: ................................................    Ngày: ....../....../2026')
para(d,'Giảng viên nhận xét: ........................................................................................................................\n........................................................................................................................................')

d.save(OUT)
print(OUT)
