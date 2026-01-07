import streamlit as st
from PIL import Image, ImageDraw
import fitz  # PyMuPDF
import io

# 页面配置
st.set_page_config(
    page_title="PDF 智能盖章工具",
    page_icon="📄",
    layout="wide"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .control-section {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.8rem;
        border: 1px solid #dee2e6;
        margin-bottom: 1rem;
    }
    .preview-box {
        border: 2px dashed #dee2e6;
        border-radius: 0.5rem;
        padding: 1rem;
        background-color: #ffffff;
        min-height: 600px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
</style>
""", unsafe_allow_html=True)

def process_stamp_image(img_bytes, transparency=0.7):
    """处理印章图片，转换白色背景为透明"""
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

def render_pdf_with_stamp(pdf_bytes, page_num, stamp_bytes, x_percent, y_percent, size_cm, transparency, zoom=1.5):
    """渲染PDF页面并叠加印章预览"""
    # 渲染PDF
    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    page = pdf_doc[page_num]
    
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    
    pdf_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    pdf_doc.close()
    
    # 如果有印章，叠加显示
    if stamp_bytes:
        # 处理印章
        stamp_img = Image.open(io.BytesIO(stamp_bytes))
        stamp_img = stamp_img.convert("RGBA")
        
        # 转换白色为透明并设置透明度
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
        
        # 计算印章位置和大小
        img_width, img_height = pdf_img.size
        stamp_size_px = int(size_cm * 28.35 * zoom)
        
        # 调整印章大小
        stamp_img = stamp_img.resize((stamp_size_px, stamp_size_px), Image.Resampling.LANCZOS)
        
        # 计算粘贴位置
        x_pos = int(img_width * x_percent / 100) - stamp_size_px // 2
        y_pos = int(img_height * y_percent / 100) - stamp_size_px // 2
        
        # 转换PDF图片为RGBA以支持透明度
        pdf_img = pdf_img.convert("RGBA")
        
        # 叠加印章
        pdf_img.paste(stamp_img, (x_pos, y_pos), stamp_img)
        
        # 绘制十字线标记
        draw = ImageDraw.Draw(pdf_img)
        center_x = int(img_width * x_percent / 100)
        center_y = int(img_height * y_percent / 100)
        
        # 绘制十字线
        line_len = 20
        draw.line([center_x - line_len, center_y, center_x + line_len, center_y], 
                 fill=(255, 0, 0, 200), width=2)
        draw.line([center_x, center_y - line_len, center_x, center_y + line_len], 
                 fill=(255, 0, 0, 200), width=2)
    
    return pdf_img

def add_stamp_to_pdf(pdf_bytes, stamp_bytes, page_num, x_percent, y_percent, size_cm, transparency):
    """在PDF上添加印章"""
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

# 主界面
st.markdown('<div class="main-header">📄 PDF 智能盖章工具</div>', unsafe_allow_html=True)
st.markdown("---")

# 初始化 session state
if 'x_percent' not in st.session_state:
    st.session_state.x_percent = 50
if 'y_percent' not in st.session_state:
    st.session_state.y_percent = 50

# 创建两列布局：左侧预览，右侧控制
col_preview, col_control = st.columns([2, 1])

with col_control:
    st.markdown('<div class="control-section">', unsafe_allow_html=True)
    
    # 文件上传
    st.subheader("📁 文件上传")
    pdf_file = st.file_uploader("上传PDF文件", type=['pdf'], label_visibility="collapsed")
    stamp_file = st.file_uploader("上传印章图片", type=['png', 'jpg', 'jpeg'], label_visibility="collapsed")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if pdf_file and stamp_file:
        # 读取文件
        pdf_bytes = pdf_file.read()
        stamp_bytes = stamp_file.read()
        
        # 获取PDF信息
        pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        total_pages = len(pdf_doc)
        pdf_doc.close()
        
        st.markdown('<div class="control-section">', unsafe_allow_html=True)
        
        # 页码选择
        st.subheader("📄 页面选择")
        page_num = st.number_input(
            "页码", 
            min_value=1, 
            max_value=total_pages, 
            value=1, 
            step=1,
            label_visibility="collapsed"
        ) - 1
        st.caption(f"共 {total_pages} 页")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 印章位置
        st.markdown('<div class="control-section">', unsafe_allow_html=True)
        st.subheader("📍 印章位置")
        
        # 使用数字输入框和滑块组合
        col_x1, col_x2 = st.columns([1, 3])
        with col_x1:
            x_input = st.number_input("X", 0, 100, int(st.session_state.x_percent), 
                                     label_visibility="collapsed", key="x_input")
        with col_x2:
            x_slider = st.slider("水平 (%)", 0, 100, int(st.session_state.x_percent), 
                                label_visibility="collapsed", key="x_slider")
        
        st.session_state.x_percent = x_slider if x_slider != int(st.session_state.x_percent) else x_input
        
        col_y1, col_y2 = st.columns([1, 3])
        with col_y1:
            y_input = st.number_input("Y", 0, 100, int(st.session_state.y_percent), 
                                     label_visibility="collapsed", key="y_input")
        with col_y2:
            y_slider = st.slider("垂直 (%)", 0, 100, int(st.session_state.y_percent), 
                                label_visibility="collapsed", key="y_slider")
        
        st.session_state.y_percent = y_slider if y_slider != int(st.session_state.y_percent) else y_input
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 印章设置
        st.markdown('<div class="control-section">', unsafe_allow_html=True)
        st.subheader("🎨 印章设置")
        
        size_cm = st.slider("大小 (cm)", 1.0, 10.0, 3.0, 0.5)
        transparency = st.slider("透明度", 0.3, 1.0, 0.7, 0.05, 
                                help="透明度越低，文字越清晰")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 生成按钮
        st.markdown('<div class="control-section">', unsafe_allow_html=True)
        if st.button("🎯 生成盖章PDF", type="primary", use_container_width=True):
            with st.spinner("正在生成..."):
                try:
                    output_pdf = add_stamp_to_pdf(
                        pdf_bytes, stamp_bytes, page_num,
                        st.session_state.x_percent, st.session_state.y_percent,
                        size_cm, transparency
                    )
                    
                    st.success("✅ 生成成功！")
                    
                    original_name = pdf_file.name.rsplit('.', 1)[0]
                    output_name = f"{original_name}_已盖章.pdf"
                    
                    st.download_button(
                        label="📥 下载盖章PDF",
                        data=output_pdf,
                        file_name=output_name,
                        mime="application/pdf",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"生成失败：{str(e)}")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 使用说明
        with st.expander("💡 使用说明"):
            st.markdown("""
            1. 上传PDF和印章图片
            2. 选择页码
            3. 调整位置（数字输入或滑块）
            4. 设置大小和透明度
            5. 点击生成按钮下载
            
            **提示**：左侧实时预览盖章效果
            """)

# 左侧预览区
with col_preview:
    st.markdown('<div class="preview-box">', unsafe_allow_html=True)
    
    if pdf_file and stamp_file:
        try:
            # 渲染带印章的预览
            preview_img = render_pdf_with_stamp(
                pdf_bytes, page_num, stamp_bytes,
                st.session_state.x_percent, st.session_state.y_percent,
                size_cm, transparency
            )
            
            st.image(preview_img, use_container_width=True, 
                    caption=f"第 {page_num + 1}/{total_pages} 页 - 实时预览")
            
        except Exception as e:
            st.error(f"预览失败：{str(e)}")
    else:
        # 欢迎界面
        st.markdown("""
        <div style='text-align: center; padding: 3rem;'>
            <h2>👋 欢迎使用 PDF 智能盖章工具</h2>
            <p style='font-size: 1.1rem; color: #666; margin-top: 1rem;'>
                请在右侧上传 PDF 文件和印章图片开始使用
            </p>
            <div style='margin-top: 2rem;'>
                <p>✅ 实时预览盖章效果</p>
                <p>✅ 精确控制位置和大小</p>
                <p>✅ 支持透明度调整</p>
                <p>✅ 文字清晰可见</p>
                <p>✅ 彩色打印支持</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# 页脚
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>📄 PDF 智能盖章工具 | 
    <a href='https://github.com/rockyzhuo/file_stamp' target='_blank'>GitHub</a> | 
    <a href='https://filestamp.streamlit.app/' target='_blank'>在线使用</a>
    </p>
</div>
""", unsafe_allow_html=True)
