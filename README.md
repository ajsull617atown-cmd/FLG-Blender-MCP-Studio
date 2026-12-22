# FLG-Blender-MCP-Studio

FLG Red Pipefitter Studio is a Blender-based foundation for pipefitting CAD practice, technical visualization, and draft training content. It keeps Blender's native modeling, animation, and rendering workflow, with FLG-branded tools available in the 3D View sidebar.

## Current foundation

- **Pipefitting scene starters:** create a sample spool assembly and cryogenic vessel in the active Blender scene.
- **Mesh workflow:** access Blender's edge-loop bridge operation from the FLG Studio panel.
- **PBR finish generator:** create FLG red steel, stainless, copper, or safety-yellow node materials; the material is applied to the active mesh when one is selected.
- **Image and movie output:** render the current frame to PNG or the scene frame range to H.264/MPEG-4. Configure the camera, resolution, quality, and frame range with Blender's standard controls.
- **Training outline:** a starter sequence for part identification, layout math, assembly review, and visual documentation.

The add-on is `flg_synced/flg_cad_studio_addon.py`. In Blender, choose **Edit → Preferences → Add-ons → Install from Disk**, select the file, enable **FLG Red Pipefitter Studio**, and open the **FLG Studio** tab in the 3D View sidebar (`N`).

## Scope and trust boundaries

This is a prototype foundation, not a finished CAD system. Generated assemblies are visual scene starters, not fabrication-ready or code-certified designs. Check dimensions, material specifications, weld details, pressure ratings, and applicable standards against authoritative sources and qualified instructors before using them for shop work.

The add-on currently uses Blender's shader-node materials and render engines. It does **not** implement a separate Vulkan shader compiler or an AI image/video generation provider; PNG and movie outputs are rendered from Blender scenes. Those integrations need their own selected backend, credentials, and validation before they can be safely added.

The training outline is draft content only. FLG has not represented this prototype as approved by Massachusetts or as satisfying any journeyman licensing requirement. Course approval, curriculum review, assessment design, and licensing claims must be confirmed with the relevant Massachusetts authority before deployment.

## Repository reference material

`flg_synced/` contains the existing CAD standards notes, Blender/MCP integration experiments, and engineering calculations. Treat reference tables and calculations as project working material and independently verify them before relying on them for safety-critical decisions. See [`flg_synced/BLENDER_MCP_SETUP.md`](flg_synced/BLENDER_MCP_SETUP.md) for the existing MCP setup notes.
