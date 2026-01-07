import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import fitz  # PyMuPDF
import io

class PDFStampApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF 智能盖章工具")
        self.root.geometry("1200x800")
        
        # 变量
        self.pdf_path = None
        self.stamp_path = None
        self.pdf_doc = None
        self.current_page = 0
        self.stamp_x = 0
        self.stamp_y = 0
        self.stamp_size = 85  # 默认3cm
        self.zoom = 1.0
        self.dragging = False
        
        self.setup_ui()
    
    def setup_ui(self):
        # 顶部工具栏
        toolbar = tk.Frame(self.root, bg="#f0f0f0", height=60)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        # 按钮
        tk.Button(toolbar, text="📄 选择PDF", command=self.load_pdf, 
                 bg="#4CAF50", fg="white", font=("Arial", 10, "bold"),
                 padx=15, pady=5).pack(side=tk.LEFT, padx=5)
        
        tk.Button(toolbar, text="🖼️ 选择印章", command=self.load_stamp,
                 bg="#2196F3", fg="white", font=("Arial", 10, "bold"),
                 padx=15, pady=5).pack(side=tk.LEFT, padx=5)
        
        tk.Button(toolbar, text="💾 保存PDF", command=self.save_pdf,
                 bg="#FF9800", fg="white", font=("Arial", 10, "bold"),
                 padx=15, pady=5).pack(side=tk.LEFT, padx=5)
        
        # 分隔线
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # 印章大小控制
        tk.Label(toolbar, text="印章大小(cm):", bg="#f0f0f0", 
                font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        
        self.size_var = tk.StringVar(value="3.0")
        size_spinbox = tk.Spinbox(toolbar, from_=1.0, to=10.0, increment=0.5,
                                  textvariable=self.size_var, width=8,
                                  command=self.update_stamp_size)
        size_spinbox.pack(side=tk.LEFT, padx=5)
        
        # 页面导航
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        tk.Button(toolbar, text="◀ 上一页", command=self.prev_page,
                 padx=10, pady=5).pack(side=tk.LEFT, padx=5)
        
        self.page_label = tk.Label(toolbar, text="页码: 0/0", bg="#f0f0f0",
                                   font=("Arial", 9, "bold"))
        self.page_label.pack(side=tk.LEFT, padx=5)
        
        tk.Button(toolbar, text="下一页 ▶", command=self.next_page,
                 padx=10, pady=5).pack(side=tk.LEFT, padx=5)
        
        # 主容器
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 左侧：PDF预览区域
        left_frame = tk.Frame(main_container, bg="white", relief=tk.SUNKEN, bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # 添加滚动条
        canvas_frame = tk.Frame(left_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(canvas_frame, bg="white", cursor="crosshair")
        scrollbar_y = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        scrollbar_x = tk.Scrollbar(left_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        
        self.canvas.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 绑定鼠标事件
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        
        # 右侧：信息面板
        right_frame = tk.Frame(main_container, bg="#f9f9f9", width=300, relief=tk.SUNKEN, bd=2)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)
        
        # 信息标题
        tk.Label(right_frame, text="📋 文件信息", bg="#f9f9f9",
                font=("Arial", 12, "bold")).pack(pady=10)
        
        # PDF信息
        self.pdf_info = tk.Text(right_frame, height=8, width=35, bg="white",
                               relief=tk.FLAT, font=("Arial", 9))
        self.pdf_info.pack(padx=10, pady=5)
        self.pdf_info.insert("1.0", "请先选择PDF文件...")
        self.pdf_info.config(state=tk.DISABLED)
        
        # 印章预览
        tk.Label(right_frame, text="🖼️ 印章预览", bg="#f9f9f9",
                font=("Arial", 12, "bold")).pack(pady=10)
        
        self.stamp_preview_label = tk.Label(right_frame, bg="white", 
                                           relief=tk.SUNKEN, bd=2,
                                           width=250, height=250)
        self.stamp_preview_label.pack(padx=10, pady=5)
        
        # 位置信息
        tk.Label(right_frame, text="📍 印章位置", bg="#f9f9f9",
                font=("Arial", 12, "bold")).pack(pady=10)
        
        self.position_info = tk.Text(right_frame, height=6, width=35, bg="white",
                                    relief=tk.FLAT, font=("Arial", 9))
        self.position_info.pack(padx=10, pady=5)
        self.position_info.insert("1.0", "点击PDF预览区域\n选择盖章位置...")
        self.position_info.config(state=tk.DISABLED)
        
        # 使用说明
        tk.Label(right_frame, text="💡 使用说明", bg="#f9f9f9",
                font=("Arial", 12, "bold")).pack(pady=10)
        
        instructions = """
1. 点击"选择PDF"加载文件
2. 点击"选择印章"加载印章图片
3. 在PDF预览区点击选择盖章位置
4. 可拖动调整印章位置
5. 调整印章大小（单位：厘米）
6. 点击"保存PDF"生成盖章文件
        """
        
        tk.Label(right_frame, text=instructions, bg="#f9f9f9",
                font=("Arial", 8), justify=tk.LEFT).pack(padx=10, pady=5)
    
    def load_pdf(self):
        """加载PDF文件"""
        file_path = filedialog.askopenfilename(
            title="选择PDF文件",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                self.pdf_path = file_path
                self.pdf_doc = fitz.open(file_path)
                self.current_page = 0
                self.display_page()
                self.update_pdf_info()
                messagebox.showinfo("成功", f"已加载PDF文件\n共 {len(self.pdf_doc)} 页")
            except Exception as e:
                messagebox.showerror("错误", f"加载PDF失败：{str(e)}")
    
    def load_stamp(self):
        """加载印章图片"""
        file_path = filedialog.askopenfilename(
            title="选择印章图片",
            filetypes=[("图片文件", "*.png *.jpg *.jpeg"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                self.stamp_path = file_path
                self.display_stamp_preview()
                messagebox.showinfo("成功", "已加载印章图片")
                if self.pdf_doc:
                    self.display_page()  # 重新显示页面以显示印章
            except Exception as e:
                messagebox.showerror("错误", f"加载印章失败：{str(e)}")
    
    def display_page(self):
        """显示当前PDF页面"""
        if not self.pdf_doc:
            return
        
        page = self.pdf_doc[self.current_page]
        
        # 渲染PDF页面为图片
        mat = fitz.Matrix(2, 2)  # 2倍缩放以提高清晰度
        pix = page.get_pixmap(matrix=mat)
        
        # 转换为PIL Image
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        
        # 保存原始尺寸用于坐标计算
        self.page_width = pix.width
        self.page_height = pix.height
        self.scale_factor = 2  # 缩放因子
        
        # 转换为PhotoImage
        self.photo = ImageTk.PhotoImage(img)
        
        # 清空画布
        self.canvas.delete("all")
        
        # 显示PDF页面
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo)
        self.canvas.config(scrollregion=(0, 0, pix.width, pix.height))
        
        # 如果有印章位置，显示印章预览
        if self.stamp_path and self.stamp_x > 0 and self.stamp_y > 0:
            self.draw_stamp_preview()
        
        # 更新页码
        self.page_label.config(text=f"页码: {self.current_page + 1}/{len(self.pdf_doc)}")
    
    def draw_stamp_preview(self):
        """在画布上绘制印章预览"""
        if not self.stamp_path:
            return
        
        try:
            # 加载印章图片
            stamp_img = Image.open(self.stamp_path)
            
            # 计算印章大小（转换为像素）
            stamp_size_px = int(float(self.size_var.get()) * 28.35 * self.scale_factor)  # 1cm = 28.35点
            
            # 调整印章大小
            stamp_img = stamp_img.resize((stamp_size_px, stamp_size_px), Image.Resampling.LANCZOS)
            
            # 转换为RGBA以支持透明度
            stamp_img = stamp_img.convert("RGBA")
            
            # 创建半透明效果
            alpha = stamp_img.split()[3]
            alpha = alpha.point(lambda p: int(p * 0.7))  # 70%透明度
            stamp_img.putalpha(alpha)
            
            self.stamp_photo = ImageTk.PhotoImage(stamp_img)
            
            # 在画布上显示印章
            self.canvas.create_image(self.stamp_x, self.stamp_y, 
                                    image=self.stamp_photo, tags="stamp")
            
            # 绘制边框
            half_size = stamp_size_px // 2
            self.canvas.create_rectangle(
                self.stamp_x - half_size, self.stamp_y - half_size,
                self.stamp_x + half_size, self.stamp_y + half_size,
                outline="red", width=2, dash=(5, 5), tags="stamp"
            )
            
        except Exception as e:
            print(f"绘制印章预览失败：{str(e)}")
    
    def display_stamp_preview(self):
        """在右侧面板显示印章预览"""
        if not self.stamp_path:
            return
        
        try:
            stamp_img = Image.open(self.stamp_path)
            stamp_img.thumbnail((200, 200), Image.Resampling.LANCZOS)
            stamp_photo = ImageTk.PhotoImage(stamp_img)
            
            self.stamp_preview_label.config(image=stamp_photo)
            self.stamp_preview_label.image = stamp_photo
        except Exception as e:
            print(f"显示印章预览失败：{str(e)}")
    
    def on_canvas_click(self, event):
        """鼠标点击事件"""
        self.stamp_x = self.canvas.canvasx(event.x)
        self.stamp_y = self.canvas.canvasy(event.y)
        self.dragging = True
        
        if self.stamp_path:
            self.canvas.delete("stamp")
            self.draw_stamp_preview()
            self.update_position_info()
    
    def on_canvas_drag(self, event):
        """鼠标拖动事件"""
        if self.dragging and self.stamp_path:
            self.stamp_x = self.canvas.canvasx(event.x)
            self.stamp_y = self.canvas.canvasy(event.y)
            
            self.canvas.delete("stamp")
            self.draw_stamp_preview()
            self.update_position_info()
    
    def on_canvas_release(self, event):
        """鼠标释放事件"""
        self.dragging = False
    
    def update_stamp_size(self):
        """更新印章大小"""
        if self.stamp_path and self.stamp_x > 0:
            self.canvas.delete("stamp")
            self.draw_stamp_preview()
            self.update_position_info()
    
    def update_pdf_info(self):
        """更新PDF信息"""
        if not self.pdf_doc:
            return
        
        info = f"""文件名: {self.pdf_path.split('/')[-1]}
页数: {len(self.pdf_doc)}
当前页: {self.current_page + 1}

页面尺寸: 
  宽度: {self.pdf_doc[self.current_page].rect.width:.1f} 点
  高度: {self.pdf_doc[self.current_page].rect.height:.1f} 点
"""
        
        self.pdf_info.config(state=tk.NORMAL)
        self.pdf_info.delete("1.0", tk.END)
        self.pdf_info.insert("1.0", info)
        self.pdf_info.config(state=tk.DISABLED)
    
    def update_position_info(self):
        """更新位置信息"""
        if self.stamp_x == 0 and self.stamp_y == 0:
            return
        
        # 转换为PDF坐标（考虑缩放因子）
        pdf_x = self.stamp_x / self.scale_factor
        pdf_y = self.stamp_y / self.scale_factor
        
        stamp_size_pt = float(self.size_var.get()) * 28.35  # 转换为点
        
        info = f"""屏幕坐标:
  X: {self.stamp_x:.0f} px
  Y: {self.stamp_y:.0f} px

PDF坐标:
  X: {pdf_x:.1f} 点
  Y: {pdf_y:.1f} 点

印章大小: {self.size_var.get()} cm
         ({stamp_size_pt:.1f} 点)
"""
        
        self.position_info.config(state=tk.NORMAL)
        self.position_info.delete("1.0", tk.END)
        self.position_info.insert("1.0", info)
        self.position_info.config(state=tk.DISABLED)
    
    def prev_page(self):
        """上一页"""
        if self.pdf_doc and self.current_page > 0:
            self.current_page -= 1
            self.display_page()
            self.update_pdf_info()
    
    def next_page(self):
        """下一页"""
        if self.pdf_doc and self.current_page < len(self.pdf_doc) - 1:
            self.current_page += 1
            self.display_page()
            self.update_pdf_info()
    
    def save_pdf(self):
        """保存盖章后的PDF"""
        if not self.pdf_doc:
            messagebox.showwarning("警告", "请先加载PDF文件")
            return
        
        if not self.stamp_path:
            messagebox.showwarning("警告", "请先加载印章图片")
            return
        
        if self.stamp_x == 0 and self.stamp_y == 0:
            messagebox.showwarning("警告", "请在PDF上点击选择盖章位置")
            return
        
        # 选择保存路径
        save_path = filedialog.asksaveasfilename(
            title="保存PDF文件",
            defaultextension=".pdf",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
        )
        
        if not save_path:
            return
        
        try:
            # 创建新文档
            output_doc = fitz.open(self.pdf_path)
            page = output_doc[self.current_page]
            
            # 处理印章图片（转换白色背景为透明，并设置透明度）
            img = Image.open(self.stamp_path)
            img = img.convert("RGBA")
            
            datas = img.getdata()
            new_data = []
            
            # 将白色背景转为透明，同时为有色像素设置透明度
            # 透明度设置为 60-70%，让下方文字可以透过印章显示
            for item in datas:
                r, g, b, a = item[0], item[1], item[2], item[3] if len(item) == 4 else 255
                
                # 如果是白色或接近白色，设为完全透明
                if r > 240 and g > 240 and b > 240:
                    new_data.append((255, 255, 255, 0))
                else:
                    # 对于有色像素（印章的红色部分），设置 60% 透明度
                    # 这样文字可以透过印章显示，同时保持印章的红色
                    alpha = int(a * 0.8)  # 60% 不透明度
                    new_data.append((r, g, b, alpha))
            
            img.putdata(new_data)
            
            # 保存到内存
            img_bytes = io.BytesIO()
            img.save(img_bytes, format='PNG')
            img_bytes.seek(0)
            
            # 计算PDF坐标和大小
            pdf_x = self.stamp_x / self.scale_factor
            pdf_y = self.stamp_y / self.scale_factor
            stamp_size_pt = float(self.size_var.get()) * 28.35
            half_size = stamp_size_pt / 2
            
            # 定义印章位置
            rect = fitz.Rect(
                pdf_x - half_size,
                pdf_y - half_size,
                pdf_x + half_size,
                pdf_y + half_size
            )
            
            # 插入半透明印章（已在图片处理时设置了60%透明度）
            # 这样文字可以透过印章显示，实现真实盖章效果
            page.insert_image(
                rect, 
                stream=img_bytes.getvalue(), 
                overlay=True,  # 作为前景层，确保彩色打印
                keep_proportion=True
            )
            
            # 保存文档
            output_doc.save(save_path, garbage=4, deflate=True)
            output_doc.close()
            
            messagebox.showinfo("成功", f"PDF已保存至:\n{save_path}")
            
        except Exception as e:
            messagebox.showerror("错误", f"保存PDF失败：{str(e)}")

def main():
    root = tk.Tk()
    app = PDFStampApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
