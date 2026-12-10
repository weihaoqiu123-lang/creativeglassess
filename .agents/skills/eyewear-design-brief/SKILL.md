---
name: eyewear-design-brief
description: Develop and review Creative Glasses eyewear concepts, modular quick-release temples, reference-led photoreal product images, image-edit prompts, and assembly or hero animations. Use for glasses design, Web3 or everyday styles, hinge and connector geometry, reference selection, render briefs, and visual QA before homepage use.
---

# Eyewear Design Brief

For Creative Glasses, read `docs/design/MODULAR_EYEWEAR_LAUNCH_PLAN.md` from the project root before specifying the mechanism or homepage assets. Treat the latest user-approved geometry as the source of truth. If a new design changes that geometry, state the change and its effect on assembly. Default to a reference-led concept render for launch validation. Reserve production claims and tolerance decisions for physical verification.

## 1. Establish the complete eyewear design

- Read existing product images, CAD/renders, and user intent. Record the source and assign each reference a specific role: geometry, fit, material/finish, motif, or photography. Prefer a user-owned frame or a verified real product photo as the geometry reference. Use front and three-quarter or side views where possible. Use a separately identified material reference for details such as acetate edges or brushed metal. If no reference exists locally, find and credit real examples. If none can be verified, label the result exploratory until a reference is supplied.
- Specify the front silhouette and rim section, lens shape and seating, bridge and nose contact, endpieces, left and right hinges and folding axes, temple root, shaft, ear bend and tip. Keep the two sides coherent and anchored to the same front. Mark assumptions about hidden geometry or fit. If dimensions are unavailable, describe proportions relative to the approved reference and mark exact dimensions as pending.
- If asked for design directions, propose distinct silhouettes, section changes and material treatments. For example, compare a tapered brushed-metal temple, a translucent acetate temple with a visible core, and a wider graphite temple with a flush bronze inlay. Describe where the theme begins and ends. Preserve the common connector envelope between compatible styles.

## 2. Prove the quick-release story

For the current Creative Glasses concept, the frame-side endpiece retains the folding hinge and short mount with a flat rectangular metal tongue. The detachable temple has a matching front-opening socket and a recessed top locking hole. The spring bump on the tongue serves as the top release button. The tongue and socket guide the travel and resist twisting, the shoulder sets insertion depth, and the latch blocks withdrawal.

- **Locked:** Seat the temple root against the stop. Show where the latch is engaged in the top hole. The front, lenses, hinge and mount stay assembled.
- **Released:** Press the bump downward until it clears the hole. Hold it down while starting axial withdrawal toward the ear side.
- **Separated and replaced:** Show the tongue and socket together in the same view, facing each other on the same axis. Bring the alternate temple to that axis, insert it toward the frame, and show the bump spring back into the hole. Apply mirrored geometry to the other side.

Produce a same-camera locked view, a local section showing release, and a separated view. Use a shared CAD or Blender geometry for technical illustrations and rigid-body keyframes for the moving parts. Allow spring travel at the latch. Verify that the parts match and the animation has no intersections, floating engagement, moving front, disappearing hinges, or substitution before the temple clears the tongue. Render a clean exterior view for customers. Mark the mechanism as a concept until latch travel, retention, play, fold clearance and repeated wear have been tested.

## 3. Create reference-led product imagery

- Start with one approved assembled three-quarter master. Use the matching detached or side view as a support image. Use the exact geometry, pose, camera and focal treatment as constraints rather than asking the image model to invent the frame. For a variant, edit only the temple region beyond the shared coupling where feasible. Preserve the frame, lenses, bridge, hinge, seam and opposite temple unless the brief intentionally changes them. For a new frame shape, establish a new master first.
- Specify visible material cues. Give acetate optical depth along polished bevels, a coherent winding core only where supported by the design, and restrained surface reflections. Give metal a fine directional grain and a controlled highlight. Use local roughness and reflection changes at inlays, clear lens edges, and a subtle contact shadow. Use broad softbox highlights, a clean neutral backdrop and realistic camera perspective. Keep the temple visible end to end and avoid heavy blur at the connector.
- Use image generation or reference editing for hero photographs, variant imagery and on-face visuals. For lifestyle edits, check temple placement relative to the ear and the bridge relative to the nose. Use Veo or similar tools for a subtle camera move or lighting shot. Use the validated CAD/Blender motion for latch release and assembly. Label visuals honestly as concept renders when a physical prototype has not been photographed.

## Deliverable format

Return the portions requested, using this order for a full brief:

1. **References and invariants.** List reference links or project files, their roles and the geometry locked by each.
2. **Product design.** Give the complete anatomy, the material and shape decisions, and what changes between variants.
3. **Mechanism and shots.** Show locked, released, separated and replaced states and identify each part's motion.
4. **Copy-ready prompts.** Provide separate instructions for geometry or animation and for the reference-based assembled product image. Specify input images, what stays fixed, the permitted edits, the composition, material cues and acceptance criteria.
5. **Review outcome.** Mark each check pass, needs revision, or unverified, with a concrete correction when applicable.

### Example image-edit prompt

> Image A is the assembled three-quarter master and determines all frame geometry and camera placement. Image B shows the same connector separated and determines the seam and temple root. Image C is a finish reference for the graphite acetate and dark bronze. Edit only the near-side temple past the common root. Keep the original hinge, bridge, lens outlines and nose contact. Widen the temple gradually behind the seam, then taper it into the ear bend. Place one small flush bronze motif on its forward outer face. Use a thin polished bevel, controlled material-specific highlights and a neutral studio background. Preserve a clean uninterrupted outline of the temple. Render the complete assembled glasses.

### Acceptance checks

- **Complete and coherent.** Both lenses, bridge, endpieces, hinges and temple tips are present when visible. Compare front, side and assembly states for mismatched silhouettes, extra parts, and disconnected or implausibly bent temples. If a part should be hidden, verify it in a supporting angle or model.
- **Clearly interchangeable.** The near-side close-up reveals both mating parts, the correct downward press and axial slide, and a real change in temple silhouette or material. Verify reassembly and visible re-locking using the same geometry.
- **Customer-facing realism.** Compare with a verified reference at full size and at homepage scale. Reject toy-like uniform highlights, swollen edges, warped lenses, unstable camera matching, fake-looking metal, and inconsistent skin or ear contact. Fix the specific material, geometry, or lighting issue with a targeted edit. If these checks fail, use the asset for internal review until corrected.
