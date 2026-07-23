import netCDF4 as nc
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm
import geopandas as gpd
from matplotlib import font_manager
import matplotlib as mpl

font_path = './'
font_prop = font_manager.FontProperties(fname=font_path)
font_manager.fontManager.addfont(font_path)
mpl.rcParams['font.family'] = font_prop.get_name()

nc_file = './'  
dataset = nc.Dataset(nc_file, 'r')
et_data = dataset.variables['FSNO'][0, :, :]*100
lat_data = dataset.variables['LAT'][:]
lon_data = dataset.variables['LON'][:]

et_data_masked = np.ma.masked_invalid(et_data)
print("最小值：", et_data_masked.min())
print("最大值：", et_data_masked.max())


colors_et_warm = ["#001a33", "#002b5c", "#003d85", "#004fae", "#0061d7", "#3384e0", "#66a7e9", "#99caf2", "#ccecff", "#e6f7ff"]


cmap = LinearSegmentedColormap.from_list("et_warm_colors", colors_et_warm, N=7)
vmin = -50
vmax = -15
levels = np.linspace(vmin, vmax, 8)
norm = BoundaryNorm(boundaries=levels, ncolors=7)

shp_path = './'
loessPlateauRegion = gpd.read_file(shp_path).to_crs("EPSG:4326")

fig, ax = plt.subplots(figsize=(12, 6))
lon_min, lon_max = 98.55, 101.8
lat_min, lat_max = 37.7, 39.6

img = ax.imshow(
    et_data_masked,
    cmap=cmap,
    norm=norm,
    extent=[np.min(lon_data), np.max(lon_data),
            np.min(lat_data), np.max(lat_data)],
    origin='lower'
)

ax.set_xlim(lon_min, lon_max)
ax.set_ylim(lat_min, lat_max)


ax.set_title(r'ΔFSNO', x=0.5, y=0.92, fontsize=18, fontweight='bold')
ax.set_xticklabels([])
ax.set_yticklabels([])
ax.tick_params(left=False, bottom=False)


cbar = fig.colorbar(img, ax=ax, boundaries=levels, ticks=[-45, -40, -35, -30, -25, -20],
                    spacing='proportional', orientation='horizontal',
                    fraction=0.08, pad=0.04, aspect=12)
cbar.outline.set_linewidth(1.5)
for tick in cbar.ax.get_xticklabels():
    tick.set_fontweight('bold')
    tick.set_fontsize(16)
cbar.set_label('ΔFraction snow coveragee', fontsize=18, fontweight='bold')


cbar.outline.set_linewidth(1.5)
cbar_ticks=[-45, -40, -35, -30, -25, -20 ]
for tick in cbar_ticks[:]:
    cbar.ax.axvline(tick, color='black', linewidth=1.5)


for geom in loessPlateauRegion.geometry:
    if geom.geom_type == 'Polygon':
        x, y = geom.exterior.xy
        ax.plot(x, y, color='black', linewidth=1.5)
    elif geom.geom_type == 'MultiPolygon':
        for poly in geom.geoms:
            x, y = poly.exterior.xy
            ax.plot(x, y, color='black', linewidth=1.5)


sig_file = './'

sig_i, sig_j = [], []
with open(sig_file, 'r') as f:
    for line in f:
        if line.startswith("#"):
            continue
        parts = line.strip().split()
        if len(parts) >= 2:
            sig_i.append(int(parts[0]))
            sig_j.append(int(parts[1]))


lat_points = lat_data[sig_i, sig_j]
lon_points = lon_data[sig_i, sig_j]


ax.scatter(lon_points, lat_points, s=5, c='black', edgecolors='black', linewidths=0.5, marker='o', zorder=2, label='Significant')


for spine in ax.spines.values():
    spine.set_linewidth(1.8)
    spine.set_color('black')


# ax.legend(loc='upper right', fontsize=12)

plt.tight_layout()
output_path = './'
plt.savefig(output_path, dpi=600, bbox_inches='tight', pad_inches=0.05)
plt.show()
