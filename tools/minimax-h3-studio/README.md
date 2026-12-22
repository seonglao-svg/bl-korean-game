# MiniMax H3 · ComfyUI Cutscene Consolidation Studio

A lightweight, zero-dependency local frontend + bridge server for consolidating your existing **ComfyUI (MiniMax H3)** workflow with **ElevenLabs Korean voice acting (`/with-timestamps`)** to produce cinematic cutscenes for **옥탑방의 말 (*Rooftop Words*)**.

## Quickstart (On Your Local GPU PC)

1. **Configure `.env`** *(keeps your ElevenLabs API key local and out of git)*:
   ```bash
   cd tools/minimax-h3-studio
   cp .env.example .env
   ```
   Edit `.env` to point `COMFYUI_URL` at your running ComfyUI instance (default `http://127.0.0.1:8188`) and add your `ELEVENLABS_API_KEY`.

2. **Start the local bridge** *(uses Python 3 standard library only — no `pip install` needed)*:
   ```bash
   python3 server.py
   ```

3. **Open the Consolidation UI**:
   Visit `http://127.0.0.1:8787` in your browser.

## Plugging Into Your Existing ComfyUI Workflow

1. In ComfyUI, enable **Dev Mode** and click **Save (API Format)** on your working MiniMax H3 graph.
2. In this UI, open **Consolidate With Your Existing ComfyUI Workflow JSON** and load your exported `.json`.
3. Match the **Prompt / Image / Audio / Sampler Node IDs** to your graph, pick a character preset (**하민준 / 서도윤 / 강태현 / 백연우**), generate ElevenLabs audio + character timestamps, and queue directly to your local ComfyUI server.
4. Rendered clips preview inline with **karaoke-synced Hangul subtitles** and `0.75×` study speed, and can be saved into `output/cutscene_manifest.json` for the game player.
