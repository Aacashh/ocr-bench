# Tesseract Training Integration (tesstrain)

This app can export recognition datasets to tesstrain ground-truth format and launch training if tesstrain and Tesseract training tools are available.

Prerequisites (Ubuntu):
- System libs for training tools: sudo apt-get install libicu-dev libpango1.0-dev libcairo2-dev
- Tesseract 5.x with training tools (lstmtraining, combine_lang_model/combine_tessdata)
- tesstrain Python package or CLI scripts (see tesstrain repo)

Environment checks
- The app checks for: tesseract, lstmtraining, combine_lang_model/combine_tessdata, tesstrain
- If something is missing, follow the official docs to install/build before launching training.

Export dataset to ground-truth
- Provide a CSV with columns: image, text
- The app writes PNG images and .gt.txt files under data/tesstrain_corpus/gt

Start training
- In the Tesseract Training page:
  - Set language code (e.g., eng)
  - Optionally set a base model to continue from (e.g., eng.traineddata)
  - Set Max iterations (optional)
  - Click Start training. Logs go to runs/tesseract/logs/tesstrain.log

CLI (if you prefer terminal)
- After exporting GT:
  - python -m tesstrain --lang eng --data-dir data/tesstrain_corpus --model-output runs/tesseract/eng_custom
  - Add --continue-from eng.traineddata to fine-tune
  - Add --max-iterations N as needed

Notes
- Training is CPU-based; no GPU. It may take hours to days depending on data size.
- Ensure your CSV text is clean and covered by the unicharset; otherwise samples may be skipped.
- For detailed options and troubleshooting, refer to Tesseract’s official training docs and tesstrain repo guidance.