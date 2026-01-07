import streamlit as st
from PIL import Image, ImageDraw
import fitz  # PyMuPDF
import io

# 页面配置
st.set_page_config(
    page_title="PDF 智能盖章工具",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS - 浮动控制面板
st.markdown("""
<style>
    /* 隐藏默认元素 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* 全屏布局 */
    .main > div {
        padding-top: 1rem;
        padding-bottom: 0;
    }
    
    /* 标题样式 */
    .app-title {
        position: fixed;
        top: 1rem;
        left: 1rem;
        z-index: 999;
        background: rgba(255, 255, 255, 0.95);
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        font-size: 1.2rem;
        font-weight: bold;
        color: #1f77b4;
    }
    
    /* 侧边栏样式 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
        border-left: 1px solid #dee2e6;
    }
    
    [data-testid="stSidebar"] > div:first-child {
        padding-top: 2rem;
    }
    
    /* 控制面板内部样式 */
    .panel-section {
        margin-bottom: 1.5rem;
        padding-bottom: 1rem;
        border-bottom: 1px solid #e0e0e0;
    }
    
    .panel-section:last-child {
        border-bottom: none;
        margin-bottom: 0;
    }
    
    .section-title {
        font-size: 0.9rem;
        font-weight: 600;
        color: #333;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* 预览区域 */
    .preview-area {
        width: 100%;
        min-height: 100vh;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* 文件上传区域美化 */
    [data-testid="stFileUploader"] {
        background: #f8f9fa;
        border: 2px dashed #dee2e6;
        border-radius: 0.5rem;
        padding: 1rem;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: #4CAF50;
        background: #f0f8f0;
    }
    
    /* 按钮样式 */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem;
        font-weight: 600;
        border-radius: 0.5rem;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* 滑块样式 */
    .stSlider {
        padding: 0;
    }
    
    /* 隐藏streamlit默认的padding */
    .block-container {
        padding-top: 0;
        padding-bottom: 0;
        max-width: 100%;
    }
</style>
""", unsafe_allow_html=True)

def process_stamp_image(img_bytes, transparency=0.7):
    """处理印章图片"""
    img = Image.open(io.BytesIO(img_bytes))
    img = img.convert("RGBA")
    
    datas = img.getdata()
    new_data = []
    
    for item in datas:
        r, g, b, a = item[0], item[1], item[2], item[3] if len(item) == 4 else 255
        if r > 240 and g > 240 and b > 240:
            new_data.append((255, 255, 255, 0))
        else:
            alpha = int(a * transparency)
            new_data.append((r, g, b, alpha))
    
    img.putdata(new_data)
    output = io.BytesIO()
    img.save(output, format='PNG')
    output.seek(0)
    return output.getvalue()

def render_pdf_with_stamp(pdf_bytes, page_num, stamp_bytes, x_percent, y_percent, size_cm, transparency, zoom=1.8):
    """渲染PDF并叠加印章"""
    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    page = pdf_doc[page_num]
    
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    
    pdf_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    pdf_doc.close()
    
    if stamp_bytes:
        stamp_img = Image.open(io.BytesIO(stamp_bytes))
        stamp_img = stamp_img.convert("RGBA")
        
        datas = stamp_img.getdata()
        new_data = []
        for item in datas:
            r, g, b, a = item[0], item[1], item[2], item[3] if len(item) == 4 else 255
            if r > 240 and g > 240 and b > 240:
                new_data.append((255, 255, 255, 0))
            else:
                alpha = int(a * transparency)
                new_data.append((r, g, b, alpha))
        stamp_img.putdata(new_data)
        
        img_width, img_height = pdf_img.size
        stamp_size_px = int(size_cm * 28.35 * zoom)
        stamp_img = stamp_img.resize((stamp_size_px, stamp_size_px), Image.Resampling.LANCZOS)
        
        x_pos = int(img_width * x_percent / 100) - stamp_size_px // 2
        y_pos = int(img_height * y_percent / 100) - stamp_size_px // 2
        
        pdf_img = pdf_img.convert("RGBA")
        pdf_img.paste(stamp_img, (x_pos, y_pos), stamp_img)
        
        draw = ImageDraw.Draw(pdf_img)
        center_x = int(img_width * x_percent / 100)
        center_y = int(img_height * y_percent / 100)
        
        line_len = 15
        draw.line([center_x - line_len, center_y, center_x + line_len, center_y], 
                 fill=(255, 0, 0, 200), width=2)
        draw.line([center_x, center_y - line_len, center_x, center_y + line_len], 
                 fill=(255, 0, 0, 200), width=2)
    
    return pdf_img

def add_stamp_to_pdf(pdf_bytes, stamp_bytes, page_num, x_percent, y_percent, size_cm, transparency):
    """生成盖章PDF"""
    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    page = pdf_doc[page_num]
    
    stamp_data = process_stamp_image(stamp_bytes, transparency)
    
    page_width = page.rect.width
    page_height = page.rect.height
    
    x = page_width * x_percent / 100
    y = page_height * y_percent / 100
    
    stamp_size_pt = size_cm * 28.35
    half_size = stamp_size_pt / 2
    
    rect = fitz.Rect(x - half_size, y - half_size, x + half_size, y + half_size)
    page.insert_image(rect, stream=stamp_data, overlay=True, keep_proportion=True)
    
    output = io.BytesIO()
    pdf_doc.save(output, garbage=4, deflate=True)
    pdf_doc.close()
    output.seek(0)
    
    return output.getvalue()

# 初始化 session state
if 'x_percent' not in st.session_state:
    st.session_state.x_percent = 50
if 'y_percent' not in st.session_state:
    st.session_state.y_percent = 50
if 'page_num' not in st.session_state:
    st.session_state.page_num = 0

# 标题（固定在左上角）
st.markdown('<div class="app-title">📄 PDF 智能盖章工具</div>', unsafe_allow_html=True)

# 使用侧边栏作为控制面板
with st.sidebar:
    
    # 文件上传
    st.markdown('<div class="panel-section">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📁 文件上传</div>', unsafe_allow_html=True)
    pdf_file = st.file_uploader("PDF", type=['pdf'], label_visibility="collapsed", key="pdf")
    stamp_file = st.file_uploader("印章", type=['png', 'jpg', 'jpeg'], label_visibility="collapsed", key="stamp")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 如果上传了PDF
    if pdf_file:
        pdf_bytes = pdf_file.read()
        pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        total_pages = len(pdf_doc)
        pdf_doc.close()
        
        # 页码选择
        st.markdown('<div class="panel-section">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📄 页面</div>', unsafe_allow_html=True)
        page_num = st.number_input(
            f"共 {total_pages} 页", 
            min_value=1, 
            max_value=total_pages, 
            value=st.session_state.page_num + 1,
            step=1,
            label_visibility="visible",
            key="page_input"
        ) - 1
        st.session_state.page_num = page_num
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 如果也上传了印章
        if stamp_file:
            stamp_bytes = stamp_file.read()
            
            # 印章位置
            st.markdown('<div class="panel-section">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">📍 位置</div>', unsafe_allow_html=True)
            
            x_percent = st.slider("水平", 0, 100, int(st.session_state.x_percent), 
                                 label_visibility="visible", key="x")
            st.session_state.x_percent = x_percent
            
            y_percent = st.slider("垂直", 0, 100, int(st.session_state.y_percent), 
                                 label_visibility="visible", key="y")
            st.session_state.y_percent = y_percent
            st.markdown('</div>', unsafe_allow_html=True)
            
            # 印章设置
            st.markdown('<div class="panel-section">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">🎨 设置</div>', unsafe_allow_html=True)
            
            size_cm = st.slider("大小 (cm)", 1.0, 10.0, 3.0, 0.5, key="size")
            transparency = st.slider("透明度", 0.3, 1.0, 0.7, 0.05, key="trans")
            st.markdown('</div>', unsafe_allow_html=True)
            
            # 生成按钮
            st.markdown('<div class="panel-section">', unsafe_allow_html=True)
            if st.button("🎯 生成盖章PDF", type="primary"):
                with st.spinner("生成中..."):
                    try:
                        output_pdf = add_stamp_to_pdf(
                            pdf_bytes, stamp_bytes, page_num,
                            x_percent, y_percent, size_cm, transparency
                        )
                        
                        st.success("✅ 完成！")
                        
                        original_name = pdf_file.name.rsplit('.', 1)[0]
                        output_name = f"{original_name}_已盖章.pdf"
                        
                        st.download_button(
                            label="📥 下载",
                            data=output_pdf,
                            file_name=output_name,
                            mime="application/pdf",
                            use_container_width=True
                        )
                    except Exception as e:
                        st.error(f"失败：{str(e)}")
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("👆 请上传印章图片")
    else:
        st.info("👆 请先上传PDF文件")

# 主预览区域
if pdf_file:
    try:
        if stamp_file:
            # 显示带印章的预览
            preview_img = render_pdf_with_stamp(
                pdf_bytes, page_num, stamp_bytes,
                st.session_state.x_percent, st.session_state.y_percent,
                size_cm, transparency
            )
        else:
            # 只显示PDF
            pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            page = pdf_doc[page_num]
            mat = fitz.Matrix(1.8, 1.8)
            pix = page.get_pixmap(matrix=mat)
            preview_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            pdf_doc.close()
        
        st.image(preview_img, use_container_width=True)
        
    except Exception as e:
        st.error(f"预览失败：{str(e)}")
else:
    # 欢迎界面
    st.markdown("""
    <div class="preview-area">
        <div style='text-align: center; color: #666;'>
            <div style='font-size: 4rem; margin-bottom: 1rem;'>📄</div>
            <h2 style='color: #333;'>欢迎使用 PDF 智能盖章工具</h2>
            <p style='font-size: 1.1rem; margin-top: 1rem;'>
                请在右侧面板上传 PDF 文件开始使用
            </p>
            <div style='margin-top: 2rem; font-size: 0.95rem;'>
                <p>✅ 上传即显示，无需等待</p>
                <p>✅ 实时预览盖章效果</p>
                <p>✅ 精确控制位置大小</p>
                <p>✅ 支持透明度调整</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
