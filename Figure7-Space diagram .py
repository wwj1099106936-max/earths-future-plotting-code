import netCDF4 as nc
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm
import geopandas as gpd
from matplotlib import font_manager
import matplotlib as mpl
import rasterio
from rasterio.mask import mask
from shapely.geometry import box


font_path = './'
font_prop = font_manager.FontProperties(fname=font_path)
font_manager.fontManager.addfont(font_path)
mpl.rcParams['font.family'] = font_prop.get_name()


nc_file = './'  
dataset = nc.Dataset(nc_file, 'r')
et_data = dataset.variables['ET'][0, :, :]
lat_data = dataset.variables['LAT'][:]
lon_data = dataset.variables['LON'][:]


et_data_masked = np.ma.masked_invalid(et_data)
print("最小值：", et_data_masked.min())
print("最大值：", et_data_masked.max())


#colors_et_warm = ["#196666", "#1f7a7a", "#29a3a3", "#2eb8b8", "#33cccc", "#47d1d1", "#70dbdb", "#99e6e6", "#d6f5f5"]
colors_et_warm = ["#fff0db", "#ffdebf", "#ffcb9e", "#ffb67d", "#ff9c4c", "#ff7e1a", "#e86300", "#c04800", "#962f00"]
cmap = LinearSegmentedColormap.from_list("et_warm_colors", colors_et_warm, N=8)
vmin = 0
vmax = 16
levels = np.linspace(vmin, vmax, 9)
norm = BoundaryNorm(boundaries=levels, ncolors=8)


shp_path = './'
loessPlateauRegion = gpd.read_file(shp_path).to_crs("EPSG:4326")


river_shp_path = '/mnt/g/All-Data/HeiHe-analysis/2/Figure1/Picture1/YLX/ACC5000/SLH/SLH_HH.shp'
river = gpd.read_file(river_shp_path).to_crs("EPSG:4326")


#shade_tif = './'
#extent = [np.min(lon_data), np.max(lon_data), np.min(lat_data), np.max(lat_data)]
#bbox = box(extent[0], extent[2], extent[1], extent[3])
#bbox_gdf = gpd.GeoDataFrame({'geometry': [bbox]}, crs="EPSG:4326")

# with rasterio.open(shade_tif) as src:
    # out_image, out_transform = mask(src, bbox_gdf.geometry, crop=True, all_touched=True, filled=True, nodata=0)
    # shade_clipped = np.squeeze(out_image).astype(np.float32)
    # shade_clipped[shade_clipped == 0] = np.nan


#shade_clipped_flip = np.flipud(shade_clipped)


#shade_norm = (shade_clipped_flip - np.nanmin(shade_clipped_flip)) / (np.nanmax(shade_clipped_flip) - np.nanmin(shade_clipped_flip))
#shade_gamma = np.power(shade_norm, 1.0)


#arcgis_shadow_cmap = LinearSegmentedColormap.from_list(
    #'arcgis_shadow',
    #[
        #(0.0, '#ffffff'),
        #(0.3, '#b3b3b3'),
        #(0.5, '#666666'),
        #(0.6, '#1a1a1a'),
        #(1.0, '#000000') 
    #]
#)


#x_min, y_max = out_transform[2], out_transform[5]
#pixel_size_x, pixel_size_y = out_transform[0], out_transform[4]
#height, width = shade_clipped.shape
#shade_extent = [x_min, x_min + width * pixel_size_x, y_max + height * pixel_size_y, y_max]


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


#ax.imshow(
    #shade_gamma,
    #cmap=arcgis_shadow_cmap,
    #extent=shade_extent,
    #origin='lower',
    #alpha=0.7,
    #interpolation='none'
#)


ax.set_title(r'ΔET', x=0.5, y=0.92, fontsize=18, fontweight='bold')
ax.set_xticklabels([])
ax.set_yticklabels([])
ax.tick_params(left=False, bottom=False)


cbar = fig.colorbar(img, ax=ax, boundaries=levels, ticks=[2, 4, 6, 8, 10, 12, 14],
                    spacing='proportional', orientation='horizontal',
                    fraction=0.08, pad=0.04, aspect=12)
cbar.outline.set_linewidth(1.5)
for tick in cbar.ax.get_xticklabels():
    tick.set_fontweight('bold')
    tick.set_fontsize(16)
cbar.set_label('ΔET', fontsize=18, fontweight='bold')
for tick in [2, 4, 6, 8, 10, 12, 14]:
    cbar.ax.axvline(tick, color='black', linewidth=1.5)


for geom in loessPlateauRegion.geometry:
    if geom.geom_type == 'Polygon':
        x, y = geom.exterior.xy
        ax.plot(x, y, color='black', linewidth=1.5)
    elif geom.geom_type == 'MultiPolygon':
        for poly in geom.geoms:
            x, y = poly.exterior.xy
            ax.plot(x, y, color='black', linewidth=1.5)


for geom in river.geometry:
    if geom.geom_type == 'LineString':
        x, y = geom.xy
        ax.plot(x, y, color='#0040ff', linewidth=2)
    elif geom.geom_type == 'MultiLineString':
        for line in geom.geoms:
            x, y = line.xy
            ax.plot(x, y, color='#0040ff', linewidth=2)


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
ax.scatter(lon_points, lat_points, s=8, c='black', edgecolors='black', linewidths=0.5, marker='o', zorder=2)


for spine in ax.spines.values():
    spine.set_linewidth(2)
    spine.set_color('black')


plt.tight_layout()
output_path = './'
plt.savefig(output_path, dpi=600, bbox_inches='tight', pad_inches=0.05)
plt.show()
