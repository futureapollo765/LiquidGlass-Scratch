# Liquid Glass component guide

Click the green flag and choose **More → Components** in Studio. In either the Studio project or the imported sprite, **U** opens the same examples. Press **U** again to leave. Use the toolbar or drag across the dots to change pages.

| Page | Try this |
| --- | --- |
| Progress | Hold **+** until the ring finishes. Tap **−** to restart the activity indicator. |
| Selection | Flick the wheel. Open **PNG** and choose **TIFF**, then hold **Presets** and slide to **For print**. The export summary reflects the scale and format. These controls set example values. They do not write files. |
| Presentation | Use **Canvas** to switch backgrounds. Open **Paper size**, drag the handle upward, select a size and choose **Done**. Try **Cancel**, **Help** and **Reset**. Reset affects the example selections, leaving the chosen background in place. |

## Use a block in your own project

1. Import **LiquidGlass_Component.sprite3** using **Upload Sprite**, or work on the **Liquid Glass** sprite in a Studio copy. Keep the Pen extension, costumes and lists together.
2. Find the definition of **UI component library**. Duplicate one of its pink calls into your own layout between **UI begin** and **UI input**. Replace the example's moving x coordinate with your desired center. You can also drag a new call directly from **My Blocks**.
3. Assign a distinct integer ID from 1 to 8 to every simultaneous control. You can reuse IDs on other screens. The button and the panel it presents use a single slot.
4. Keep one rendering loop. The example navigation, caption and event blocks are optional. Replace those calls when using your own layout. Keep the supplied pointer and green-flag setup.

The following shows the order of the existing Scratch blocks for a standalone layout. Each indented multi-line call is one My Block. Here the Stepper changes the ring through a variable named **copies**.

~~~text
when green flag clicked
set [UI view] to (1)
LG initialize
set [copies] to (2)
forever
    UI begin
    Stepper (1) x (76) y (0) width (236) height (50)
        label (Copies) value (copies) minimum (1) maximum (10) step (1)
        repeat (1) wrap (0) enabled (1)
        distortion (1) tint color (#324965) transparency (56) brightness (1)
        blur (6) quality (2) bounce (0.23) response (0.34)
    Circular Progress (2) x (-123) y (0) width (130) height (130)
        label (Complete) value (copies) total (10) color (#50D5FF)
        distortion (1) tint color (#324965) transparency (56) brightness (1)
        blur (6) quality (2) bounce (0.23) response (0.34)
    UI input
    set [copies] to (item (1) of [UI value])
    LG advance
    UI settle
    LG render
    UI release buffers
    wait (0) seconds
end
~~~

**Reading events.** A constant value initializes an interactive control. Changing the supplied value updates it. Read item **id** in **UI value** for the committed value or **UI preview** for the wheel position or sheet draft. A change or command broadcasts **UI activated**. **UI source** is its ID, **UI action** is the selected word or control label, and **UI path** is the numeric value or one-based index. The example checks **UI fired** immediately after **UI input**. Use that same pattern if you need the event in the current frame.

## New controls in 0.10.0

Each row below lists the inputs between the five placement inputs and the common finish inputs. Separate items with a vertical bar. Empty entries are skipped. For flags use **1** for on and **0** for off. The recommended widths are starting points in Scratch stage units.

| My Block | Inputs in order | Behavior |
| --- | --- | --- |
| **Stepper** | label, value, minimum, maximum, step, repeat, wrap | Tap either half to change by one step. A held press can repeat faster. With wrap off the unavailable end dims. Use a width above 144 to show the label and value. |
| **Page Control** | pages, value, interaction | Use **pointer** to choose a dot directly or **touch** to move one page per tap. Drag to scrub. At most nine dots appear, with smaller edge dots when more pages exist. |
| **Toolbar** | items | Commands occupy equal regions. Press and release on the same item to fire it. Moving onto a different command cancels the original press. Allow about 44 units per item or more for long words. |
| **Wheel Picker** | items, value | Tap a visible row, drag, or flick. The wheel resists motion beyond the ends, projects release speed and settles on a whole row. |
| **Activity Indicator** | label, running, hide stopped | A repeating spinner for an operation of unknown duration. Stop it when the task finishes. With hide stopped on, the entire control disappears. Use a width above 90 for a label. |
| **Circular Progress** | label, value, total, color | Read-only. The arc and percentage follow the value divided by the total. Use equal width and height for a circular housing. Use more than 83 units on both axes to include the caption. |
| **Pop-Up Button** | items, value, panel width, pull | Single selection. The menu aligns the checked row with the button where space permits. The selected label follows the closing panel. The button displays the new choice. |
| **Pull-Down Button** | label, items, panel width, pull | Commands retain the original button label. Tap or hold and slide to a command. |
| **Action Sheet** | label, title, items, destructive, panel width, pull | Presents actions at the source. Set destructive to an item number to mark it in red or 0 for none. Tap outside to dismiss without firing. |
| **Alert** | label, title, message, items, destructive, panel width, pull | A centered decision with up to three actions. Empty items supplies **OK**. Choose an action to dismiss. Outside taps are ignored. |
| **Sheet** | label, title, items, value, panel width, medium, large, pull | A floating single-choice sheet. Tap the handle or pull it between two heights. **Done** commits the draft. **Cancel**, an outside tap or pulling down past the lower stop discards it. Matching label and title travel together. |
| **Popover** | label, title, message, items, panel width, pull | Shows context above or below its source with a curved pointer. Items are optional. A command or outside tap closes it. |

For lists longer than seven entries, the panels show six choices and a navigation row. **More…** advances and **First…** returns to the first group. Only one of these panels is active at once. A disabled or removed source releases its panel.

### Common inputs

| Inputs | Default or range |
| --- | --- |
| id, x, y, width, height | First five inputs. Stage center is (0, 0). Positive y is up. Width and height are full dimensions. Negative sizes are normalized before computing radii. |
| enabled | 1 on interactive controls. Set to 0 to dim and disable them. The two read-only indicators omit this input. |
| distortion, tint color, transparency, brightness | 1, #324965, 56, 1. Distortion ranges from −3 to 3. A transparency of 100 removes the colored coat. Brightness accepts −100 to 100. |
| blur, quality | 6 and 2. Blur accepts fractional radii from 0 to 20. Quality is a sampling step from 1 to 4. Smaller steps add detail and cost more rendering time. |
| bounce, response | 0.23 and 0.34 seconds for the new controls. Bounce accepts 0 to 0.70. Set response to 0 for immediate settling or up to 4 seconds for slower motion. |
| pull | The six presentation buttons take this before enabled. Use 0 to suppress pulling, 1 for normal travel or up to 2 for more movement. |
| panel width, medium, large | Panel width is limited to 138–452, with a 220 minimum for a Sheet. Medium and large specify sheet heights. The renderer reserves space for the header and rows, at least 30 units between stops, and stage margins. |

The gallery calls use a darker #26384F coat, 49% transparency, brightness 0 and blur 7. Change the call itself to try another finish.

## Other available blocks

| Open with | Blocks | Purpose |
| --- | --- | --- |
| **N** | Navigation Bar, Tab Bar, Sidebar, Segmented Control | Navigation actions, sections and mutually exclusive options. |
| **N** | Slider, Toggle, Progress View | Horizontal or vertical values, switch state and linear progress. |
| **C** in Studio or the sprite's starting example | Button, Menu, Background | Anchored actions, nested menus and a passive glass panel. |
| **G** | Glass | Rounded rectangles, capsules and circles with optical controls, morphing, connections and dragging. |
| **Settings** in Studio | Rectangle, Picker | Flat panels and the presentation's expanding choice list. Picker uses the Studio settings handlers. |

See [the main guide](README.md) for the original block inputs, keyboard shortcuts and background editing.

## Design references and limits

- [Animate with springs](https://developer.apple.com/videos/play/wwdc2023/10158/?time=867) demonstrates retargeting a moving spring. The menu, controls and sheet share the renderer's elapsed-time spring with retained velocity. Panel travel uses 84% of the growth response. Direct manipulation tracks the held pointer, and the wheel and sheet use release velocity when settling. Spinner rotation uses elapsed time.
- [Meet Liquid Glass](https://developer.apple.com/videos/play/wwdc2025/219/) and [Build a UIKit app with the new design](https://developer.apple.com/videos/play/wwdc2025/284/?time=1139) show how material, source position and presentation work together. Panels are fitted to the stage before interpolation. The Sheet becomes denser at the higher stop. At rest the row capsule has a 7.5-unit inset and the outer corner adds the same amount to its radius.
- The interaction references include [UIStepper](https://developer.apple.com/documentation/uikit/uistepper), [page controls](https://developer.apple.com/design/human-interface-guidelines/page-controls), [toolbars](https://developer.apple.com/design/human-interface-guidelines/toolbars), [pickers](https://developer.apple.com/design/human-interface-guidelines/pickers) and [progress indicators](https://developer.apple.com/design/human-interface-guidelines/progress-indicators).
- See Apple's distinctions between [pop-up buttons](https://developer.apple.com/design/human-interface-guidelines/pop-up-buttons), [pull-down buttons](https://developer.apple.com/design/human-interface-guidelines/pull-down-buttons), [action sheets](https://developer.apple.com/design/human-interface-guidelines/action-sheets), [alerts](https://developer.apple.com/design/human-interface-guidelines/alerts), [sheets](https://developer.apple.com/design/human-interface-guidelines/sheets) and [popovers](https://developer.apple.com/design/human-interface-guidelines/popovers).

These are Scratch approximations. The timing, dimensions, colors and optical constants are tuned for the 480 × 360 stage. Pen samples the supplied photo or grid and the renderer's own glass layers. It cannot read arbitrary sprites underneath. The editable glyphs cover Latin text and common symbols. Keep labels short. The sheet is a list of choices, and the wheel is a single column. The input model uses one Scratch pointer.

The collection is still growing. Search and editable text, date and time selection, hierarchical lists, contextual menus and system pickers remain candidates for later releases.
