"""Bảng ánh xạ (mapping) dịch dữ liệu Olist sang tiếng Việt cho tầng ETL."""

import pandas as pd

# 73 danh mục sản phẩm (71 từ product_category_name_translation.csv
# + 2 danh mục có trong olist_products_dataset.csv nhưng thiếu bản dịch gốc)
PRODUCT_CATEGORY_VI: dict[str, str] = {
    "agro_industria_e_comercio": "Nông nghiệp, Công nghiệp & Thương mại",
    "alimentos": "Thực phẩm",
    "alimentos_bebidas": "Thực phẩm & Đồ uống",
    "artes": "Nghệ thuật",
    "artes_e_artesanato": "Thủ công mỹ nghệ",
    "artigos_de_festas": "Đồ trang trí tiệc",
    "artigos_de_natal": "Đồ trang trí Giáng sinh",
    "audio": "Thiết bị âm thanh",
    "automotivo": "Ô tô & Xe máy",
    "bebes": "Mẹ & Bé",
    "bebidas": "Đồ uống",
    "beleza_saude": "Sức khỏe & Làm đẹp",
    "brinquedos": "Đồ chơi",
    "cama_mesa_banho": "Chăn ga gối đệm & Phòng tắm",
    "casa_conforto": "Tiện nghi gia đình",
    "casa_conforto_2": "Tiện nghi gia đình (Nhóm 2)",
    "casa_construcao": "Nhà cửa & Xây dựng",
    "cds_dvds_musicais": "CD & DVD âm nhạc",
    "cine_foto": "Máy ảnh & Quay phim",
    "climatizacao": "Điều hòa & Thiết bị làm mát",
    "consoles_games": "Máy chơi game & Trò chơi",
    "construcao_ferramentas_construcao": "Vật liệu & Dụng cụ xây dựng",
    "construcao_ferramentas_ferramentas": "Dụng cụ cầm tay & Sửa chữa",
    "construcao_ferramentas_iluminacao": "Thiết bị chiếu sáng & Xây dựng",
    "construcao_ferramentas_jardim": "Dụng cụ xây dựng & Sân vườn",
    "construcao_ferramentas_seguranca": "Thiết bị an toàn & Bảo hộ",
    "cool_stuff": "Đồ sáng tạo & Tiện ích",
    "dvds_blu_ray": "DVD & Blu-ray",
    "eletrodomesticos": "Điện máy gia dụng",
    "eletrodomesticos_2": "Điện máy gia dụng (Nhóm 2)",
    "eletronicos": "Thiết bị điện tử",
    "eletroportateis": "Thiết bị điện gia dụng nhỏ",
    "esporte_lazer": "Thể thao & Giải trí",
    "fashion_bolsas_e_acessorios": "Túi xách & Phụ kiện thời trang",
    "fashion_calcados": "Giày dép thời trang",
    "fashion_esporte": "Thời trang thể thao",
    "fashion_roupa_feminina": "Thời trang nữ",
    "fashion_roupa_infanto_juvenil": "Thời trang trẻ em",
    "fashion_roupa_masculina": "Thời trang nam",
    "fashion_underwear_e_moda_praia": "Đồ lót & Đồ đi biển",
    "ferramentas_jardim": "Dụng cụ làm vườn",
    "flores": "Hoa tươi & Cây cảnh",
    "fraldas_higiene": "Tã bỉm & Vệ sinh cá nhân",
    "industria_comercio_e_negocios": "Công nghiệp & Kinh doanh",
    "informatica_acessorios": "Máy tính & Phụ kiện",
    "instrumentos_musicais": "Nhạc cụ",
    "la_cuisine": "Dụng cụ nhà bếp cao cấp",
    "livros_importados": "Sách ngoại văn",
    "livros_interesse_geral": "Sách tổng hợp",
    "livros_tecnicos": "Sách chuyên ngành & Kỹ thuật",
    "malas_acessorios": "Vali & Phụ kiện du lịch",
    "market_place": "Sàn thương mại (Marketplace)",
    "moveis_colchao_e_estofado": "Nệm & Nội thất bọc vải",
    "moveis_cozinha_area_de_servico_jantar_e_jardim": "Nội thất bếp, phòng ăn & sân vườn",
    "moveis_decoracao": "Nội thất & Trang trí",
    "moveis_escritorio": "Nội thất văn phòng",
    "moveis_quarto": "Nội thất phòng ngủ",
    "moveis_sala": "Nội thất phòng khách",
    "musica": "Âm nhạc",
    "papelaria": "Văn phòng phẩm",
    "pc_gamer": "PC Gaming",
    "pcs": "Máy tính",
    "perfumaria": "Nước hoa",
    "pet_shop": "Chăm sóc thú cưng",
    "portateis_casa_forno_e_cafe": "Lò nướng & Máy pha cà phê gia dụng",
    "portateis_cozinha_e_preparadores_de_alimentos": "Thiết bị chế biến thực phẩm nhà bếp",
    "relogios_presentes": "Đồng hồ & Quà tặng",
    "seguros_e_servicos": "Bảo hiểm & Dịch vụ",
    "sinalizacao_e_seguranca": "Biển báo & An ninh",
    "tablets_impressao_imagem": "Máy tính bảng, In ấn & Hình ảnh",
    "telefonia": "Điện thoại & Phụ kiện",
    "telefonia_fixa": "Điện thoại cố định",
    "utilidades_domesticas": "Đồ gia dụng",
}

ORDER_STATUS_VI: dict[str, str] = {
    "created": "Đã tạo",
    "approved": "Đã duyệt",
    "invoiced": "Đã xuất hóa đơn",
    "processing": "Đang xử lý",
    "shipped": "Đang giao",
    "delivered": "Đã giao",
    "canceled": "Đã hủy",
    "unavailable": "Không khả dụng",
}

PAYMENT_TYPE_VI: dict[str, str] = {
    "credit_card": "Thẻ tín dụng",
    "debit_card": "Thẻ ghi nợ",
    "boleto": "Phiếu thanh toán (Boleto)",
    "voucher": "Phiếu giảm giá",
    "not_defined": "Chưa xác định",
}


def translate_product_category(
    series: pd.Series, default: str = "Chưa phân loại"
) -> pd.Series:
    """Chuyển cột product_category_name sang tiếng Việt."""
    return series.map(PRODUCT_CATEGORY_VI).fillna(default)


def translate_order_status(
    series: pd.Series, default: str = "Khác"
) -> pd.Series:
    """Chuyển cột order_status sang tiếng Việt."""
    return series.map(ORDER_STATUS_VI).fillna(default)


def translate_payment_type(
    series: pd.Series, default: str = "Chưa xác định"
) -> pd.Series:
    """Chuyển cột payment_type sang tiếng Việt."""
    return series.map(PAYMENT_TYPE_VI).fillna(default)

