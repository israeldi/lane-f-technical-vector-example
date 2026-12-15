# Check a diagram’s SVG, PNG, and PDF exports

The original [synthetic workflow](../../content-workflow.png) has three versions. Use this preflight to check that the SVG still has editable labels, that the PNG has the expected pixel dimensions, and that the PDF preserves both the page geometry and extractable labels.

| Export | Expected evidence | Why check it |
| --- | --- | --- |
| [SVG](../../content-workflow.svg) | A `0 0 1600 1000` viewBox, three expected live labels, two inline font sources | Confirms the sample’s drawing bounds and that key labels remain text. |
| [PNG](../../content-workflow.png) | 1600 × 1000 pixels in the PNG header | Confirms that the raster preview has the declared pixel dimensions. |
| [PDF](../../content-workflow.pdf) | One unrotated 1600 × 1000 pt page, matching crop and media boxes, and three extractable labels | Catches an unexpected page, crop, orientation, or loss of selectable text in this sample. |

The three formats use different units. A matching width-to-height ratio keeps the same shape; pixel dimensions and PDF page units still serve their own purposes. The checks use [SVG viewBox](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/viewBox), the [PNG IHDR header](https://www.w3.org/TR/png-3/#11IHDR), and [pypdf text extraction](https://pypdf.readthedocs.io/en/stable/user/extract-text.html).

## Run it on the existing files

Use Python 3 with [pypdf](https://pypi.org/project/pypdf/) available in your Python environment. From the cloned repository, run:

```sh
python3 examples/export-preflight/check_exports.py
```

For a re-export of the same illustration, point `--sample-dir` at a separate directory containing the three `content-workflow` files. The checker reads the copies in place and returns a failure if it finds a geometry or text mismatch.

After the checks pass, open the artwork at its intended display size and inspect label fit, contrast, and connector lines. Those checks depend on the rendered output. See the [original sample and its reproduction notes](../../README.md) for the art and font details.

[Follow changes to the preflight example in an Atom reader](https://github.com/israeldi/lane-f-technical-vector-example/commits/main/examples/export-preflight.atom).
