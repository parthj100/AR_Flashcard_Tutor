# Web app

The app has two pages.

- Scan: upload or take a photo of a math problem. OCR reads it, you fix any mistakes, and phi4-mini solves
  it.
- Results: our results, and every image with what each tool read.

To run it, follow the steps in the [main README](../README.md#running-the-app). Start the web server from
the repo root, because the Results page loads files from `data/`. If you only want to see the Results
page, the web server is all you need.

Lines with low confidence are highlighted so you can check them. The cut-off is 0.92 for Pix2Text and 0.58
for EasyOCR, from [confidence.md](../data/pilot/results/combined/confidence.md).

There is nothing to build. The pages are in `js/scan.js` and `js/results.js`, and the settings are in
`js/config.js`.
