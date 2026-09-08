# Example workflows

Configure `../local.json`, restart ComfyUI, then drag a workflow JSON file onto the canvas.

1. `01_text_to_video.json` — prompt-only 2K generation.
2. `02_first_frame_to_video.json` — first-frame image-to-video.
3. `03_first_last_frame_to_video.json` — first/last-frame transition.
4. `04_multimodal_reference_video.json` — reference-image generation; connect up to 9 numbered image inputs, 3 video inputs, and 3 audio inputs.
5. `05_context_ir_to_video.json` — enhance a prompt with Context IR, then generate a video from the enhanced prompt.
6. `06_768p_regenerate_2k.json` — generate a 768P H3 video and pass its exact request and result URL to 2K regeneration.
7. `07_task_query_and_preview.json` — query an existing task ID and download/preview its result.
8. `08_max_turbo_text_to_video.json` — Max Turbo 768P generation for 5 seconds, balanced prompt expansion, server-side random seed.

For Max multimodal generation, replace the generation node in example 04 with **MiniMax H3 Max Generate Video**, select `480P` or `768P`, and use 5–15 seconds. Max accepts at most 12 reference media items in total. Max Turbo accepts no reference media; use first-frame / first-and-last-frame inputs for image-to-video instead.

Replace placeholder image filenames after importing. No workflow contains an API key.
