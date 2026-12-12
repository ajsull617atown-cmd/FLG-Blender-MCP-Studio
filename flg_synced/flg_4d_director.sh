#!/data/data/com.termux/files/usr/bin/bash

SCENE_PROMPT="\${1:-High-def 3D twin-turbo muscle cars racing side-by-side at night through a wet industrial bridge with volumetric fog, glowing brake rotors, and dynamic tracking camera}"
SHOT_NAME="\({2:-shot_\)(date +%Y%m%d_%H%M%S)}"
OUT_DIR="HOME/flg-os/renders/SHOT_NAME"
mkdir -p "\$OUT_DIR"

echo "============================================================"
echo "  FLG-OS 4D BLENDER + VULKAN PRODUCTION DIRECTOR"
echo "  Shot ID : \$SHOT_NAME"
echo "  Concept : \$SCENE_PROMPT"
echo "============================================================"

# Build the structured multi-worker engineering prompt for Qwen-7B
FULL_SPEC="[FLG-OS 4D PRODUCTION ORDER // SHOT: \$SHOT_NAME]
DIRECTOR VISION: \$SCENE_PROMPT
TARGET HARDWARE: Note 20 Ultra (Adreno 650 Turnip Vulkan + Blender bpy + 27-inch DeX)
VAULT REFERENCE: Use SQLite FTS5 (python3 ~/flg-os/spen/fetch_vault.py \"vulkan\") for existing shaders/meshes.

EXECUTE 4 PARALLEL WORKER BELTS (WORKERS 01-16):
- BELT A [Workers 01-04 | 3D Geometry & Complex Environment]: Write pure Blender Python (bpy) code to build the hero subjects, complex multi-layered background, procedural PBR asphalt/metal materials, HDRI/volumetric fog, and area lights. No placeholders.
- BELT B [Workers 05-08 | 4D Animation & Cinematography]: Write bpy keyframe/driver code for high-speed motion, wheel/part rotation, physics/particle sparks, 35mm-50mm cinema lens, shallow Depth of Field, Motion Blur, and a 120-frame dynamic tracking camera curve.
- BELT C [Workers 09-12 | Vulkan Shader & Emissive FX]: Write GLSL 450 fragment shader enhancements for heat-glow, motion streaks, and #DC143C / #FF4500 FLG accents.
- BELT D [Workers 13-16 | Render & MP4 Assembly]: Output exact Blender render settings (Cycles/EEVEE Next, 1920x1080 or 3840x2160, denoising enabled, PNG sequence -> FFmpeg 60fps MP4).

OUTPUT FORMAT: Return ONLY valid, runnable Python (bpy) code that builds the complete scene and saves '\$OUT_DIR/\(SHOT_NAME.blend' and renders frames to '\)OUT_DIR/frames/'."

echo "\(FULL_SPEC" > "\)OUT_DIR/director_brief.txt"

# Dispatch to local Qwen-7B (Ollama or llama.cpp) if available, otherwise save prompt & generate starter rig
if command -v ollama >/dev/null 2>&1; then
    QWEN=\$(ollama list 2>/dev/null | awk 'NR>1 && tolower(\$1) ~ /qwen/ {print \$1; exit}')
    if [ -n "\$QWEN" ]; then
        echo "[QWEN-7B: \$QWEN] Generating executable bpy 4D scene script..."
        ollama run "\$QWEN" "\(FULL_SPEC" > "\)OUT_DIR/raw_ai_output.txt"
        # Extract Python code block cleanly into scene_build.py
        awk '/```python/{flag=1;next}/```/{flag=0}flag' "$OUT_DIR/raw_ai_output.txt" > "$OUT_DIR/scene_build.py"
        echo "✔ AI-generated Blender script written to: $OUT_DIR/scene_build.py"
    fi
fi

# Create automatic render & FFmpeg 60fps MP4 compiler script for this shot
cat << REOF > "$OUT_DIR/render_4d_shot.sh"
#!/data/data/com.termux/files/usr/bin/bash
export DISPLAY=:0
export VK_ICD_FILENAMES="\$PREFIX/share/vulkan/icd.d/freedreno_icd.aarch64.json"
export MESA_VK_WSI_PRESENT_MODE="mailbox"

mkdir -p "$OUT_DIR/frames"
echo "=== [1/2] Executing Blender 4D Scene Build & Frame Render ==="
blender -b --python "$OUT_DIR/scene_build.py" --python-exit-code 1

if ls "$OUT_DIR/frames/"*.png >/dev/null 2>&1; then
    echo "=== [2/2] Encoding 60FPS High-Def MP4 Video ==="
    ffmpeg -y -framerate 60 -i "$OUT_DIR/frames/%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 16 "$OUT_DIR/${SHOT_NAME}.mp4"
    echo "✔ Final 4D Video Ready: $OUT_DIR/${SHOT_NAME}.mp4"
else
    echo "⚠ No PNG frames found yet. Check $OUT_DIR/scene_build.py render path."
fi
REOF
chmod +x "$OUT_DIR/render_4d_shot.sh"

# Index this production brief into SQLite Knowledge Vault
python3 -c "import sqlite3,os,time; db=os.path.expanduser('~/flg-os/memory/studio_state.db'); c=sqlite3.connect(db); c.execute('INSERT OR REPLACE INTO state VALUES (?,?)', ('latest_4d_brief', '$OUT_DIR/director_brief.txt')); c.commit(); c.close()"
echo "✔ Director Brief & Render Pipeline ready in: $OUT_DIR"
