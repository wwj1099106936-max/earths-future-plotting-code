import netCDF4 as nc
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm
import geopandas as gpd
from matplotlib import font_manager
import matplotlib as mpl

# 设置字体
font_path = './'
font_prop = font_manager.FontProperties(fname=font_path)
font_manager.fontManager.addfont(font_path)
mpl.rcParams['font.family'] = font_prop.get_name()

# 读取NetCDF文件和变量
nc_file = './'  
dataset = nc.Dataset(nc_file, 'r')
et_data = dataset.variables['FSNO'][0, :, :]
lat_data = dataset.variables['LAT'][:]
lon_data = dataset.variables['LON'][:]

# 掩膜NaN值
et_data_masked = np.ma.masked_invalid(et_data)
print("最小值：", et_data_masked.min())
print("最大值：", et_data_masked.max())

# 适合FSNO（蒸散发）可视化的暖色调颜色，从浅黄到深红
colors_et_warm = ['#f2f9ff', '#d1eaff', '#addbff', '#89caff', '#64baff',
 '#3faaff', '#1a9aff', '#007bd4', '#005ca9', '#003f7f']

# 构建 colormap
cmap = LinearSegmentedColormap.from_list("et_warm_colors", colors_et_warm, N=8)

# 值范围和色阶
vmin = 0
vmax = 80
levels = np.linspace(vmin, vmax, 9)
norm = BoundaryNorm(boundaries=levels, ncolors=8)

# 读取边界 shapefile
shp_path = './'
loessPlateauRegion = gpd.read_file(shp_path).to_crs("EPSG:4326")

# 创建图形
fig, ax = plt.subplots(figsize=(12, 6))
img = ax.imshow(et_data_masked, cmap=cmap, norm=norm,
                extent=[np.min(lon_data), np.max(lon_data), 
                        np.min(lat_data), np.max(lat_data)],
                origin='lower')

# 设置标题和坐标轴
ax.set_title(r'Obs', x=0.5, y=0.92, fontsize=18, fontweight='bold')
ax.set_xticklabels([])
ax.set_yticklabels([])
ax.tick_params(left=False, bottom=False)

# 添加颜色条，仅显示5个刻度
cbar = fig.colorbar(img, ax=ax, boundaries=levels, ticks=[ 10, 20, 30, 40, 50, 60, 70 ],
                    spacing='proportional', orientation='horizontal',
                    fraction=0.08, pad=0.04, aspect=12)
# 设置色标边框线粗细
cbar.outline.set_linewidth(1.5)
cbar_ticks=[ 10, 20, 30, 40, 50, 60, 70 ]
for tick in cbar_ticks[:]:
    cbar.ax.axvline(tick, color='black', linewidth=1.5)

# 设置刻度字体大小和加粗
#for tick in cbar.ax.xaxis.get_major_ticks():
    ##tick.label.set_fontproperties(font_prop)
    #tick.label.set_fontsize(16)
    #tick.label.set_fontweight('bold')
# 设置颜色条刻度数字加粗
for tick in cbar.ax.get_xticklabels():
    tick.set_fontweight('bold')  # 设置为加粗
    tick.set_fontsize(16)  # 可选，设置字体大小
    
    
# 设置色标单位标签
cbar.set_label('Fraction Snow Coverage', fontsize=18, fontweight='bold')

# 绘制边界线
for geom in loessPlateauRegion.geometry:
    if geom.geom_type == 'Polygon':
        x, y = geom.exterior.xy
        ax.plot(x, y, color='black', linewidth=1.5)
    elif geom.geom_type == 'MultiPolygon':
        for poly in geom.geoms:
            x, y = poly.exterior.xy
            ax.plot(x, y, color='black', linewidth=1.5)

plt.tight_layout()

# 设置图框线宽
for spine in ax.spines.values():
    spine.set_linewidth(1.8)  # 设置图框线宽度
    spine.set_color('black')  # 可选：设置图框颜色为黑色

# 保存图像（紧凑、高清、白边最小）
output_path = './'
plt.savefig(output_path, dpi=300, bbox_inches='tight', pad_inches=0.05)

plt.show()
