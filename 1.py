import tkinter as tk
import math



def draw_bezier(canvas, p0, p1, p2, p3, segments=100, **kwargs):
    """绘制三次贝塞尔曲线"""
    points = []
    for i in range(segments + 1):
        t = i / segments
        # 三次贝塞尔曲线公式
        x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
        y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
        points.extend([x, y])
    canvas.create_line(points, **kwargs)


def bezier_point(t, p0, p1, p2, p3):
    """计算贝塞尔曲线上的点"""
    x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
    y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
    return (x, y)


def bezier_derivative(t, p0, p1, p2, p3):
    """计算贝塞尔曲线的一阶导数（切线向量）"""
    dx = 3 * (1 - t) ** 2 * (p1[0] - p0[0]) + 6 * (1 - t) * t * (p2[0] - p1[0]) + 3 * t ** 2 * (p3[0] - p2[0])
    dy = 3 * (1 - t) ** 2 * (p1[1] - p0[1]) + 6 * (1 - t) * t * (p2[1] - p1[1]) + 3 * t ** 2 * (p3[1] - p2[1])
    return (dx, dy)


def bezier_second_derivative(t, p0, p1, p2, p3):
    """计算贝塞尔曲线的二阶导数"""
    d2x = 6 * (1 - t) * (p2[0] - 2 * p1[0] + p0[0]) + 6 * t * (p3[0] - 2 * p2[0] + p1[0])
    d2y = 6 * (1 - t) * (p2[1] - 2 * p1[1] + p0[1]) + 6 * t * (p3[1] - 2 * p2[1] + p1[1])
    return (d2x, d2y)


def curvature(t, p0, p1, p2, p3):
    """计算贝塞尔曲线在参数t处的曲率"""
    # 计算一阶导数（切线向量）
    d = bezier_derivative(t, p0, p1, p2, p3)
    dx, dy = d

    # 计算二阶导数
    d2 = bezier_second_derivative(t, p0, p1, p2, p3)
    d2x, d2y = d2

    # 计算曲率公式的分子和分母
    numerator = abs(dx * d2y - dy * d2x)
    denominator = (dx ** 2 + dy ** 2) ** 1.5

    # 避免除以零和无效值
    if denominator < 1e-10:
        return 0.0

    return numerator / denominator


def find_max_curvature(p0, p1, p2, p3, segments=100):
    """查找曲线上的最大曲率及其位置"""
    max_curvature = 0
    max_t = 0

    for i in range(segments + 1):
        t = i / segments
        k = curvature(t, p0, p1, p2, p3)
        if k > max_curvature:
            max_curvature = k
            max_t = t

    return max_curvature, max_t


def adjust_curve(p0, p1, p2, p3, min_curvature, max_curvature, step=0.05, max_iter=10):
    """调整曲线以满足曲率要求"""
    # 计算原始最大曲率
    orig_max_curv, orig_max_t = find_max_curvature(p0, p1, p2, p3)

    # 检查曲率是否在范围内
    if orig_max_curv > max_curvature:
        return None, None, f"错误：曲率过大 ({orig_max_curv:.4f} > {max_curvature:.4f})"

    # 如果曲率已经大于最小值，不需要调整
    if orig_max_curv >= min_curvature:
        return p0, p3, None

    # 保存原始点
    orig_p0, orig_p3 = p0, p3
    new_p0, new_p3 = p0, p3

    # 调整起点和终点
    for _ in range(max_iter):
        # 起点沿控制点方向移动（向控制点1靠近）
        dir_start = (p1[0] - new_p0[0], p1[1] - new_p0[1])
        length_start = math.sqrt(dir_start[0] ** 2 + dir_start[1] ** 2)
        if length_start > 0:
            unit_dir_start = (dir_start[0] / length_start, dir_start[1] / length_start)
            # 移动起点使其更靠近控制点1
            new_p0 = (new_p0[0] + step * unit_dir_start[0],
                      new_p0[1] + step * unit_dir_start[1])

        # 终点沿控制点方向移动（向控制点2靠近）
        dir_end = (p2[0] - new_p3[0], p2[1] - new_p3[1])
        length_end = math.sqrt(dir_end[0] ** 2 + dir_end[1] ** 2)
        if length_end > 0:
            unit_dir_end = (dir_end[0] / length_end, dir_end[1] / length_end)
            # 移动终点使其更靠近控制点2
            new_p3 = (new_p3[0] + step * unit_dir_end[0],
                      new_p3[1] + step * unit_dir_end[1])

        # 计算新的最大曲率
        new_max_curv, _ = find_max_curvature(new_p0, p1, p2, new_p3)

        # 检查是否满足最小曲率要求
        if new_max_curv >= min_curvature:
            return new_p0, new_p3, None

    # 如果达到最大迭代次数仍未满足要求
    return new_p0, new_p3, f"警告：未达到最小曲率 ({new_max_curv:.4f} < {min_curvature:.4f})"


# 创建主窗口
root = tk.Tk()
root.title("贝塞尔曲线曲率调整")

# 创建画布
canvas = tk.Canvas(root, width=1000, height=1000, bg="white")
canvas.pack()

# 定义控制点 (起点, 控制点1, 控制点2, 终点)
p0 = (100, 100)  # 起点
p1 = (100, 1000)  # 控制点1
p2 = (100, 1000)  # 控制点2
p3 = (1000, 1000)  # 终点

# 设置曲率阈值
MAX_CURVATURE = 0.02  # 最大允许曲率
MIN_CURVATURE = 0.005  # 最小允许曲率

# 调整曲线
new_p0, new_p3, error_msg = adjust_curve(p0, p1, p2, p3, MIN_CURVATURE, MAX_CURVATURE, step=5, max_iter=100)

# 绘制控制点和连线（始终绘制原始控制线）
canvas.create_line(p0, p1, fill="gray", dash=(4, 2))  # 起点到控制点1
canvas.create_line(p2, p3, fill="gray", dash=(4, 2))  # 控制点2到终点

# 绘制原始曲线（虚线）
draw_bezier(canvas, p0, p1, p2, p3, fill="blue", width=1, dash=(4, 2))

# 绘制控制点（始终显示原始控制点）
canvas.create_oval(p0[0] - 5, p0[1] - 5, p0[0] + 5, p0[1] + 5, fill="red")  # 起点
canvas.create_oval(p3[0] - 5, p3[1] - 5, p3[0] + 5, p3[1] + 5, fill="red")  # 终点
canvas.create_oval(p1[0] - 5, p1[1] - 5, p1[0] + 5, p1[1] + 5, fill="green")  # 控制点1
canvas.create_oval(p2[0] - 5, p2[1] - 5, p2[0] + 5, p2[1] + 5, fill="green")  # 控制点2

# 如果有调整，绘制调整后的曲线
if new_p0 and new_p3 :
    # 绘制调整后的曲线
    draw_bezier(canvas, new_p0, p1, p2, new_p3, fill="red", width=2, smooth=True)

    # 绘制调整后的起点和终点
    canvas.create_oval(new_p0[0] - 5, new_p0[1] - 5, new_p0[0] + 5, new_p0[1] + 5, fill="purple")  # 新起点
    canvas.create_oval(new_p3[0] - 5, new_p3[1] - 5, new_p3[0] + 5, new_p3[1] + 5, fill="purple")  # 新终点

    # 添加说明文本
    orig_max_curv, orig_max_t = find_max_curvature(p0, p1, p2, p3)
    new_max_curv, new_max_t = find_max_curvature(new_p0, p1, p2, new_p3)

    canvas.create_text(500, 400, text=f"原始最大曲率: {orig_max_curv:.4f} (t={orig_max_t:.2f})", fill="blue")
    canvas.create_text(500, 420, text=f"调整后最大曲率: {new_max_curv:.4f} (t={new_max_t:.2f})", fill="red")

    if error_msg:
        canvas.create_text(500, 440, text=error_msg, fill="red")
    else:
        canvas.create_text(500, 440, text=f"调整后曲率满足要求 (>{MIN_CURVATURE:.4f})", fill="green")
else:
    # 没有调整或调整失败，只显示原始曲线
    draw_bezier(canvas, p0, p1, p2, p3, fill="blue", width=2, smooth=True)

    # 显示原始曲线信息
    orig_max_curv, orig_max_t = find_max_curvature(p0, p1, p2, p3)
    canvas.create_text(500, 400, text=f"原始最大曲率: {orig_max_curv:.4f} (t={orig_max_t:.2f})", fill="blue")

    if orig_max_curv > MAX_CURVATURE:
        canvas.create_text(500, 420, text=f"错误：曲率过大 ({orig_max_curv:.4f} > {MAX_CURVATURE:.4f})", fill="red")
    elif orig_max_curv < MIN_CURVATURE:
        canvas.create_text(500, 420, text=f"警告：曲率过小 ({orig_max_curv:.4f} < {MIN_CURVATURE:.4f})", fill="orange")
    else:
        canvas.create_text(500, 420, text=f"曲率满足要求 ({MIN_CURVATURE:.4f} - {MAX_CURVATURE:.4f})", fill="green")

    if error_msg:
        canvas.create_text(500, 440, text=error_msg, fill="red")




root.mainloop()