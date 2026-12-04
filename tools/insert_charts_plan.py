from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt
ROOT=Path(__file__).resolve().parents[1]
plan=ROOT/'KeHoachThucHien_PT10.docx'; fig=ROOT/'outputs'/'figures'
d=Document(plan); d.add_page_break(); p=d.add_paragraph(); r=p.add_run('PHỤ LỤC – BIỂU ĐỒ VÀ MINH CHỨNG SẢN PHẨM'); r.bold=True; r.font.size=Pt(14)
for image,caption in [('01_rating_distribution.png','Phân bố điểm đánh giá'),('03_top_liked_movies.png','Top phim được thích'),('06_confusion_matrix.png','Ma trận nhầm lẫn'),('04_user_clusters.png','Phân cụm người dùng'),('05_movie_graph.png','Đồ thị phim'),('11_cluster_elbow.png','Biểu đồ elbow')]:
    p=d.add_paragraph(); p.alignment=1; p.add_run(caption).bold=True
    p=d.add_paragraph(); p.alignment=1; p.add_run().add_picture(str(fig/image),width=Cm(15))
d.save(plan); print('updated')
