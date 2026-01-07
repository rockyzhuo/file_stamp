import streamlit as st
from PIL import Image
import fitz  # PyMuPDF
import io
import tempfile
import os

# 尝试导入 streamlit-image-coordinates，如果没有则使用滑块
try:
    from streamlit_image_coordinates import streamlit_image_coordinates
    HAS_IMAGE_COORDS = True
except ImportError:
    HAS_IMAGE_COORDS = False

# 页面配置
st.set_page_config(
    page_title="PDF 智能盖章工具",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def process_stamp_image(img_bytes, transparency=0.6):
    """处理印章图片，转换白色背景为透明"""
    img = Image.open(io.BytesIO(img_bytes))
    img = img.convert("RGBA")
    
    datas = img.getdata()
    new_data = []
    
    for item in datas:
        r, g, b, a = item[0], item[1], item[2], item[3] if len(item) == 4 else 255
        
        # 白色背景转透明
        if r > 240 and g > 240 and b > 240:
            new_data.append((255, 255, 255, 0))
        else:
            # 设置透明度
            alpha = int(a * transparency)
            new_data.append((r, g, b, alpha))
    
    img.putdata(new_data)
    
    # 保存到内存
    output = io.BytesIO()
    img.save(output, format='PNG')
    output.seek(0)
    return output.getvalue()

def add_stamp_to_pdf(pdf_bytes, stamp_bytes, page_num, x_percent, y_percent, size_cm, transparency):
    """在PDF上添加印章"""
    # 打开PDF
    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    page = pdf_doc[page_num]
    
    # 处理印章
    stamp_data = process_stamp_image(stamp_bytes, transparency)
    
    # 计算位置和大小
    page_width = page.rect.width
    page_height = page.rect.height
    
    # 转换百分比为实际坐标
    x = page_width * x_percent / 100
    y = page_height * y_percent / 100
    
    # 计算印章大小（厘米转点）
    stamp_size_pt = size_cm * 28.35
    half_size = stamp_size_pt / 2
    
    # 定义印章位置
    rect = fitz.Rect(
        x - half_size,
        y - half_size,
        x + half_size,
        y + half_size
    )
    
    # 插入印章
    page.insert_image(rect, stream=stamp_data, overlay=True, keep_proportion=True)
    
    # 保存到内存
    output = io.BytesIO()
    pdf_doc.save(output, garbage=4, deflate=True)
    pdf_doc.close()
    output.seek(0)
    
    return output.getvalue()

def render_pdf_page(pdf_bytes, page_num, zoom=2):
    """渲染PDF页面为图片"""
    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    page = pdf_doc[page_num]
    
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    pdf_doc.close()
    
    return img

# 主界面
st.markdown('<div class="main-header">📄 PDF 智能盖章工具</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">可视化盖章 · 支持透明度 · 彩色打印</div>', unsafe_allow_html=True)

# 侧边栏
with st.sidebar:
    st.header("⚙️ 设置")
    
    # 上传PDF
    pdf_file = st.file_uploader("📄 上传PDF文件", type=['pdf'], help="选择需要盖章的PDF文件")
    
    # 上传印章
    stamp_file = st.file_uploader("🖼️ 上传印章图片", type=['png', 'jpg', 'jpeg'], help="选择印章图片（支持PNG/JPG）")
    
    st.divider()
    
    # 印章设置
    st.subheader("🎨 印章设置")
    
    size_cm = st.slider("印章大小 (cm)", min_value=1.0, max_value=10.0, value=3.0, step=0.5, help="调整印章直径")
    
    transparency = st.slider("透明度", min_value=0.3, max_value=1.0, value=0.7, step=0.05, help="透明度越低，文字越清晰")
    
    st.divider()
    
    # 使用说明
    st.subheader("💡 使用说明")
    if HAS_IMAGE_COORDS:
        st.markdown("""
        1. 上传PDF文件和印章图片
        2. 选择要盖章的页面
        3. **点击PDF预览图**选择盖章位置
        4. 或使用滑块微调位置
        5. 调整印章大小和透明度
        6. 点击"生成盖章PDF"下载
        """)
    else:
        st.markdown("""
        1. 上传PDF文件和印章图片
        2. 选择要盖章的页面
        3. 使用滑块调整印章位置
        4. 调整印章大小和透明度
        5. 点击"生成盖章PDF"下载
        """)
    
    st.divider()
    
    # 特性介绍
    with st.expander("✨ 主要特性"):
        st.markdown("""
        - ✅ 可视化操作
        - ✅ 精准定位
        - ✅ 实时预览
        - ✅ 文字可见
        - ✅ 彩色打印支持
        """)

# 主内容区
if pdf_file and stamp_file:
    # 读取文件
    pdf_bytes = pdf_file.read()
    stamp_bytes = stamp_file.read()
    
    # 获取PDF信息
    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    total_pages = len(pdf_doc)
    pdf_doc.close()
    
    # 页面选择
    col1, col2 = st.columns([3, 1])
    with col1:
        st.subheader("📄 PDF 预览")
    with col2:
        page_num = st.number_input("页码", min_value=1, max_value=total_pages, value=1, step=1) - 1
    
    # 初始化 session state
    if 'x_percent' not in st.session_state:
        st.session_state.x_percent = 50
    if 'y_percent' not in st.session_state:
        st.session_state.y_percent = 50
    
    # 渲染PDF预览
    try:
        pdf_image = render_pdf_page(pdf_bytes, page_num, zoom=1.5)
        img_width, img_height = pdf_image.size
        
        # 在预览图上标记印章位置
        from PIL import ImageDraw
        draw = ImageDraw.Draw(pdf_image, 'RGBA')
        
        # 计算标记位置
        mark_x = int(img_width * st.session_state.x_percent / 100)
        mark_y = int(img_height * st.session_state.y_percent / 100)
        mark_size = int(size_cm * 28.35 * 1.5)  # 考虑zoom因子
        
        # 绘制红色圆圈标记
        draw.ellipse(
            [mark_x - mark_size//2, mark_y - mark_size//2, 
             mark_x + mark_size//2, mark_y + mark_size//2],
            outline=(255, 0, 0, 150),
            width=3
        )
        
        # 绘制十字线
        draw.line([mark_x - 20, mark_y, mark_x + 20, mark_y], fill=(255, 0, 0, 150), width=2)
        draw.line([mark_x, mark_y - 20, mark_x, mark_y + 20], fill=(255, 0, 0, 150), width=2)
        
        # 如果支持点击图片，使用 streamlit_image_coordinates
        if HAS_IMAGE_COORDS:
            st.info("💡 提示：点击PDF预览图可以直接设置盖章位置")
            value = streamlit_image_coordinates(pdf_image, key=f"image_{page_num}")
            
            if value is not None and value["x"] is not None:
                # 更新位置
                st.session_state.x_percent = (value["x"] / img_width) * 100
                st.session_state.y_percent = (value["y"] / img_height) * 100
                st.rerun()
        else:
            # 显示预览
            st.image(pdf_image, use_container_width=True, caption=f"第 {page_num + 1}/{total_pages} 页 - 红色标记为印章位置")
        
        # 位置控制滑块
        st.subheader("📍 印章位置微调")
        col1, col2 = st.columns(2)
        with col1:
            x_percent = st.slider("水平位置 (%)", min_value=0, max_value=100, 
                                 value=int(st.session_state.x_percent), 
                                 key="x_slider", help="从左到右的位置")
            st.session_state.x_percent = x_percent
        with col2:
            y_percent = st.slider("垂直位置 (%)", min_value=0, max_value=100, 
                                 value=int(st.session_state.y_percent), 
                                 key="y_slider", help="从上到下的位置")
            st.session_state.y_percent = y_percent
        
    except Exception as e:
        st.error(f"预览失败：{str(e)}")
    
    # 生成按钮
    st.divider()
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🎯 生成盖章PDF", type="primary", use_container_width=True):
            with st.spinner("正在生成盖章PDF..."):
                try:
                    # 生成盖章PDF
                    output_pdf = add_stamp_to_pdf(
                        pdf_bytes, 
                        stamp_bytes, 
                        page_num, 
                        st.session_state.x_percent, 
                        st.session_state.y_percent, 
                        size_cm,
                        transparency
                    )
                    
                    # 提供下载
                    st.success("✅ 生成成功！")
                    
                    # 生成文件名
                    original_name = pdf_file.name.rsplit('.', 1)[0]
                    output_name = f"{original_name}_已盖章.pdf"
                    
                    st.download_button(
                        label="📥 下载盖章后的PDF",
                        data=output_pdf,
                        file_name=output_name,
                        mime="application/pdf",
                        use_container_width=True
                    )
                    
                except Exception as e:
                    st.error(f"生成失败：{str(e)}")

else:
    # 欢迎界面
    st.info("👈 请在左侧上传PDF文件和印章图片开始使用")
    
    # 功能介绍
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('<div class="feature-box">', unsafe_allow_html=True)
        st.markdown("### 🎯 精准定位")
        st.markdown("使用滑块精确控制印章位置，实时预览效果")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="feature-box">', unsafe_allow_html=True)
        st.markdown("### 👁️ 文字可见")
        st.markdown("智能透明度处理，文字清晰透过印章显示")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="feature-box">', unsafe_allow_html=True)
        st.markdown("### 🖨️ 彩色打印")
        st.markdown("完美支持彩色打印，印章颜色真实还原")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # 示例图片展示
    st.divider()
    st.subheader("📸 功能展示")
    st.markdown("""
    **主要功能：**
    - ✅ 在线处理，无需安装软件
    - ✅ 支持多页PDF文档
    - ✅ 自定义印章大小和透明度
    - ✅ 实时预览盖章效果
    - ✅ 一键下载处理后的文件
    """)

# 页脚
st.divider()
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>📄 PDF 智能盖章工具 | 开源项目 | 
    <a href='https://github.com/rockyzhuo/file_stamp' target='_blank'>GitHub</a>
    </p>
</div>
""", unsafe_allow_html=True)
