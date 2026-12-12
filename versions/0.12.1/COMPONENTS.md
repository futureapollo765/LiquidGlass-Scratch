# Liquid Glass component guide

Click the green flag and choose **More → Components** in Studio. In either the Studio project or the imported sprite, **U** opens the same examples. Use the toolbar or drag across the dots to change pages. Click outside an active text field before using shortcuts. [Watch the gallery](versions/0.12.0/validation/motion.mp4) or [follow the pointer](versions/0.12.1/validation/hover.mp4).

| Page | Try this |
| --- | --- |
| Progress | Hold **+** until the ring finishes. Tap **−** to restart the activity indicator. |
| Selection | Flick the wheel. Open **PNG** and choose **TIFF**, then hold **Presets** and slide to **For print**. The export summary reflects the scale and format. These controls set example values. They do not write files. |
| Presentation | Use **Canvas** to switch backgrounds. Open **Paper size**, drag the handle upward, select a size and choose **Done**. **Help** keeps its button visible while explaining the handle. Choose **Got it** or click outside to dismiss. **Reset** restores the example selections and keeps the background. |
| Browse | Expand **Artwork** or type **post**. Select **Posters** and cancel the filter to get back to the full list. Drag the rows to scroll. |
| Schedule | Tap the date to pick a day. Drag the minutes and tap **Done**. Tap the event to toggle completion, or hold it and slide to **Set to noon**. |
| Customize | Rename the event, scrub across the colors and release on the tint you want. Choose **View in Schedule** to see the new event. |
| Backdrop | Drag an empty area to pan. Tap the slider to zoom. Choose **Grid**, then try **A** to let the background move by itself. |
| Swatches | Hover a tile to lift it. Click to move the white selection ring and tint **Finish**. Press anywhere on the compact **Finish** header, including the label or chevron, then release to open the choices. Choose a finish and click the header again to fold it. |
| Intervals | Move down the left column to preview the target. Click a routine to change its details. Drag the notes below the split view to read the next lines. |
| Edit | Tap the top note and choose **Copy**. Tap the second note and choose **Paste**. Try holding a note and sliding to **Cut**. |

## Pointer feedback

**Browse**, **Intervals**, **Finish** and **Presets** share the **More** menu's sliding highlight. Move across a row boundary or reverse direction while the highlight is moving. A single light band follows the pointer. Hovering keeps the current choice and sends no action.

In **Browse** and **Intervals**, the selected row stays blue so you can still see which item is active. Apple's [lists and tables guidance](https://developer.apple.com/design/human-interface-guidelines/lists-and-tables) distinguishes persistent navigation selection from feedback on a menu command.

The gallery sets **response** to **0.34 seconds** and **bounce** to **0.30** on these calls. Adjust either input on a particular My Block to customize it. Apple's [pointing device guidance](https://developer.apple.com/design/human-interface-guidelines/pointing-devices) recommends consistent feedback and avoiding gaps between adjacent targets. The shared spring and its timing are choices for this project.

On **Swatches**, each [collection](https://developer.apple.com/design/human-interface-guidelines/collections) tile responds independently. The [disclosure control](https://developer.apple.com/design/human-interface-guidelines/disclosure-controls) has one target across the whole header. Its label and arrow grow together on hover and respond more strongly on press.

## Use a block in your own project

1. Import **LiquidGlass_Component.sprite3** using **Upload Sprite**, or work on the **Liquid Glass** sprite in a Studio copy. Keep the Pen extension, costumes and lists together.
2. Find **UI component library**. Duplicate a pink call into your own layout between **UI begin** and **UI input**. Replace the moving x coordinate and the ID expression with your own center and ID. Alternatively, drag a new call directly from **My Blocks**.
3. Assign a distinct integer ID from 1 to 12 to every simultaneous control. You can reuse IDs on other screens. A button and its panel use one slot. In the supplied gallery, 7 and 8 belong to the toolbar and dots. The incoming page borrows 9–12 while the old page leaves.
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

**Reading events.** A constant value initializes an interactive control. Changing the supplied value updates it. Read item **id** in **UI value** for the committed value or **UI preview** for a draft. A change or command broadcasts **UI activated**. **UI source** gives the ID. **UI action** names the event, command or selection. **UI path** carries its value, which may be text, a color, a number or a one-based index. For same-frame handling, check **UI fired** immediately after **UI input**.

## Views and editing in 0.12.0

Begin each call with **id, x, y, width, height**. Follow the table from left to right, then append the eight [finish inputs](#common-inputs). **Scroll View** is transparent and ends after **bounce** and **response**. Separate items, colors and details with `|`. Selections start at 1.

| My Block | Inputs after height | Result |
| --- | --- | --- |
| Scroll View | content width, content height, enabled, bounce, response | **UI scroll x** and **UI scroll y** give the signed displacement. Use an ID below any controls that should intercept a drag. |
| Gauge | label, value, minimum, maximum, unit, color | A read-only arc, current value and endpoint labels. Reversed bounds are sorted and equal bounds produce an empty arc. |
| Collection View | items, colors, columns, value, row height, enabled | A scrollable grid. A tap selects an item by index. Supply one `#RRGGBB` per item. Columns are limited to 1–6 and the available width. |
| Disclosure Group | label, items, value, expanded, row height, enabled | **height** is the collapsed header height. Tap the header to expand the same surface. **UI open** is 0 or 1. The header sends its label and open state. An option sends its name and index. |
| Split View | items, details, value, sidebar width, row height, enabled | Selecting a sidebar row highlights it and transitions to the matching detail. A tap on the detail leaves the selection alone. |
| Text View | items, line height, text scale, enabled | Read-only lines. Drag to scroll. Use explicit line breaks with `|` and a scale of 0.55–1.4. |
| Edit Menu | label, items, hold, panel width, pull, enabled | Tap, or hold for **hold** seconds and slide to a command. **UI action** is the command and **UI path** is its index. Use the last button for overflow. |

Collection, disclosure, split and text views accept up to 64 rows or items. The gallery handles Edit Menu events for whole notes inside Scratch. Its clipboard belongs to the example and never reads the device clipboard. In a new project, handle the returned command in your own code.

### Move content behind a stationary control

Place **Scroll View** first in the layout, followed by your glass controls. Read its offsets after **UI input**. This example uses a 600 × 450 source area for 125% zoom on a 480 × 360 Stage.

~~~text
UI begin
Scroll View (1) x (0) y (0) width (480) height (360)
    content width (600) content height (450) enabled (1) bounce (0.23) response (0.34)
Gauge (2) x (0) y (0) width (144) height (144)
    label (Zoom) value (125) minimum (100) maximum (150) unit (%) color (#71E5FF)
    distortion (1) tint color (#324965) transparency (56) brightness (1)
    blur (6) quality (2) bounce (0.23) response (0.34)
UI input
Backdrop x (item (1) of [UI scroll x]) y (item (1) of [UI scroll y]) zoom (125)
LG advance
UI settle
LG render
UI release buffers
~~~

**Backdrop** controls the shared photo or grid and uses no slot. Zoom is 100–150%. Pan stops at the edge of the source. At 125%, the limits are ±60 horizontally and ±45 vertically. **Backdrop x (0) y (0) zoom (100)** restores the full stage. For your own artwork, use the returned offsets to position the content you draw. The viewport alone cannot mask arbitrary sprites.

**Lens profile (Liquid)** selects the curved rim. **Lens profile (EffOnly)** restores the quadratic displacement. Call it after **LG initialize**. Its choice persists until another call or initialization. In the gallery, open a date picker on **Schedule** and press **A**. Watch the same line move outside and inside the rim. Press **L** to compare, then **A** again to return to the manual pose.

## Fields, lists and pickers in 0.11.0

Start each call with **id, x, y, width, height**. Add the inputs below in order, then **enabled** and the eight [finish inputs](#common-inputs). Each block uses one ID, including any open panel.

| My Block | Inputs in order | What it returns |
| --- | --- | --- |
| **Search Field** | placeholder, value, focused width, limit | Current text in **UI value** and **UI path**. **Search** submits. **Cancel** clears the query and exits. |
| **Text Field** | placeholder, value, focused width, limit | The same text values. **Done** submits and fires **Submit**. |
| **Hierarchical List** | items, value, expanded, filter, row height | Tap a parent to unfold or fold it. Tap a leaf for its label in **UI action** and original row number in **UI value** and **UI path**. |
| **Date Picker** | value, week start, panel width, pull | A day tap commits a numeric **YYYYMMDD**, such as **20270106** for January 6, 2027. |
| **Time Picker** | value, minute step, 24 hour, panel width, pull | **Done** commits minutes from midnight, **0–1439**. For example, **575** means 9:35 AM. |
| **Context Menu** | label, items, destructive, hold, panel width, pull | A quick tap sends the label with **UI path** equal to **0**. A command sends its own label and one-based index. |
| **Color Well** | label, items, value, panel width, pull | A selected **#RRGGBB** string in **UI value** and **UI path**. **UI action** carries the well's label. |

### Connect search to an outline

Use these calls in the loop above in place of Stepper and Circular Progress. Remove the copies assignment. In this example the list reads the query from slot 1 on the following frame. Both controls keep their state when the initial inputs stay constant.

~~~
Search Field (1) x (0) y (108) width (304) height (44)
    placeholder (Search folders) value () focused width (348) limit (40) enabled (1)
    distortion (1) tint color (#26384F) transparency (49) brightness (0)
    blur (7) quality (2) bounce (0.23) response (0.34)
Hierarchical List (2) x (0) y (-40) width (348) height (212)
    items (Studio|>Artwork|>>Posters|>>Sketches|>Layouts|Archive|>Drafts|>Notes)
    value (5) expanded (1|2) filter (item (1) of [UI value]) row height (34) enabled (1)
    distortion (1) tint color (#26384F) transparency (49) brightness (0)
    blur (7) quality (2) bounce (0.23) response (0.34)
~~~

**Typing.** Click inside either field to type lowercase letters, digits and spaces. Use **←** to erase one character and **→** or **Enter** to submit. Click the magnifier or keyboard icon for Scratch's built-in input prompt, which also accepts pasted text and touch input. **×** clears the text. Clicking elsewhere keeps the current value and restores keyboard shortcuts. Both fields also send **Change**, **Clear** and **Keyboard** events. Focused width is 182–440 units and limit is 1–96 characters. The renderer covers Latin letters and common symbols. Typed text can be saved with the project, so use sample data.

**Rows.** Separate up to 64 nonempty names with `|`. Each leading `>` indents one level under the closest preceding parent. In the example, `1|2` opens Studio and Artwork. A filter reveals matching rows and their ancestors. Folding a branch during search affects only the current filter. Clear it to restore the earlier open branches. **Posters** always returns row 3. Row height accepts 24–52 units.

### Pick a value or run a command

- **Date** uses the Gregorian calendar, years 1–9999. Set **week start** to 1 for Sunday, 2 for Monday or up to 7 for Saturday. Swipe sideways or use the month and year arrows. Tap outside to dismiss. The picker limits a day to the length of its month.
- **Time** uses hour and minute wheels. Set **24 hour** to 0 to add AM/PM or 1 for a 24-hour clock. **Minute step** rounds to a whole number. If the result falls outside 1–30 or doesn't divide 60 evenly, the picker uses 1. The initial time rounds down to a step. Tap a row, drag or flick. Read **UI preview** while editing. **Cancel** and outside taps discard the draft. Both date and time send a formatted caption in **UI action** and the number in **UI path**.
- **Context Menu** accepts a hold duration of 0.15–2 seconds, with a default of 0.4. Hold, slide and release on a command, or lift at the source and tap a row. Tapping outside dismisses it. For `Open|Duplicate|Remove`, set **destructive** to 3 to mark Remove in red. Use 0 for no destructive command. Your event handler decides what each command does.
- **Color Well** accepts up to 36 colors such as `#26384F|#0A84FF|#9763FF`. Give **value** an initial color. Drag across the six-column palette for a live preview. Release on a swatch to commit or drag out to cancel. To tint another component, use this slot's **UI value** as its **tint color**. Use **transparency** separately to control the tint strength.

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
| **Popover** | label, title, message, items, panel width, pull | The [popover](https://developer.apple.com/design/human-interface-guidelines/popovers) grows above or below its visible button. Allow space for the panel on one side of the button. Items are optional. A command or outside tap closes it. |

For lists longer than seven entries, the panels show six choices and a navigation row. **More…** advances and **First…** returns to the first group. Only one of these panels is active at once. A disabled or removed source releases its panel.

### Common inputs

| Inputs | Default or range |
| --- | --- |
| id, x, y, width, height | First five inputs. Stage center is (0, 0). Positive y is up. Width and height are full dimensions. Negative sizes are normalized before computing radii. |
| enabled | 1 on interactive controls. Set to 0 to disable them. The read-only indicators and Gauge omit this input. |
| distortion, tint color, transparency, brightness | 1, #324965, 56, 1. Distortion ranges from −3 to 3. A transparency of 100 removes the colored coat. Brightness accepts −100 to 100. |
| blur, quality | 6 and 2. Blur accepts fractional radii from 0 to 20. Quality is a sampling step from 1 to 4. Smaller steps add detail and cost more rendering time. |
| bounce, response | 0.23 and 0.34 seconds for the new controls. Bounce accepts 0 to 0.70. Set response to 0 for immediate settling or up to 4 seconds for slower motion. |
| pull | Controls that present panels take this before enabled. Use 0 to suppress pulling, 1 for normal travel or up to 2 for more movement. |
| panel width, medium, large | Width is capped at 452. Minimum widths are 258 for Date Picker, 208 for Time Picker, 248 for Color Well, 220 for Sheet and 138 otherwise. Medium and large specify sheet heights. The renderer reserves space for the header and rows, at least 30 units between stops, and stage margins. |

The gallery calls normally use a #26384F coat, 49% transparency, brightness 0 and blur 7. The event and its preview button use the chosen tint at 40% transparency. Change the call itself to try another finish.

## Other available blocks

| Open with | Blocks | Purpose |
| --- | --- | --- |
| **N** | Navigation Bar, Tab Bar, Sidebar, Segmented Control | Navigation actions, sections and mutually exclusive options. |
| **N** | Slider, Toggle, Progress View | Horizontal or vertical values, switch state and linear progress. |
| **C** in Studio or the sprite's starting example | Button, Menu, Background | Anchored actions, nested menus and a passive glass panel. |
| **G** | Glass | Rounded rectangles, capsules and circles with optical controls, morphing, connections and dragging. |
| **Settings** in Studio | Rectangle, Picker | Flat panels and the presentation's expanding choice list. Picker uses the Studio settings handlers. |

See [the main guide](README.md) for the original block inputs, keyboard shortcuts and background editing.

## Coverage and remaining components

The [Apple component index](https://developer.apple.com/design/human-interface-guidelines/components) includes app controls, system experiences and components for other platforms. The ten gallery pages contain 26 reusable controls. The navigation and classic examples above remain available separately.

| Area | What still needs a dedicated block or behavior |
| --- | --- |
| Content and layout | Image views, charts, general-purpose labels, sortable multi-column tables and drag-and-drop between panes. The current collection uses labeled swatches and Split View uses paired strings. |
| Actions and input | An activity or share sheet, iPad menu bar, an onscreen keyboard, editable multiline text, selection ranges and undo. The two fields already support Scratch's own input prompt. |
| System experiences | Status and window chrome, widgets, notifications, Quick Actions and Live Activities would be simulations. Native sharing, web content and OS services need a host beyond the Pen sprite. |

## Design references and limits

The new blocks draw on Apple's [scroll views](https://developer.apple.com/design/human-interface-guidelines/scroll-views), [collections](https://developer.apple.com/design/human-interface-guidelines/collections), [disclosure controls](https://developer.apple.com/design/human-interface-guidelines/disclosure-controls) and [split views](https://developer.apple.com/design/human-interface-guidelines/split-views). The gallery pairs [gauges](https://developer.apple.com/design/human-interface-guidelines/gauges) with their input controls and demonstrates the separate roles of [text views](https://developer.apple.com/design/human-interface-guidelines/text-views) and [edit menus](https://developer.apple.com/design/human-interface-guidelines/edit-menus).

- [Animate with springs](https://developer.apple.com/videos/play/wwdc2023/10158/?time=867) demonstrates retargeting a moving spring. The menu, controls and sheet share the renderer's elapsed-time spring with retained velocity. Panel travel uses 84% of the growth response. Direct manipulation tracks the held pointer, and the wheel and sheet use release velocity when settling. Spinner rotation uses elapsed time.
- [Meet Liquid Glass](https://developer.apple.com/videos/play/wwdc2025/219/) and [Build a UIKit app with the new design](https://developer.apple.com/videos/play/wwdc2025/284/?time=1139) show how material, source position and presentation work together. Panels are fitted to the stage before interpolation. The Sheet becomes denser at the higher stop. At rest the row capsule has a 7.5-unit inset and the outer corner adds the same amount to its radius.
- The interaction references include [UIStepper](https://developer.apple.com/documentation/uikit/uistepper), [page controls](https://developer.apple.com/design/human-interface-guidelines/page-controls), [toolbars](https://developer.apple.com/design/human-interface-guidelines/toolbars), [pickers](https://developer.apple.com/design/human-interface-guidelines/pickers) and [progress indicators](https://developer.apple.com/design/human-interface-guidelines/progress-indicators).
- See Apple's distinctions between [pop-up buttons](https://developer.apple.com/design/human-interface-guidelines/pop-up-buttons), [pull-down buttons](https://developer.apple.com/design/human-interface-guidelines/pull-down-buttons), [action sheets](https://developer.apple.com/design/human-interface-guidelines/action-sheets), [alerts](https://developer.apple.com/design/human-interface-guidelines/alerts), [sheets](https://developer.apple.com/design/human-interface-guidelines/sheets) and [popovers](https://developer.apple.com/design/human-interface-guidelines/popovers).

These are Scratch approximations. The timing, dimensions, colors and optical constants are tuned for the 480 × 360 stage. Pen samples the supplied photo or grid and the renderer's own glass layers. It cannot read arbitrary sprites underneath. The editable glyphs cover Latin text and common symbols. Keep labels short. The sheet is a list of choices, and the wheel is a single column. The input model uses one Scratch pointer.

Apple's [search fields](https://developer.apple.com/design/human-interface-guidelines/search-fields), [text fields](https://developer.apple.com/design/human-interface-guidelines/text-fields) and [SwiftUI search example](https://developer.apple.com/videos/play/wwdc2025/323/?time=506) informed the focus transition and clear action. The outline combines [lists and tables](https://developer.apple.com/design/human-interface-guidelines/lists-and-tables) with [disclosure controls](https://developer.apple.com/design/human-interface-guidelines/disclosure-controls). The Schedule examples use the [compact date and time picker patterns](https://developer.apple.com/design/human-interface-guidelines/pickers), [minute intervals](https://developer.apple.com/documentation/uikit/uidatepicker/minuteinterval) and [context menu guidance](https://developer.apple.com/design/human-interface-guidelines/context-menus). The Scratch [color well](https://developer.apple.com/design/human-interface-guidelines/color-wells) offers preset swatches. It has no system eyedropper or color space conversion.
