# PDF 智能盖章工具

一个功能强大的 PDF 盖章工具，支持可视化选择盖章位置，自动处理透明度，确保文字清晰可见且支持彩色打印。

## 🌐 在线使用

**Web 版本**：无需安装，在线使用 👉 [立即体验](https://filestamp.streamlit.app/)

**桌面版本**：功能更强大的本地应用

---

### 🔥 在线版本特点

- ✅ **无需安装** - 打开浏览器即可使用
- ✅ **跨平台** - Windows/Mac/Linux/手机都能用
- ✅ **实时预览** - 所见即所得
- ✅ **一键下载** - 处理完成立即下载
- ✅ **完全免费** - 无限制使用

## ✨ 主要特性

- 📄 **可视化操作** - 直观的图形界面，所见即所得
- 🎯 **精准定位** - 点击或拖动选择盖章位置
- 👁️ **实时预览** - 即时查看盖章效果
- 🔧 **灵活调整** - 自定义印章大小（1-10厘米）
- 📄 **多页支持** - 浏览和处理多页 PDF 文档
- 🎨 **智能透明** - 自动将白色背景转为透明
- ✅ **文字可见** - 60-80% 透明度，文字可透过印章显示
- 🖨️ **彩色打印** - 完美支持彩色打印输出

## 🖼️ 界面预览

- **左侧**：PDF 预览区域（支持滚动）
- **右侧**：文件信息、印章预览、位置信息
- **顶部**：操作按钮和设置选项

## 📦 安装依赖

```bash
pip install pymupdf pillow
```

或使用 requirements.txt：

```bash
pip install -r requirements.txt
```

## 🚀 使用方法

### Web 版本（推荐）

1. 访问在线应用（或本地运行）：
```bash
streamlit run app.py
```

2. 操作步骤：
   - 上传 PDF 文件和印章图片
   - 选择要盖章的页面
   - 使用滑块调整印章位置
   - 调整印章大小和透明度
   - 点击"生成盖章PDF"下载

### 桌面版本

1. 运行程序：
```bash
python pdf_stamp_gui.py
```

2. 操作步骤：
   - 点击 **"📄 选择PDF"** 加载 PDF 文件
   - 点击 **"🖼️ 选择印章"** 加载印章图片（支持 PNG/JPG）
   - 在 PDF 预览区**点击**选择盖章位置
   - **拖动**可调整印章位置
   - 调整**印章大小**（单位：厘米）
   - 点击 **"💾 保存PDF"** 生成盖章文件

## 🎨 技术特点

### 透明度处理
- 自动将印章的白色背景转换为透明
- 为有色部分设置 60-80% 透明度
- 确保下方文字清晰可见

### 彩色打印支持
- 使用前景层（overlay=True）插入印章
- 优化 PDF 保存参数
- 完美支持彩色打印机输出

### 坐标转换
- 自动处理屏幕坐标与 PDF 坐标的转换
- 支持高清渲染（2倍缩放）
- 精确的像素级定位

## 🔧 自定义透明度

如需调整印章透明度，修改 `pdf_stamp_gui.py` 中的这一行：

```python
alpha = int(a * 0.8)  # 80% 不透明度
```

- `0.5` = 50% 不透明度（文字更清晰，印章更淡）
- `0.8` = 80% 不透明度（印章更明显，文字稍暗）
- `1.0` = 100% 不透明度（完全不透明）

## 📋 系统要求

- Python 3.7+
- Windows / macOS / Linux
- tkinter（Python 自带）

## 📄 依赖库

- **PyMuPDF (fitz)** - PDF 处理
- **Pillow (PIL)** - 图像处理
- **tkinter** - 图形界面

## 🐛 常见问题

### Q: 打印出来是黑白的？
A: 确保：
1. 打印机设置为彩色模式
2. 使用 Adobe Reader 等专业 PDF 阅读器打印
3. 选择"打印为图像"选项

### Q: 印章覆盖了文字？
A: 调整透明度参数，降低不透明度值（如从 0.8 改为 0.6）

### Q: 印章位置不准确？
A: 使用拖动功能微调位置，或调整印章大小

## 📝 许可证

MIT License

## 👨‍💻 作者

开发于 2026 年

## 🚀 部署到 Streamlit Cloud（免费）

### 步骤 1：准备 GitHub 仓库

确保你的代码已推送到 GitHub（已完成✅）

### 步骤 2：注册 Streamlit Cloud

1. 访问 [Streamlit Cloud](https://streamlit.io/cloud)
2. 使用 GitHub 账号登录
3. 授权 Streamlit 访问你的 GitHub 仓库

### 步骤 3：部署应用

1. 点击 "New app"
2. 选择你的仓库：`rockyzhuo/file_stamp`
3. 设置：
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - **App URL**: 自定义你的应用网址
4. 点击 "Deploy!"

### 步骤 4：等待部署完成

- 首次部署需要 2-5 分钟
- 部署成功后会自动打开应用
- 你会获得一个公开访问的 URL

### 其他免费部署平台

#### Hugging Face Spaces
```bash
# 1. 创建 Space（选择 Streamlit）
# 2. 克隆仓库
git clone https://huggingface.co/spaces/你的用户名/pdf-stamp-tool
cd pdf-stamp-tool

# 3. 复制文件
cp app.py requirements.txt ./

# 4. 推送
git add .
git commit -m "Initial commit"
git push
```

#### Railway
1. 访问 [Railway](https://railway.app)
2. 连接 GitHub 仓库
3. 自动检测并部署

## 🙏 致谢

感谢以下开源项目：
- PyMuPDF - 强大的 PDF 处理库
- Pillow - Python 图像处理库
- Streamlit - 快速构建 Web 应用
