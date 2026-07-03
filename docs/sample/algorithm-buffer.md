> Provider: **QGIS (native c++)** (`native`) · Group: **Vector geometry**

# Buffer

`native:buffer`

Computes a buffer area for all the features in an input layer.

This algorithm computes a buffer area for all the features in an input layer, using a fixed or data defined distance.
It is possible to use a negative distance for polygon input layers. In this case the buffer will result in a smaller polygon.

**Tags:** `buffer`, `grow`, `distance`, `dissolve`

## Input parameters

| Name | Type | Description | Default | Flags |
| ---- | ---- | ----------- | ------- | ----- |
| `INPUT` | `source` | Input layer | — | — |
| `DISTANCE` | `distance` | Distance | `10.0` | — |
| `SEGMENTS` | `number` | Segments | `5` | `advanced` |
| `DISSOLVE` | `boolean` | Dissolve result | `false` | `advanced` |
| `END_CAP_STYLE` | `enum` | End cap style | `0` | `optional` `advanced` |
| `OUTPUT` | `sink` | Buffered | `""` | — |

## Outputs

| Name | Type | Description |
| ---- | ---- | ----------- |
| `OUTPUT` | `outputVector` | Buffered |

[Read more](https://docs.qgis.org/latest/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html#buffer)
