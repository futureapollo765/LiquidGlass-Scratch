# Liquid Glass revisions

Numbered archives are preserved before loading a modified project in TurboWarp. The first digit stays 0. Patch revisions include fixes and compatibility changes; middle-digit revisions change the rendering framework.

## 0.12.1 — Help, Swatches and list hover

- Keep the **Help** button visible while its popover opens, closes or reverses. The explanation grows away from the button.
- Show hover and press feedback on the compact **Finish** header and on each swatch. Select a color to move the ring and tint the disclosure group.
- Slide one light highlight between rows in **Browse**, **Intervals**, **Finish** and vertical menus. The gallery uses the same spring as **More**. The selected row stays blue until you make a choice.
- Rebuild glyph padding on demand and inline more single-use helpers. Studio uses 4,953,973 bytes of uncompressed JSON and the sprite uses 4,678,882 bytes. All public inputs and defaults are preserved.

## 0.12.0 — live refraction, views and editing

- Add Scroll View, Gauge, Collection View, Disclosure Group, Split View, Text View and Edit Menu in both files. Try **U** and pages 7–10. The gallery now has 26 controls and skips intermediate pages when jumping across the dots.
- Give the backdrop and the glass a shared pan and zoom. Press **A** in the gallery to move the image under a stationary lens. **L** switches between the new Liquid profile and the original EffOnly displacement.
- Expand ten kinds of panel from the original control. Carry the label into the panel, keep a single optical surface during reversal and fade between highlighted rows. Smooth the launcher symbols and clip text at the stage edges.
- Increase capacity from eight to twelve simultaneous controls. Widen and separate the default date and time fields. All previous public control inputs remain available.
- Pack the first blur level with exact RGB differences and reduce repeated Scratch blocks. Studio uses 4,969,767 bytes of uncompressed JSON. The importable sprite uses 4,696,161 bytes.

## 0.11.0 — search, selection and contextual actions

- Add Search Field, Text Field, Hierarchical List, Date Picker, Time Picker, Context Menu and Color Well. Each uses a single My Block in Studio and the standalone sprite.
- Add Browse, Schedule and Customize to **More → Components** or **U**. Filter nested rows, choose a day and time, then hold the event for actions. A chosen name and tint follow the event across pages.
- Support inline typing and Scratch's own input prompt. Keep unfiltered disclosures when the search changes. Fit panels to the stage, spring the clock wheels into place and preview colors during a drag.
- Store exact photo differences and glyph row offsets, and share repeated calculations. Studio fits in one project at 4,917,160 bytes of uncompressed JSON. All existing artwork stays intact.

## 0.10.0 — component library

- Open **More → Components** or press **U** for three interactive pages. The same examples work in the importable sprite.
- Add Stepper, Page Control, Toolbar, Wheel Picker, Activity Indicator, Circular Progress, Pop-Up Button, Pull-Down Button, Action Sheet, Alert, Sheet and Popover. Each has a single editable My Block.
- Keep a pop-up aligned to its original row as the chosen word travels back. Add a draggable sheet with two heights, draft selection, Cancel and Done. Clip moving text at stage edges and mask controls behind a panel.
- Share repeated calculations and grid blur channels. Studio's uncompressed project data drops from 4,968,001 to 4,790,498 bytes with all original assets preserved.

## 0.9.4 — launcher settling and slider clicks

- Let About, Settings and More finish their closing spring. Their corners and glass finish return continuously to the resting circle. Clicking a returning circle reopens it mid-motion.
- Slide the thumb and fill together when a track is clicked. Clicking again redirects the moving thumb, and dragging still follows the pointer. This applies to horizontal and vertical controls and the eight effect sliders under **E**.
- Pack adjacent photo indices together to keep the new Scratch blocks under the upload limit. All 172,800 photo pixels remain editable and reproduce their original RGB values.

## 0.9.3 — shared springs and settings glass

- Use the same spring response for button feedback, Settings, page changes and pickers. Start hover and press feedback on the input frame and clear stale movement when a control slot changes pages.
- Open a picker from the measured value and both chevrons. Carry the word into the checked row and return the newly chosen value to the same place without a missing or duplicate frame.
- Refract the dark Settings pane, rows, adjacent controls and built-in choice labels under the picker. Keep the home menus and sidebar on the selected wallpaper.

## 0.9.2 — concentric corners

- Derive the highlighted row and outer menu arcs from the same moving row height. Match the corners of the Settings sidebar, badges, flat rows, Reset and detail pane.
- Align both end positions of the tab bar, segmented control and gallery sidebar with their outer glass. Keep the switch’s existing concentric thumb and the raised lens motion.
- Include the 0.9.0 and 0.9.1 development snapshots alongside this release.

## 0.9.1 — expanding home menus

- Keep the same rendering slot throughout each menu transition. Settings becomes the sidebar while More moves its neighbors clear of the expanded list.

## 0.9.0 — presentation, settings and shared springs

- Start Studio with three glass circles for About, Settings and More. Choose a background or open the three-shape demo and return with the back arrow.
- Add six settings pages with a blurred sidebar, flat Rectangle rows, glass thumbs and checked lists that expand from their rows. Reset one page at a time.
- Use the Menu and Button spring solver for the new controls and view transitions. Remove the white wash on raised sliders and magnify only the parts of letters inside moving selection lenses.
- Accept early demo drags, ignore hidden options during transitions and prevent popover dismissals from activating underlying controls. Preserve presentation preferences when returning with H.
- Keep the standalone sprite’s original startup and add Rectangle. Compact the calibration grid and private block references, preserving editable scanlines, original pixels and public bindings.

## 0.8.1 — motion during taps, scrubs and reversals

- Adapt the 0.7.4 velocity filter and reciprocal axis scaling to moving glass. Fast drags stretch along the track. Reversing or stopping relaxes the lens before release.
- Lift horizontal and vertical slider thumbs into clear glass, refract the fill and keep its rounded end close to the thumb.
- Give quick switch taps a full lift. Ease the track color independently and allow a resisted pull past either endpoint without changing the committed value.
- Glide tab and segment lenses between cells, magnify the anchored labels and settle on release. Keep existing custom block inputs and the original menu and button gestures.
- Redraw the full area of raised controls so the edges clear on release. Compact generated local identifiers in the sprite to keep the editable files below 5 MB.

## 0.8.0 — system controls and safe drag geometry

- Add Navigation Bar, Tab Bar, Sidebar, Segmented Control, Slider, Toggle and Progress View as seven native Scratch custom blocks. Press **N** to open the settings example in Studio or the imported sprite.
- Keep each section’s settings and detail page when switching between tabs and the sidebar. Add live and release-only slider events, stepped ranges, both axes, switch dragging and passive progress.
- Add row and standalone capsule styles to Toggle. Hold to lift the lens and see the refracted track. Drag away vertically to cancel. Customize the on color, spring response and bounce.
- Match iOS 27 kit measurements for the switch and slider thumbs. Apply the renderer’s original EffOnly refraction to the lifted capsule and keep a 44-unit-high standalone switch target.
- Preserve thumb offsets during a drag and keep the ends rounded when the pointer crosses zero or reverses. Normalize signed menu widths and limit corner interpolation independently of spring travel.
- Store all 172,800 source photo pixels losslessly in smaller lists. Keep the original artwork and editable photo workflow.
- Preserve the 0.7.4 editor save, its custom menu timings and the original published Studio archive separately.

## 0.7.4 — reversible button and menu stretch

- Buttons, menu launchers, open menus, and submenus now relax as the pointer moves back toward the press point. Crossing it stretches the control in the opposite direction during the same press. Horizontal and vertical stretch respond independently, and the existing spring carries the motion through release.
- Compact controls ease into their stretch limit, so even a partial return from a long pull visibly reduces their size.
- Retain the Studio demo’s saved submenu timings of `0.5,0.5,0.5,0.5`.

## 0.7.3 — adjustable submenu timings

- Add one `submenu curve` input to **Menu** for four durations in seconds, ordered as open travel, open growth, Back travel, and Back growth. `inherit` uses the Menu’s opening settings for both directions. Dismissing the whole menu uses its universal close settings.

## 0.7.2 — match submenu opening and return timing

- Opening a submenu and folding it into its calling row use the same two settings on the Menu block: **open travel** for position and **open growth** for size. The shared title and chevron stay attached when the motion reverses.
- Dismissing the entire menu still uses **close travel** and **close growth**, including when nested panels are visible. The public blocks, example timings and previous release are preserved.
- Keep the title and chevron visible throughout the fold at standard Scratch resolution. The renderer uses bitmap samples for subpixel lettering so small vector samples cannot disappear during scaling.

## 0.7.1 — menu highlight placement, drag release and dimmed text

- Shift the expanded row highlight one local pixel left and give it two extra pixels of clearance at the top and bottom. The source capsule uses the same geometry when it grows into a submenu.
- Buttons and menu launchers show hover and press with motion; inner highlights are reserved for open menus. The optical rim and its public controls are unchanged.
- Apply the menu spring to anchored pulls, stretching and release. The first release frame retains the previous visible pose, and a reversed drag never shrinks the held button. Button exposes its own bounce setting; the Studio example matches the saved menu's 0.25.
- Keep the returning submenu title and chevron under the same spring until they settle, even after the panel has folded away. Apply opacity to the combined lettering so its joints do not brighten.
- Retain the author's last 0.7.0 editor save, including the menu placement and timings, alongside a separate copy of 0.7.0 as originally released.

## 0.7.0 — EffOnly refraction and spring-driven menus

- Restore the EffOnly quadratic rim displacement across Glass, Menu, Button, Background and nested panels. Rounded corners and merged shapes use a continuous direction field, and fractional backdrop coordinates interpolate between adjacent samples. At a two-pixel inset on the reference calibration rim, the UI displacement increases from 19.1 to 144.4 stage pixels.
- The five new Menu inputs control opening travel and growth, closing travel and growth, and bounce. Position and size carry their velocity through a reversal. The root launcher leads with travel by default.
- A submenu grows directly out of its selected row. The row label and its right-hand chevron move into the header together. The chevron turns down by 90 degrees and retraces that turn when the header is clicked.
- A pressed button or menu follows the drag gradually on each axis. Its stretch persists through direction changes, including when the pointer crosses the original press point. Release returns it to its resting dimensions and anchor.

## 0.6.0 — anchored motion, attached lettering and continuous pane optics

- Buttons and menus follow the pointer temporarily during a press and spring back on release. Their labels, icons and highlights move and stretch with the body.
- Root menus and submenus travel toward their destination before they finish growing. The Menu block accepts four directional corners, the existing bottom-center layout, or a custom expanded center in stage coordinates.
- Smooth rounded-corner refraction and separate the parent’s dimming from the light sampled by the foreground pane. This removes the hard cuts visible in the Clear submenu.
- Start from the native 0.5.0 editor save with its 34 × 34 circle launcher. Share identical rows in the calibration image so both exports retain room under Scratch’s size limit.

## 0.5.0 — layered menus and adjustable glass material

- Open a submenu from the chosen row, with its previous panel visible behind it. Child panels have their own animated bounds, labels and hit area. The header reverses the transition; choosing a leaf still sends its complete action path.
- Give each public component four additional inputs: tint color, transparency, brightness and blur radius. The renderer samples the refracted background for blur and keeps foreground labels sharp. Radius zero and a fully transparent coat recover the original optics.
- Apply different frosted defaults to the menu, button, sidebar and raw Glass examples. Studio's **Options → Menu finish** switches between Frosted, Clear and Smoked through the editable menu call.

## 0.4.1 — uniform control highlights

- Draw hover, pressed and selected highlights once across the entire control. Scratch's initial Pen point no longer produces a brighter disk at the start of the button or menu-row highlight.
- Each menu row uses one active highlight tone. A selected option keeps its checkmark while the pointer hovers over it.

## 0.4.0 — interactive UI components

- Add separate `Menu`, `Button` and `Background` custom blocks to Studio and the reusable sprite. The green flag shows one editable call for each control. **G** switches to the previous raw Glass demo.
- Add nested menu paths, a compact launcher or persistent panel, pagination, outside dismissal, header dragging, fixed-button hover/press/pull and noninteractive sidebar captions.
- Draw user-supplied labels and row indicators on changed frames. Capture short clicks during a render and send successful activations to other sprites via **UI activated**.
- Demonstrate switching the background and rendering detail through actual controls. Preserve the latest 0.3.0 native save as an input and clear the rebuildable field buffers after UI frames.

## 0.3.0 — stop the glass from flashing between frames

- Keep the displayed frame intact while Scratch calculates the next frame. Collect the original shaded strokes first, then restore and repaint only the affected background strips. The frame loop no longer issues `erase all` or stamps a full-stage costume over the glass.
- Skip painting entirely when every visible slot, optical setting, quality and background are unchanged. Invalidate incomplete work on reset.
- Preserve the three native `Glass` examples, component inputs, geometry, optics, current demo settings and the customized Stage backdrop from the latest native save. Apply the same fix to the standalone sprite.

## 0.2.3 — vanilla Scratch palette compatibility

- Reproduce the missing palette in vanilla Scratch and identify the first error: generated list ID `l_field` contains Blockly's reserved `_field` marker.
- Rename only the internal ID and its eight references; preserve the visible list name, all algorithms, native-editor customizations, comments, assets, and saved state.
- Repair both Studio and reusable component archives; keep the prior version intact.
- Prevent reserved `_field` and `_connection` markers in future generated storage IDs and catch them during structural validation.
- Live editor and runtime verification are recorded under this version's validation directory.

## 0.2.2 — pre-repair checkpoint

- Preserve the root state before applying the editor-ID repair; no fixed archive was loaded from this checkpoint.
- The size guard found a newer native save with spring/damping edits and rebuilt frame buffers. Version 0.2.3 preserves those edits and cleans the buffers before repair.

## 0.2.1 — saved-data cleanup

- Preserve all programs and current native-editor customizations; no Scratch blocks or required data changed.
- Empty only eight saved frame buffers that are rebuilt before shading.
- Reduce `project.json` from 8,452,882 to 3,231,258 bytes (61.8% smaller).
- Preserve both RGB backgrounds, fixed eight-slot caches, component state, assets and the pre-cleanup input.
- Add an external archive cleanup tool for future saved exports. All 42 runtime/import checks and structural validation pass.

## 0.2.0 — verified group blending framework

- Blend all eligible components in a connection group, with shared continuous geometry and material weights, replacing the winning-pair method.
- Preserve the axis-aligned drag correction from 0.1.1 and its visible green-flag examples.
- Keep position-gated smooth joins and low-gradient refraction stabilization.
- 42 runtime/import checks passed on the source and native-editor saved copy; native save/reopen retained all 12 custom blocks. The green-flag loop and running joining/expanded scenes were inspected in TurboWarp.

## 0.1.1 — axis-aligned pulling and initial join fixes

- Remove diagonal rotation/shear. Horizontal and vertical deformation channels combine while keeping rectangle edges level, ellipses axis-aligned and capsule ends symmetric.
- Remove the normal-dependent connection gate that caused sharp overlap corners.
- Attenuate refraction where merged gradients cancel, removing unstable full-strength offsets in the join interior.
- 36 interpreter/compiler/import checks passed. Opened and rendered in the dedicated TurboWarp verification window.

## 0.1.0 — progress checkpoint

- Preserve the work present when versioned file management was requested: centered directional pull and the initial position-gated join/shading changes.
- This checkpoint predates the axis-aligned diagonal-pull correction.
- Older unnumbered snapshots remain historical diagnostics; they are not retroactively presented as tested releases.
