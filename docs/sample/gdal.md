# GDAL

**Version:** `3.9.2`
**Provider id:** `gdal`
**Algorithms:** 1

## Contents

- **Raster analysis**
    - [Hillshade](#hillshade)

## Raster analysis

### Hillshade

`gdal:hillshade`

Outputs a raster with a shaded relief from an input DEM raster.

Outputs a raster with a nice shaded relief effect. It is very useful for visualizing terrain. The color of a pixel is computed from the azimuth and altitude of a simulated light source.

**Tags:** `dem`, `hillshade`, `relief`, `terrain`, `raster`

#### Input parameters

| Name | Type | Description | Default | Flags |
| ---- | ---- | ----------- | ------- | ----- |
| `INPUT` | `raster` | Input layer | — | — |
| `BAND` | `band` | Band number | `1` | — |
| `Z_FACTOR` | `number` | Z factor (vertical exaggeration) | `1.0` | — |
| `AZIMUTH` | `number` | Azimuth of the light | `315.0` | `advanced` |
| `ALTITUDE` | `number` | Altitude of the light | `45.0` | `advanced` |
| `OUTPUT` | `rasterDestination` | Hillshade | — | — |

#### Outputs

| Name | Type | Description |
| ---- | ---- | ----------- |
| `OUTPUT` | `outputRaster` | Hillshade |

[Read more](https://gdal.org/programs/gdaldem.html)

---

