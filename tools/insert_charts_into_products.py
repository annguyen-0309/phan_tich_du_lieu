from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'san_pham_moc_kiem_tra'; FIG=ROOT/'outputs'/'figures'

groups={
    '03_BaoCaoSucKhoeDuLieu_Moc1_PT10.docx': [('01_rating_distribution.png','Phân bố điểm đánh giá trong dữ liệu MovieLens 1M'),('02_genre_age_heatmap.png','Tỷ lệ thích theo nhóm tuổi và thể loại')],
    '04_PipelineTienXuLy_Moc1_PT10.docx': [('01_rating_distribution.png','Phân bố điểm trước khi tạo nhãn thích'),('02_genre_age_heatmap.png','Kiểm tra dữ liệu sau tổng quát hóa')],
    '05_LuatKetHop_Moc2_PT10.docx': [('03_top_liked_movies.png','Top phim được người dùng thích nhiều nhất'),('05_movie_graph.png','Đồ thị liên kết phim từ luật kết hợp')],
    '06_PhanLop_Moc3_PT10.docx': [('06_confusion_matrix.png','Ma trận nhầm lẫn của mô hình phân lớp'),('12_roc_curve.png','Đường ROC'),('13_precision_recall_curve.png','Đường Precision–Recall')],
    '07_PhanCum_DoThi_Dashboard_Moc4_PT10.docx': [('04_user_clusters.png','Phân cụm người dùng trên không gian SVD'),('11_cluster_elbow.png','Chọn số cụm bằng phương pháp elbow'),('05_movie_graph.png','Đồ thị phim và các liên kết nổi bật')],
}

plan=DOCS.parent/'KeHoachThucHien_PT10.docx'
if plan.exists():
    d=Document(plan)
    d.add_page_break(); p=d.add_paragraph(); r=p.add_run('PHỤ LỤC – BIỂU ĐỒ VÀ MINH CHỨNG SẢN PHẨM'); r.bold=True; r.font.size=Pt(14)
    for image,caption in [('01_rating_distribution.png','Phân bố điểm đánh giá'),('03_top_liked_movies.png','Top phim được thích'),('06_confusion_matrix.png','Ma trận nhầm lẫn'),('04_user_clusters.png','Phân cụm người dùng'),('05_movie_graph.png','Đồ thị phim'),('11_cluster_elbow.png','Biểu đồ elbow')]:
        p=d.add_paragraph(); p.alignment=1; p.add_run(caption).bold=True
        if (FIG/image).exists():
            p=d.add_paragraph(); p.alignment=1; p.add_run().add_picture(str(FIG/image),width=Cm(15))
    d.save(plan)

for name, images in groups.items():
    path=DOCS/name; d=Document(path)
    d.add_page_break(); p=d.add_paragraph(); r=p.add_run('PHỤ LỤC BIỂU ĐỒ MINH CHỨNG'); r.bold=True; r.font.size=Pt(14)
    for image,caption in images:
        p=d.add_paragraph(); p.alignment=1; p.add_run(caption).bold=True
        if (FIG/image).exists():
            p=d.add_paragraph(); p.alignment=1; p.add_run().add_picture(str(FIG/image),width=Cm(15))
        else:
            d.add_paragraph(f'Không tìm thấy tệp {image}.')
    d.save(path)
print('Charts inserted into product documents.')
