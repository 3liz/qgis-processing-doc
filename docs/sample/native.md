# QGIS (native c++)

**Version:** `3.40.1`
**Provider id:** `native`
**Algorithms:** 4

## Contents

- **Raster analysis**
    - [Zonal statistics](#zonal-statistics)
- **Vector general**
    - [Join attributes (legacy)](#join-attributes-legacy)
- **Vector geometry**
    - [Buffer](#buffer)
    - [Centroids](#centroids)

## Raster analysis

### Zonal statistics

`native:zonalstatisticsfb`

Calculates statistics of a raster layer within the zones of a vector layer.

**Tags:** `raster`, `statistics`, `zonal`, `aggregate`

#### Input parameters

| Name | Type | Description | Default | Flags |
| ---- | ---- | ----------- | ------- | ----- |
| `INPUT` | `source` | Vector layer with zones | — | — |
| `INPUT_RASTER` | `raster` | Raster layer | — | — |
| `RASTER_BAND` | `band` | Raster band | `1` | — |
| `COLUMN_PREFIX` | `string` | Output column prefix | `_` | `optional` |
| `OUTPUT` | `sink` | Zonal statistics | — | — |

#### Outputs

| Name | Type | Description |
| ---- | ---- | ----------- |
| `OUTPUT` | `outputVector` | Zonal statistics |

[Read more](https://docs.qgis.org/latest/en/docs/user_manual/processing_algs/qgis/rasteranalysis.html#zonal-statistics)

---

## Vector general

### Join attributes (legacy)

`native:oldjoin`

Legacy attribute join kept for backward compatibility.

#### Input parameters

| Name | Type | Description | Default | Flags |
| ---- | ---- | ----------- | ------- | ----- |
| `INPUT` | `source` | Input layer | — | — |
| `FIELD` | `field` | Table field | — | — |
| `OUTPUT` | `sink` | Joined layer | — | — |

#### Outputs

| Name | Type | Description |
| ---- | ---- | ----------- |
| `OUTPUT` | `outputVector` | Joined layer |

#### Flags

`⚠️ deprecated` `⚠️ known issues`

---

## Vector geometry

### Buffer

`native:buffer`

Computes a buffer area for all the features in an input layer.

This algorithm computes a buffer area for all the features in an input layer, using a fixed or data defined distance.
It is possible to use a negative distance for polygon input layers. In this case the buffer will result in a smaller polygon.

**Tags:** `buffer`, `grow`, `distance`, `dissolve`

#### Input parameters

| Name | Type | Description | Default | Flags |
| ---- | ---- | ----------- | ------- | ----- |
| `INPUT` | `source` | Input layer | — | — |
| `DISTANCE` | `distance` | Distance | `10.0` | — |
| `SEGMENTS` | `number` | Segments | `5` | `advanced` |
| `DISSOLVE` | `boolean` | Dissolve result | `false` | `advanced` |
| `END_CAP_STYLE` | `enum` | End cap style | `0` | `optional` `advanced` |
| `OUTPUT` | `sink` | Buffered | `""` | — |

#### Outputs

| Name | Type | Description |
| ---- | ---- | ----------- |
| `OUTPUT` | `outputVector` | Buffered |

[Read more](https://docs.qgis.org/latest/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html#buffer)

---

### Centroids

`native:centroids`

Creates a point layer with the centroids of input geometries.

**Tags:** `centroid`, `center`, `point`, `middle`

#### Input parameters

| Name | Type | Description | Default | Flags |
| ---- | ---- | ----------- | ------- | ----- |
| `INPUT` | `source` | Input layer | — | — |
| `ALL_PARTS` | `boolean` | Create centroid for each part | `false` | — |
| `OUTPUT` | `sink` | Centroids | — | — |

#### Outputs

| Name | Type | Description |
| ---- | ---- | ----------- |
| `OUTPUT` | `outputVector` | Centroids |

---

