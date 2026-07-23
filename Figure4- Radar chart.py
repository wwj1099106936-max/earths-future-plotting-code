import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib import rcParams
import matplotlib.font_manager as font_manager

# 设置新罗马字体
font_path = '/usr/share/fonts/truetype/msttcorefonts/Times_New_Roman.ttf'
font_prop = font_manager.FontProperties(fname=font_path, size=12, weight='bold')
rcParams['font.family'] = font_prop.get_name()

# 定义指标、角度
labels = ['R²', 'RMSE', 'NSE']
num_vars = len(labels)
angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
angles += angles[:1]  # 闭合

# 指标标准化函数（不同量纲统一半径）
def normalize(values):
    r2_nse = [v if i != 1 else 1 - v / 10 for i, v in enumerate(values)]  # RMSE反向，且标准化
    return r2_nse + r2_nse[:1]

# 数据
cold_daily = []
cold_hourly = []
warm_daily = []
warm_hourly = []

# 统一标准化
data_cold_daily = normalize(cold_daily)
data_cold_hourly = normalize(cold_hourly)
data_warm_daily = normalize(warm_daily)
data_warm_hourly = normalize(warm_hourly)

# 画布设置
fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
#plt.title('Model Performance Comparison Across Seasons', fontsize=16, fontweight='bold', fontproperties=font_prop, pad=20)

# 绘图函数
def plot_data(data, label, color, linestyle):
    ax.plot(angles, data, color=color, linewidth=4, linestyle=linestyle, label=label)
    ax.fill(angles, data, color=color, alpha=0.15)

# 绘制四组数据
plot_data(data_cold_daily, 'Cold Season - Daily', '#0000ff', 'dotted')
plot_data(data_cold_hourly, 'Cold Season - Hourly', '#33ccff', 'solid')
plot_data(data_warm_daily, 'Warm Season - Daily', '#ff0000', 'dotted')
plot_data(data_warm_hourly, 'Warm Season - Hourly', '#ff3385', 'solid')

# 自定义网格
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1)
ax.set_rlabel_position(0)

# 设置指标标签
#ax.set_xticks(angles[:-1])
#ax.set_xticklabels(labels, fontproperties=font_prop, fontsize=18, fontweight='bold')

# 设置指标标签
ax.set_xticks(angles[:-1])
ax.set_xticklabels([])  # 清空默认标签，避免重叠

# 手动添加标签，1.08 控制偏移量
for i, label in enumerate(labels):
    angle_rad = angles[i]
    ax.text(angle_rad, 1.08, label, fontsize=25, fontproperties=font_prop, fontweight='bold', 
            ha='center', va='center')


# 自定义径向刻度（统一圆形结构，内部不同指标不同比例）
ax.set_yticklabels([])  # 不显示默认刻度

# 手动添加不同指标的刻度
for i, label in enumerate(labels):
    angle_rad = angles[i]
    if label in ['R²', 'NSE']:
        ticks = np.linspace(0, 1, 5)[1:-1]  # 去掉0和1
        for tick in ticks:
            ax.text(angle_rad, tick, f'{tick:.1f}', ha='center', va='center', fontsize=20, fontproperties=font_prop, fontweight='bold')

    if label == 'RMSE':
        ticks = np.linspace(0, 10, 6)[1:-1]  # 去掉0和10
        for tick in ticks:
            norm_tick = 1 - tick / 10
            ax.text(angle_rad, norm_tick, f'{tick:.1f}', ha='center', va='center', fontsize=20, fontproperties=font_prop, fontweight='bold')

# 网格线加粗
for grid in ax.yaxis.get_gridlines():
    grid.set_linewidth(2)
    grid.set_color('grey')
    grid.set_linestyle('--')

# 图例
legend_elements = [

    Line2D([0], [0], color='#0000ff', linestyle='dotted', lw=2.5, label='Cold Season - Daily'),
    Line2D([0], [0], color='#33ccff', linestyle='solid', lw=2.5, label='Cold Season - Hourly'),
    Line2D([0], [0], color='#ff0000', linestyle='dotted', lw=2.5, label='Warm Season - Daily'),
    Line2D([0], [0], color='#ff3385', linestyle='solid', lw=2.5, label='Warm Season - Hourly')
]
ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=11, prop=font_prop)

# 其他美化
ax.spines['polar'].set_linewidth(1.5)
ax.grid(True)

plt.tight_layout()
plt.show()
