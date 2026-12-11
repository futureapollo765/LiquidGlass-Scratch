# Scratch archive and VM verification

The archive checks use Python. The runtime checks use Node and a local TurboWarp installation. The separate Scratch save test uses the Scratch Foundation VM. Tests run offline once the dependencies are present.

```sh
python3 tools/validate_sb3.py LiquidGlass_Studio.sb3
node tools/vm_harness.cjs LiquidGlass_Studio.sb3 2
```

`validate_sb3.py` checks ZIP CRCs, embedded asset digests, block references and parents, variable/list references, custom procedure signatures, reserved Blockly ID markers, and that Pen is the only extension. It also rejects detached non-top-level blocks.

`vm_harness.cjs` reads the real VM and storage library embedded in the installed `/Applications/TurboWarp.app`. It exposes only the bundled libraries, with the packaged browser entry disabled. `loadProject()` performs the VM's own SB3 schema validation, deserialization, and extension registration. Runtime commands execute the actual Scratch/TurboWarp primitives. No network extension is used.

The headless runtime has no display or audio renderer. Its absence produces expected “No rendering module present” warnings. Check stage appearance and transitions separately with a rendering TurboWarp player or the Scratch editor.

## Component library verification

Run from the project root. Replace the two input paths with the numbered archive names if working from a snapshot.

```sh
node tools/test_catalog.cjs LiquidGlass_Studio.sb3 catalog.json LiquidGlass_Component.sprite3
node tools/test_catalog.cjs LiquidGlass_Studio.sb3 interpreted.json LiquidGlass_Component.sprite3 --interpreted
node tools/test_presentation.cjs LiquidGlass_Studio.sb3 presentation.json 0.10.0
```

The first two runs exercise the twelve public controls in the Studio project and in a fresh Stage with the sprite imported. A fixed Scratch clock makes intermediate positions reproducible. The compiled run also follows the three gallery pages and tests input blocking behind a sheet. Both modes compare the progress spring with an independent damped oscillator.

To check serialization with Scratch's own VM, install these test packages in a temporary folder outside the repository. The test imports the sprite, opens the gallery, saves different states and restarts a saved project. It checks the UTF-8 byte length of the JSON inside each archive.

```sh
deps=$(mktemp -d)
npm install --prefix "$deps" --ignore-scripts @scratch/scratch-vm@16.0.1 @scratch/scratch-storage@16.0.1 jszip@3.10.2 saxes@6.0.0
NODE_PATH="$deps/node_modules" node tools/test_scratch_save.cjs LiquidGlass_Studio.sb3 scratch_save.json LiquidGlass_Component.sprite3
```

The builder shares repeated pure expressions only inside no-refresh procedures. It verifies that each temporary is assigned before use and cannot be overwritten by a nested call. Grid blur packing also verifies a lossless round trip before writing either archive. To check the source artwork, background data, public bindings and size, run the following inside the numbered 0.10.0 directory.

```sh
python3 -m tools.check_spring_upgrade inputs/Studio_before_upgrade.sb3 LiquidGlass_Studio_0.10.0.sb3 inputs/Component_before_upgrade.sprite3 LiquidGlass_Component_0.10.0.sprite3 upgrade.json
```

## VM harness

From a CommonJS test file:

```js
const h = require('./vm_harness.cjs');
const vm = await h.loadProject(filename, {compiler: false});
h.invoke(vm, 'Liquid Glass', 'Some procedure %s', [42]);
console.log(h.getVariable(vm, 'Liquid Glass', 'result').value);
vm.stopAll();
```

`invoke()` stops other scripts before calling the procedure, executes until that call finishes, and removes its temporary call blocks. `{compiler: true}` tests TurboWarp compilation; the default interpreter more directly checks Scratch execution semantics. `stepFrames(vm, count)` advances the VM without wall-clock delays. Animation based on Scratch's timer therefore needs an explicit clock fixture or real elapsed time in tests.

Primary definitions consulted:

- [Scratch SB3 serializer/deserializer](https://github.com/scratchfoundation/scratch-vm/blob/develop/src/serialization/sb3.js)
- [Scratch custom procedure primitives](https://github.com/scratchfoundation/scratch-vm/blob/develop/src/blocks/scratch3_procedures.js)
- [Scratch native Pen extension](https://github.com/scratchfoundation/scratch-vm/blob/develop/src/extensions/scratch3_pen/index.js)

Native pen transparency accepts `0` (opaque) through `100` (transparent). Setting pen color resets transparency, so the renderer must set transparency after color.

`repair_editor_ids.py` repairs storage IDs containing Blockly's reserved `_field` or `_connection` markers while preserving displayed names, values, blocks, and assets. The current compatibility fix changes only `l_field` and eight list references. It supports both SB3 projects and sprite3 components, verifies equivalence after undoing the ID mapping, and refuses JSON at or above 5,000,000 bytes.

```sh
python3 tools/repair_editor_ids.py input.sb3 fixed.sb3 --report repair.json
```

This palette regression must also be checked in the current vanilla Scratch editor; the older TurboWarp editor and VM can accept an ID that modern Blockly rejects.
