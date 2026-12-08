import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import simpledialog
from PIL import Image, ImageTk
import cv2
import numpy as np
import matplotlib.pyplot as plt


# 主視窗
win = tk.Tk()
win.title("AIP-61247062S")
win.geometry("1750x750")
win.resizable(False, False)
win.config(bg="gray")


# 關閉主視窗 & 結束程式
def on_closing():
    win.destroy()
    import sys
    sys.exit(0)


############################################################################################################################


# frame & canvas 設定
def fc_setting(win, x, y):
    frame = tk.Frame(win, width=300, height=300)
    frame.place(x=x, y=y)

    canvas = tk.Canvas(frame, width=300, height=300, bg="white")

    scrollX = tk.Scrollbar(frame, orient="horizontal")
    scrollX.pack(side="bottom", fill="x")
    scrollX.config(command=canvas.xview)

    scrollY = tk.Scrollbar(frame, orient="vertical")
    scrollY.pack(side="right", fill="y")
    scrollY.config(command=canvas.yview)

    canvas.config(xscrollcommand=scrollX.set, yscrollcommand=scrollY.set)
    canvas.pack(side="left")

    return canvas


# 在canvas顯示影像
def draw_canvas(img, canvas):
    w, h = img.size
    tk_img = ImageTk.PhotoImage(img)
    canvas.delete("all")
    canvas.config(scrollregion=(0,0,w,h))
    canvas.create_image(0, 0, anchor="nw", image=tk_img)
    canvas.tk_img = tk_img               


##############################################################################################################################


# 清空功能(檔案路徑與影像)
def clear():
    file_en.delete(0, "end")
    canvas1.delete("all")
    canvas2.delete("all")
    canvas3.delete("all")
    canvas4.delete("all")
    canvas5.delete("all")
    canvas6.delete("all")
    canvas7.delete("all")
    canvas8.delete("all")
    canvas9.delete("all")
    canvas10.delete("all")


# 選擇影像功能
def load_file():
    if file_en.get() == "":
        file_path = filedialog.askopenfilename(filetypes=(("jpg files", "*.jpg"), ("bmp files", "*.bmp"), ("ppm files", "*.ppm"), ("all files", "*.*")))
        file_en.insert(0, file_path) 
    else:
        file_path = filedialog.askopenfilename(filetypes=(("jpg files", "*.jpg"), ("bmp files", "*.bmp"), ("ppm files", "*.ppm"), ("all files", "*.*")))
        file_en.delete(0, "end")
        file_en.insert(0, file_path)
    
    img = Image.open(file_path)
    draw_canvas(img, canvas1)


# 旋轉影像功能
def rotation():
    if file_en.get() == "":
        messagebox.showerror("警告", "請選擇影像!")
    else:
        file_path = file_en.get()
        img = Image.open(file_path)
        rotateImg = img.transpose(Image.ROTATE_180)
        draw_canvas(img, canvas1)
        draw_canvas(rotateImg, canvas2)
        rotateImg.save("result_rotate_180.jpg")


# 灰階影像 & 直方圖功能
def histogram():
    if file_en.get() == "":
        messagebox.showerror("警告", "請選擇影像!")
    else:
        file_path = file_en.get()
        gray_img = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)
        plt.figure(figsize=(5, 4))
        plt.hist(gray_img.ravel(), 256, [0, 256])
        plt.title("Gray Level Image Histogram")
        plt.xlabel("Intensity")
        plt.ylabel("Freqency")
        plt.savefig("result_histogram.jpg", dpi=75)
        plt.clf()
        cv2.imwrite("result_gray_level_image.jpg", gray_img)

        gray_img = Image.open("result_gray_level_image.jpg")
        gray_img_hist = Image.open("result_histogram.jpg")
        draw_canvas(gray_img, canvas3)
        draw_canvas(gray_img_hist, canvas4)


# 高斯雜訊
def gaussian_noise(image, sigma):
    noise = np.zeros(image.shape, dtype=float)
    for i in range(noise.shape[0]):
        for j in range(noise.shape[1] - 1):
            U1 = np.random.random()
            U2 = np.random.random()
            R = np.sqrt(-2 * np.log(U1))
            Theta = 2 * np.pi * U2
            z1 = R * np.cos(Theta) * sigma
            z2 = R * np.sin(Theta) * sigma
            noise[i][j] = noise[i][j] + z1
            noise[i][j+1] = noise[i][j+1] + z2
    noise = noise.astype('uint8')
    cv2.imwrite("result_noise.jpg", noise)
    noise = (noise + 127) % 256

    return noise


# 椒鹽雜訊
def salt_pepper_noise(image, prob):
    noise = np.zeros(image.shape, np.uint8)
    prob = prob / 100
    thres = 1 - prob
    for i in range(noise.shape[0]):
        for j in range(noise.shape[1]):
            randomnum = np.random.random()
            if randomnum < prob:
                noise[i][j] = 0                 
            elif randomnum > thres:
                noise[i][j] = 255             
            else:
                noise[i][j] = noise[i][j]
    cv2.imwrite("result_noise.jpg", noise)

    return noise


# 產生雜訊 & 直方圖功能
def generate_noise(): 
    if file_en.get() == "":
        messagebox.showerror("警告", "請選擇影像!")
    else:
        file_path = file_en.get()
        img = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)

        # 選擇雜訊
        if val.get() == "gaussian_noise":
            sigma = simpledialog.askfloat("請輸入標準差", "標準差(浮點數)", parent=win)
            noise = gaussian_noise(img, sigma)
        elif val.get() == "salt_pepper_noise":
            prob = simpledialog.askfloat("請輸入椒鹽百分比", "百分比(0-100)", parent=win, minvalue=0, maxvalue=100)
            noise = salt_pepper_noise(img, prob)

        plt.figure(figsize=(5, 4))
        plt.hist(noise.ravel(), 256, [0, 256])
        plt.title("Noise Histogram")
        plt.xlabel("Intensity")
        plt.ylabel("Freqency")
        plt.savefig("result_noise_histogram.jpg", dpi=75)
        plt.clf()
        noise = Image.open("result_noise.jpg")
        noise_hist = Image.open("result_noise_histogram.jpg")
        draw_canvas(noise, canvas5)
        draw_canvas(noise_hist, canvas6)
        

# 加入雜訊 & 直方圖功能
def add_noise():
    if file_en.get() == "":
        messagebox.showerror("警告", "請選擇影像!")
    else:
        file_path = file_en.get()
        img = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)
        noise = cv2.imread("result_noise.jpg", cv2.IMREAD_GRAYSCALE)
        noise_img = img + noise


        cv2.imwrite("result_noise_image.jpg", noise_img)

        plt.figure(figsize=(5, 4))
        plt.hist(noise_img.ravel(), 255, [0, 255])
        plt.title("Noise Image Histogram")
        plt.xlabel("Intensity")
        plt.ylabel("Freqency")
        plt.savefig("result_noise_image_histogram.jpg", dpi=75)
        plt.clf()
        noise_img = Image.open('result_noise_image.jpg')
        noise_img_hist = Image.open('result_noise_image_histogram.jpg')
        draw_canvas(noise_img, canvas7)
        draw_canvas(noise_img_hist, canvas8)


# 卷積運算
def convolution(image, kernel):
    img_height, img_width = image.shape
    kernel_height, kernel_width = kernel.shape

    convolution_height = img_height - kernel_height + 1
    convolution_width = img_width - kernel_width + 1
    convolution_image = np.zeros((convolution_height, convolution_width), dtype=np.float32)

    for i in range(convolution_height):
        for j in range(convolution_width):
            convolution_image[i, j] = np.sum(image[i:i+kernel_height, j:j+kernel_width] * kernel)

    return convolution_image


# 影像平滑化功能
def image_smoothing():
    if file_en.get() == "":
        messagebox.showerror("警告", "請選擇影像!")
    else:
        file_path = file_en.get()
        gray_img = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)

        kernel_element = simpledialog.askstring("請輸入kernel元素", "請先在記事本內輸入kernel，再複製到此欄位，元素間以空白鍵分隔，輸入下一列時請換行:", parent=win)
        kernel = np.array([list(map(float, row.split(" "))) for row in kernel_element.split("\n")])
        kernel = kernel / np.sum(kernel)

        smooth_img = convolution(gray_img, kernel) 
        cv2.imwrite("result_smooth_image.jpg", smooth_img)
        smooth_img = Image.open("result_smooth_image.jpg")
        draw_canvas(smooth_img, canvas2)


# 邊緣偵測功能(Sobel)
def edge_detecting():
    if file_en.get() == "":
        messagebox.showerror("警告", "請選擇影像!")
    else:
        file_path = file_en.get()
        gray_img = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)

        kernel_element_x = simpledialog.askstring("請輸入水平方向kernel", "請先在記事本內輸入kernel，再複製到此欄位，元素間以空白鍵分隔，輸入下一列時請換行:", parent=win)
        kernel_element_y = simpledialog.askstring("請輸入垂直方向kernel", "請先在記事本內輸入kernel，再複製到此欄位，元素間以空白鍵分隔，輸入下一列時請換行:", parent=win)
        
        if kernel_element_x == "" or kernel_element_y == "" :
            messagebox.showerror("警告", "請輸入kernel!")
        else:
            kernel_x = np.array([list(map(float, row.split(" "))) for row in kernel_element_x.split("\n")])
            kernel_y = np.array([list(map(float, row.split(" "))) for row in kernel_element_y.split("\n")])

            edge_x = convolution(gray_img, kernel_x)
            edge_y = convolution(gray_img, kernel_y)

            edge_magnitude = np.sqrt(edge_x**2 + edge_y**2)
            edge_threshold = 200
            edge_detecting_img = np.uint8(edge_magnitude > edge_threshold) * 255
            cv2.imwrite("result_edge_detecting_image.jpg", edge_detecting_img)
            edge_detecting_img = Image.open("result_edge_detecting_image.jpg")
            draw_canvas(edge_detecting_img, canvas2)


# 直方圖均化功能
def histogram_equalization():
    if file_en.get() == "":
        messagebox.showerror("警告", "請選擇影像!")
    else:
        file_path = file_en.get()
        gray_img = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)
        
        # step1
        height, width = gray_img.shape
        total_pixel = height * width
        hist_array = np.zeros(256)
        cum_hist_array = np.zeros(256)
        hist_equal_array = np.zeros(256)
        hist_equal_img = np.zeros(gray_img.shape)

        # step2
        for i in range(height):
            for j in range(width):
                for k in range(256):
                    if gray_img[i, j] == k:
                        hist_array[k] = hist_array[k] + 1

        min_intensity = 0
        for k in range(256):
            if hist_array[k] > 0:
                min_intensity = k
                break

        # step3
        cum_hist_array[0] = hist_array[0]
        for i in range(1, 256):
            cum_hist_array[i] = cum_hist_array[i-1] + hist_array[i]
        min_cum_hist = cum_hist_array[min_intensity]

        # step4
        for i in range(256):
            x = cum_hist_array[i] - min_cum_hist
            y = total_pixel - min_cum_hist
            hist_equal_array[i] = np.round(x / y * 255)

        # step5
        for i in range(height):
            for j in range(width):
                for k in range(256):
                    if gray_img[i, j] == k:
                        hist_equal_img[i, j] = hist_equal_array[k]
        hist_equal_img = hist_equal_img.astype(np.uint8)

        plt.figure(figsize=(5, 4))
        plt.hist(hist_equal_img.ravel(), 256, [0, 256])
        plt.title("Histogram Equalization")
        plt.xlabel("Intensity")
        plt.ylabel("Freqency")
        plt.savefig("result_histogram_equalization.jpg", dpi=75)
        plt.clf()
        cv2.imwrite("result_histogram_equalization_image.jpg", hist_equal_img)
        hist_equal_img = Image.open("result_histogram_equalization_image.jpg")
        hist_equal = Image.open("result_histogram_equalization.jpg")
        draw_canvas(hist_equal_img, canvas9)
        draw_canvas(hist_equal, canvas10)


##########################################################################################################################


# Entry
file_en = tk.Entry(width=40)
file_en.place(x=70, y=5)


# Button
clear_btn = tk.Button(text="清空", command=clear)
clear_btn.place(x=405, y=0)

load_file_btn = tk.Button(text="選擇影像", command=load_file)
load_file_btn.place(x=10, y=0)

rotation_btn = tk.Button(text="旋轉影像", command=rotation)
rotation_btn.place(x=10, y=30)

histogram_btn = tk.Button(text="灰階影像 & 直方圖", command=histogram)
histogram_btn.place(x=360, y=30)

val = tk.StringVar()
gaussian_noise_radio_btn = tk.Radiobutton(win, text="高斯雜訊", variable=val, value="gaussian_noise", bg="gray")
gaussian_noise_radio_btn.place(x=830, y=30)
gaussian_noise_radio_btn.select()
salt_pepper_noise_radio_btn = tk.Radiobutton(win, text="椒鹽雜訊", variable=val, value="salt_pepper_noise", bg="gray")
salt_pepper_noise_radio_btn.place(x=910, y=30)
salt_pepper_noise_radio_btn.select()

generate_gaussian_noise_btn = tk.Button(text="產生雜訊 & 直方圖", command=generate_noise)
generate_gaussian_noise_btn.place(x=710, y=30)

add_gaussian_noise_btn = tk.Button(text="加入雜訊 & 直方圖", command=add_noise)
add_gaussian_noise_btn.place(x=1060, y=30)

smooth_btn = tk.Button(text="影像平滑化", command=image_smoothing)
smooth_btn.place(x=80, y=30)

edge_detecting_btn = tk.Button(text="邊緣偵測", command=edge_detecting)
edge_detecting_btn.place(x=165, y=30)

histogram_btn = tk.Button(text="直方圖均衡化", command=histogram_equalization)
histogram_btn.place(x=1410, y=30)


# Canvas
canvas1 = fc_setting(win, 10, 60)
canvas2 = fc_setting(win, 10, 400)
canvas3 = fc_setting(win, 360, 60)
canvas4 = fc_setting(win, 360, 400)
canvas5 = fc_setting(win, 710, 60)
canvas6 = fc_setting(win, 710, 400)
canvas7 = fc_setting(win, 1060, 60)
canvas8 = fc_setting(win, 1060, 400)
canvas9 = fc_setting(win, 1410, 60)
canvas10 = fc_setting(win, 1410, 400)


####################################################################################################################


win.protocol("WM_DELETE_WINDOW", func=on_closing)
win.mainloop()