# DisasterLens AI
Independent humanitarian Earth-observation research prototype by Nauman Irshad Ali Shah, Pakistan.

## Run
Open `index.html` in a modern browser, or visit https://nauman-irshad.github.io/GitHub-Pages-Live-websites/disasterlens-ai/. No dependencies or backend. Upload aligned RGB PNG/JPEG/WebP pairs or load the synthetic demo. All images are processed locally. Export the overlay and JSON report.

## Method and limits
Mean absolute RGB pixel difference with adjustable threshold. Apparent image change is not confirmed damage. This is not a trained AI model; clouds, seasonal changes and misalignment can cause false positives. The demo is synthetic. Not for operational emergency decisions. No UN affiliation is claimed.

## Research roadmap
1. Acquire labeled imagery from xBD or comparable datasets.
2. Train Siamese U-Net or change segmentation models with event-separated splits.
3. Evaluate IoU, precision, recall and F1 on independent events, including Pakistan.
4. Use verified infrastructure layers to identify schools, hospitals, roads and cropland.
5. Seek humanitarian expert review before operational deployment.
