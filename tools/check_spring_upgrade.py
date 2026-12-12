"""Verify public example inputs, assets and source data through spring upgrades."""
import argparse
import hashlib
import json
from pathlib import Path
from .check_material_upgrade import load
from .ui_headroom import logical_grid, logical_photo
from .compact_blur import grid_blur
from .compact_glyphs import row_ids
from .photo_strips import photo_blur
from .menu_timing import TIMING_SUFFIX
from .submenu_curve import SUFFIX as SUBMENU_CURVE_SUFFIX

def compare(before,after):
    old_doc,old,old_assets,_=load(before)
    new_doc,new,new_assets,size=load(after)
    if 'targets' in old_doc:
        assert old_doc['targets'][0]==new_doc['targets'][0] and old_doc['monitors']==new_doc['monitors']
    retired = set(old_assets) - set(new_assets)
    if retired:
        changed={a['md5ext'] for a,b in zip(old['costumes'],new['costumes'])
            if a['name'].startswith('UI ink sample ') and a['name']==b['name']
            and a['dataFormat']=='svg' and b['dataFormat']=='png'}
        assert retired <= changed
    assert all(new_assets.get(k)==v for k,v in old_assets.items() if k not in retired)
    old_lists={v[0]:v[1] for v in old['lists'].values()}
    new_lists={v[0]:v[1] for v in new['lists'].values()}
    assert logical_photo(old_lists)==logical_photo(new_lists), 'Original RGB'
    assert logical_grid(old_lists)==logical_grid(new_lists), 'Grid RGB'
    assert grid_blur(old_lists)==grid_blur(new_lists), 'Grid blur texels'
    assert photo_blur(old_lists)==photo_blur(new_lists), 'Photo blur texels'
    assert old_lists['UI artwork paths']==new_lists['UI artwork paths']
    if 'UI glyph row indices' in old_lists:
        assert row_ids(old_lists)==row_ids(new_lists), 'Glyph row mapping'
        assert old_lists['UI glyph distance rows']==new_lists['UI glyph distance rows'], 'Glyph coverage'
    examples=[]
    for key,b in old['blocks'].items():
        if not isinstance(b,dict) or b['opcode']!='procedures_call':continue
        code=b['mutation']['proccode']
        if not code.startswith(('Glass %s ','Menu %s ','Button %s ','Background %s ')):continue
        top=key
        while old['blocks'][top]['parent']:
            top=old['blocks'][top]['parent']
        if old['blocks'][top]['opcode']=='procedures_definition':continue
        current=new['blocks'][key]
        expected=code
        if code.startswith('Menu '):
            if TIMING_SUFFIX not in code:
                expected+=TIMING_SUFFIX
            if current['mutation']['proccode'].endswith(SUBMENU_CURVE_SUFFIX) and not code.endswith(SUBMENU_CURVE_SUFFIX):
                expected+=SUBMENU_CURVE_SUFFIX
        if code.startswith('Button ') and not code.endswith(' bounce %s') and current['mutation']['proccode'].endswith(' bounce %s'):
            expected+=' bounce %s'
        assert current['mutation']['proccode']==expected
        ids=json.loads(b['mutation']['argumentids'])
        assert json.loads(current['mutation']['argumentids'])[:len(ids)]==ids
        assert all(b['inputs'][i]==current['inputs'][i] for i in ids),code
        examples.append(code.split()[0])
    assert size<5_000_000 and 'Menu' in examples
    return dict(inputSHA256=hashlib.sha256(before.read_bytes()).hexdigest(),resultSHA256=hashlib.sha256(after.read_bytes()).hexdigest(),
                originalAssets=len(old_assets),allOriginalArtworkAndBackgroundsUnchanged=True,logicalGridPixelsVerified=len(logical_grid(new_lists)),
                logicalPhotoPixelsVerified=len(logical_photo(new_lists)),gridBlurSamplesVerified=len(grid_blur(new_lists)),
                photoBlurSamplesVerified=len(photo_blur(new_lists)),
                glyphRowsVerified=len(row_ids(old_lists)) if 'UI glyph row indices' in old_lists else 0,
                retiredGeneratedSampleTextures=len(retired),publicCallsWithPriorBindings=examples,jsonBytes=size)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for f in ('previous','current','old_component','component','report'):p.add_argument(f,type=Path)
    a=p.parse_args()
    a.report.write_text(json.dumps([compare(a.previous,a.current),compare(a.old_component,a.component)],indent=2)+'\n')
