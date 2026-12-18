# Our 30 problems

This folder has the 30 math problems we tested, the images and the results. 20 are word problems from
GSM8K and 10 are problems with more symbols from MATH.

Each problem has five images: typeset, typeset and blurred, a photo of a screen, a photo of a printed page
and a photo of our handwriting. That makes 150 images.

Parth wrote all the handwritten copies. Each page was photographed once with an iPhone 16 Pro, then cut
into a printed image and a handwritten image. We checked the handwritten copies for mistakes and removed
the location data from the photos.

- `problems.jsonl`: the problems
- `references.csv`: the correct text for each problem
- `manifest.csv`: a list of every image
- `photos/`: the images
- `sheets.pdf`, `screen.html`: what we printed and showed on the screen
- `labels/`: our hand labels
- `results/combined/`: the results
- `results/ocr_*` and `results/scores_*`: results from our first test in November, which we also used for
  the hand labels
- `synthetic/`: test images from November, not in the main results

GSM8K and MATH are both under the MIT license. The notice is in [LICENSE.txt](LICENSE.txt).
