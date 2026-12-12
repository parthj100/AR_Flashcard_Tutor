# Benchmark figures (Spring 2026, archived)

Figures from the Spring 2026 benchmark of the multi-agent app. Each is made from a results CSV. To make
them again, run this from `archive/spring-2026-multi-agent/` (it uses the newest CSV of each kind):

```bash
python benchmarks/make_figures.py
```

| File | What it shows |
|---|---|
| `fig1_per_agent_latency.png` | How long each agent takes: detection in tens of milliseconds, OCR in hundreds, the LLM in seconds |
| `fig2_yolo_model_tradeoff.png` | YOLOv8 sizes n, s and m: speed against confidence |
| `fig3_pipeline_modes.png` | Speed and accuracy of the three scan modes (CLIP, YOLO + CLIP, EasyOCR + Phi-3) |
| `fig4_reward_decomposition_tier1.png` | Score for each agent and overall, on 554 images |
| `fig5_tier1_vs_tier2.png` | The LLM's score drops 51 points when "valid output" is replaced with "right topic" |
| `fig6_cross_cohort.png` | School objects (554 images) against text problems (5): similar overall score, different per agent |
| `fig7_per_class_heatmap.png` | Score for each agent and object type, showing which objects broke which agent |
| `fig8_ocr_per_class.png` | OCR speed and confidence for each object type |
