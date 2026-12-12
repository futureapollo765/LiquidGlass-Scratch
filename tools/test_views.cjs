/** New gallery controls, gesture sharing and single-surface menu handoff.
 * Run using test_catalog.cjs with --views, optionally --interpreted.
 */
const assert = require('node:assert/strict');
const close = (a,b,eps=.001)=>assert.ok(Math.abs(a-b)<eps, 'Expected '+b+', got '+a);

function galleryChecks(vm,s,run) {
    const {get,num,item,events,point,click,step}=s;
    const settle=()=>step(2,.8);
    click(175,-136); settle();
    assert.equal(num('Library page'),7);
    close(num('LG view scale'),1.25);
    point(6,106,true);point(56,142,true);
    close(num('LG view x'),50);close(num('LG view y'),36);
    point(56,142,false);settle();
    close(num('LG view x'),60);close(num('LG view y'),45);
    click(145,53);settle();
    close(num('Library zoom'),145);close(num('LG view scale'),1.45);
    click(91,-16);settle();assert.equal(num('UI modal'),4);
    click(91,-50);settle();assert.equal(num('Background'),2);
    click(191,-136);settle();
    assert.equal(num('Library page'),8);
    close(num('LG view scale'),1);close(num('LG view x'),0);close(num('LG view y'),0);
    click(114,84);settle();assert.equal(item('UI open',6),1);
    click(114,-5);settle();assert.equal(num('Library finish'),2);
    click(-38,70);settle();assert.equal(get('Library color'),'#127865');
    click(114,-45);settle();assert.equal(num('Library finish'),3);
    click(114,84);settle();assert.equal(item('UI open',6),0);
    click(206,-136);settle();
    assert.equal(num('Library page'),9);
    click(-116,42);settle();assert.equal(num('Library interval'),2);
    const n=events();
    point(44,-77,true);point(48,-2,true);point(48,-2,false);settle();
    assert.equal(item('UI scroll y',3),84);
    assert.equal(events(),n);
    run.viewsJsonBytes=Buffer.byteLength(vm.toJSON());
    assert.ok(run.viewsJsonBytes<5000000);
    click(222,-136);settle();
    assert.equal(num('Library page'),10);
    click(0,48);settle();assert.equal(num('UI modal'),4);
    assert.equal(get('UI modal items'),'Cut|Copy');
    click(89,92);settle();assert.equal(get('Library clipboard'),'Design review');
    click(0,-48);settle();click(108,-4);settle();
    assert.deepEqual(get('Library notes'),['Design review','Design review']);
    point(0,48,true);step(2,.60);point(-108,92,true);point(-108,92,false);settle();
    assert.equal(get('Library notes')[0],'');
    click(0,48);settle();assert.equal(get('UI modal items'),'Paste');
    click(5,92);settle();assert.equal(get('Library notes')[0],'Design review');
    click(15,-136);settle();assert.equal(num('Library page'),1);
    click(-145,-136);settle();assert.equal(num('Library page'),10);
    // A long jump is one adjacent pair of poses. Reverse mid-travel.
    const allowed=['','Edit Menu','Scroll View','Gauge','Slider','Pop-Up Button','Toolbar','Page Control'];
    click(175,-136);
    let together=false;
    function checkPages() {
        step();
        const kinds=get('UI kind');
        assert.ok(kinds.every(k=>allowed.includes(k)),kinds);
        together ||= kinds.includes('Edit Menu') && kinds.includes('Gauge');
        assert.ok(Math.min(Math.abs(num('Library slide')-7),Math.abs(num('Library slide')-10))<=.501);
    }
    for(let j=0;j<3;j++) checkPages();
    assert.ok(together);click(222,-136);
    for(let j=0;j<8;j++) checkPages();
    settle();assert.equal(num('Library page'),10);
    assert.ok(get('UI kind').slice(8).every(k=>!k));
    run.checks.push('Skipped intermediate pages, reversed a live slide and released the temporary slots.');
    run.checks.push('Copied between two notes, held and swept to Cut, then pasted into an empty selection.');
    run.checks.push('Panned and zoomed both sources, selected a finish and a swatch, closed the disclosure, selected details, scrolled notes and wrapped both directions.');
}

function apiChecks({s,run,call,setup,frame,tap,settle,value,replace,bytes}) {
    const {get,num,item,events}=s;
    const scroll='Scroll View', collection='Collection View', group='Disclosure Group',
        split='Split View', reader='Text View', gauge='Gauge';
    // Hit-test a live control in the last slot while the original eight
    // and all other slots retain distinct component state and materials.
    const ids=Array.from({length:12},(_,i)=>i+1);
    call('LG initialize');
    replace(ids.map(id=>['Stepper',{id,x:-150+150*((id-1)%3),y:120-80*Math.floor((id-1)/3),
        width:144,height:50,label:'',minimum:0,maximum:24,value:id,step:1,blur:id}]));
    settle();call('LG prepare');
    assert.deepEqual(get('activeIDs').map(Number),ids);
    assert.deepEqual(get('UI value').map(Number),ids);
    close(item('matBlur',12),12);
    tap(200,-120);
    assert.equal(num('UI source'),12);close(item('UI value',12),13);close(item('UI value',8),8);
    run.twelveControlsBytes=bytes();assert.ok(run.twelveControlsBytes<5000000);
    run.checks.push('Placed twelve independent controls, changed the last and verified its material and event.');
    const g={width:-130,height:-120,value:60,minimum:100,maximum:0};
    setup(gauge,g);
    close(value(),60);close(item('UI indicator'),.60);close(item('w'),130);close(item('h'),120);
    const before=events();tap(0,0);assert.equal(events(),before);
    g.value=90;frame(0,0,false);
    assert.ok(item('UI indicator')>.6 && item('UI indicator')<.9);
    settle();close(item('UI indicator'),.9);
    g.minimum=g.maximum=35;g.response=0;frame(0,0,false);close(value(),35);close(item('UI indicator'),0);
    run.checks.push('The passive gauge normalizes reversed bounds, stays finite at a zero span and springs to the changed value.');

    const plane={width:200,height:120,'content width':300,'content height':180};
    setup(scroll,plane);
    close(item('active'),0);
    frame(0,0,true);frame(26,12,true);close(item('UI scroll x'),26);close(item('UI scroll y'),12);
    // Contact and release are one sample each. The horizontal projection
    // reaches the edge first, while vertical momentum ends inside it.
    frame(26,12,false);settle();close(item('UI scroll x'),50);
    close(item('UI scroll y'),12 + 12*30*.54*.46*.125);
    frame(0,0,true);frame(-110,-70,true);close(item('UI scroll x'),-50);close(item('UI scroll y'),-30);
    frame(-110,-70,false);settle();
    plane['content width']=150;plane['content height']=60;settle();
    close(item('UI scroll x'),0);close(item('UI scroll y'),0);
    plane['content width']=400;plane.enabled=0;
    frame(0,0,true);frame(54,20,true);frame(54,20,false);settle();close(item('UI scroll x'),0);
    run.checks.push('Viewport tracked both axes, coasted to the limits, reversed, clamped after a resize and ignored disabled drags.');

    const grid={width:198,height:140,items:'A|B|C|D|E',colors:'#FFFFFF',columns:3,'row height':64};
    setup(collection,grid);tap(62,32);assert.equal(value(),3);assert.equal(get('UI action'),'C');
    const selected=events();tap(62,-32);assert.equal(events(),selected);
    tap(0,-32);assert.equal(value(),5);assert.equal(get('UI action'),'E');
    const hovered=item('UI view focus');assert.ok(hovered>0);
    frame(215,140,false);
    assert.equal(item('UI part'),0);assert.equal(item('UI last part'),5);
    assert.ok(item('UI view focus')>0);
    settle();close(item('UI view focus'),0);
    grid.columns=1;
    const start=events();
    frame(-10,-42,true);frame(0,110,true);frame(0,110,false);settle();
    assert.ok(item('UI scroll y')>152);assert.equal(events(),start);
    grid.items='';settle();assert.equal(item('UI choices'),0);close(item('UI scroll y'),0);
    run.checks.push('The collection skips missing cells, allows missing colors, fades after exit and separates a tap from a scroll.');

    const sheet={x:12,y:84,width:176,height:48,'row height':42,items:'First|Middle|Last',expanded:0,value:2};
    setup(group,sheet);close(item('h'),48);
    tap(12,84);assert.equal(item('UI open'),1);
    const poses=[];
    for(let k=0;k<10;k++){
        frame(214,146,false);const h=item('h'),cy=item('y');
        close(cy+h/2,108);assert.ok(h>=48 && h<=190 && 2*item('r')<=Math.min(h,item('w'))+.001);
        poses.push([cy,h]);
    }
    assert.ok(poses[0][1]>48 && poses[0][1]<180);
    settle();close(item('h'),180);
    tap(12,-45);assert.equal(value(),3);assert.equal(get('UI action'),'Last');
    tap(12,84);frame(214,146,false);assert.ok(item('h')<180 && item('h')>48);
    tap(12,84);settle();assert.equal(item('UI open'),1);close(item('h'),180);
    sheet.y=-135;settle();close(item('y')-item('h')/2,-174);
    run.disclosure=poses;
    run.checks.push('Disclosure grows from the header, includes the last row in its hit area, reverses in flight and fits the bottom edge.');

    const master={items:'Morning|Lunch|Evening',details:'08|12|18',value:1};
    setup(split,master);tap(-123,-38);
    assert.equal(value(),3);assert.equal(get('UI action'),'Evening');
    frame(-123,-38,false);assert.equal(item('UI pane old'),1);assert.equal(item('UI pane item'),3);
    assert.ok(item('UI fold')>0 && item('UI fold')<1);
    const selectedDetail=events();tap(86,-38);assert.equal(events(),selectedDetail);
    master.value=2;settle();close(value(),2);close(item('UI fold'),1);
    const lines={items:Array.from({length:70},(_,j)=>String(j+1)).join('|'),height:84,'line height':24};
    setup(reader,lines);assert.equal(item('UI choices'),64);
    frame(10,-10,true);frame(10,100,true);frame(10,100,false);settle();
    assert.ok(item('UI scroll y')>=110);assert.equal(events(),0);
    lines.items='Short';settle();close(item('UI scroll y'),0);
    run.checks.push('Only the split sidebar selects, changed inputs hand off old and new detail, text scrolls up to the row cap without firing selection events.');

    // A viewport must yield to controls drawn above it, including modal
    // scrubbing. The glass id is removed from the base field for exactly
    // the lifetime of the replacement pane, even on a reversal.
    setup('Edit Menu',{label:'Example',items:'Cut|Copy|Paste|Replace|Lookup|Share',hold:.35});
    tap(0,0);settle();
    assert.equal(num('UI visible rows'),4);
    const y=num('UI panel top')-23,dx=num('UI command step');
    frame(-dx*.5,y,false);frame(-dx*.5,y,false);
    const glow=num('UI panel weight');
    assert.ok(glow>0&&glow<.56);
    frame(dx*.5,y,false);
    assert.equal(num('UI panel hover'),3);assert.equal(num('UI prior hover'),2);
    assert.ok(num('UI prior weight')>0&&num('UI prior weight')<glow);
    tap(1.5*dx,y);assert.equal(num('UI panel start'),3);assert.equal(events(),0);
    tap(-.5*dx,y);settle();
    assert.equal(get('UI action'),'Lookup');assert.equal(value(),5);
    setup('Edit Menu',{label:'Example',items:'',hold:.35});
    tap(0,0);settle();assert.equal(num('UI modal'),0);
    run.checks.push('Paged a six-command edit strip, chose the fifth action, retained both sides of its hover and ignored an empty menu.');
    // A popover explains its anchor. The source remains visible throughout
    // opening, closing, and an interrupted close on either side of the stage.
    run.popover=[];
    for (const y of [-116,116]) {
        setup('Popover',{label:'Help',items:'Got it',y});
        tap(0,y);
        const checkAnchor=()=>{
            assert.equal(num('UI modal'),1);assert.equal(num('UI morph id'),0);
            call('LG prepare');
            assert.deepEqual(get('activeIDs').map(Number),[1]);
            const gap=Math.abs(num('UI panel y')-y)-num('UI panel h')/2-item('h')/2;
            assert.ok(gap>=11.99, 'Help covered its button at '+gap);
            return [num('UI opening'),gap];
        };
        const start=checkAnchor();settle();const full=checkAnchor();
        assert.equal(num('UI tip direction'),Math.sign(y));
        tap(0,y);assert.equal(num('UI presenting'),0);
        const closing=checkAnchor();
        tap(0,y);assert.equal(num('UI presenting'),1);
        settle();checkAnchor();
        tap(0,num('UI row origin')-num('UI row pitch')/2);settle();
        assert.equal(get('UI action'),'Got it');assert.equal(num('UI modal'),0);
        run.popover.push({y,start,full,closing});
    }
    run.checks.push('The Help popover kept its anchor and gap on both sides, reversed dismissal and fired Got it.');
    const kinds=['Pop-Up Button','Pull-Down Button','Sheet','Alert','Action Sheet',
        'Color Well','Date Picker','Time Picker','Edit Menu'];
    run.handoffs=[];
    for(const kind of kinds){
        call('LG initialize');
        replace([[scroll,{id:1}],[kind,{id:2}],[gauge,{id:3,x:156,y:109,width:112,height:112}]]);
        settle();tap(0,0);
        const poses=[];
        for(let j=0;j<10;j++){
            frame(206,119,false);
            assert.equal(num('UI modal'),2,kind);assert.equal(num('UI morph id'),2,kind);
            assert.deepEqual(get('UI layer owner').map(Number),[2]);
            assert.equal(num('UI surface coverage'),1);
            call('LG prepare');
            assert.deepEqual(get('activeIDs').map(Number),[3],kind+' duplicated source glass');
            close(item('UI scroll x'),0);close(item('UI scroll y'),0);
            poses.push([num('UI opening'),num('UI panel w'),num('UI panel h')]);
        }
        settle();
        if (kind==='Alert') tap(0,num('UI row origin')-num('UI row pitch')*.5);
        else tap(228,172);
        frame(228,172,false);
        assert.equal(num('UI morph id'),2);
        settle();call('LG prepare');assert.equal(num('UI modal'),0,kind+' failed to dismiss');
        assert.deepEqual(get('activeIDs').map(Number),[2,3]);
        run.handoffs.push({kind,first:poses[0],last:poses.at(-1)});
    }
    run.checks.push('Nine reversible presentations kept one live surface while preserving the other controls in the base field.');

    // Compare the same three-row sweep in controls with different pitch,
    // including a skipped, collapsed descendant and an exact row boundary.
    run.sweeps=[];
    for(const [kind,config,x,y,pitch] of [
        ['Hierarchical List',{height:148,items:'Folder|>Hidden|Second|Third',expanded:'',value:4},0,51,34],
        [split,{},-120,38,38],
        [group,{y:84,expanded:1},0,39,42],
        ['Pull-Down Button',{items:'A|B|C'},0,0,36]
    ]){
        setup(kind,config);settle();
        const menu=kind==='Pull-Down Button';
        if(menu){tap(0,0);settle();}
        const first=menu?num('UI row origin')-pitch/2:y;
        const initial=value(),eventCount=events();
        settle(x,first);close(item('UI band'),pitch/2);
        const trace=[];
        for(let n=0;n<3;n++){
            frame(x,first-2*pitch,false);
            trace.push(item('UI band')/pitch);
            close(item('UI view focus'),.45);
        }
        assert.ok(trace[0]>.5 && trace[0]<trace[1] && trace[1]<trace[2] && trace[2]<2.5, kind+' '+trace);
        settle(x,first-2*pitch);close(item('UI band'),2.5*pitch);
        frame(x,first-pitch/2,false);
        assert.ok(item('UI part')>0,kind+' lost focus between rows');
        assert.equal(value(),initial);assert.equal(events(),eventCount);
        frame(230,166,false);assert.ok(item('UI view focus')>0);
        settle();close(item('UI view focus'),0);
        run.sweeps.push({kind,trace});
    }
    run.checks.push('A continuous spring moves row focus while selection stays put. Hover fades after exit.');
    run.liveJsonBytes=bytes();assert.ok(run.liveJsonBytes<5000000);
}

// Compare actual gallery calls to the launcher, independently of the
// defaults used when dragging a fresh My Block from the palette.
function compareListMotion(s,run) {
    const {num,item,click,point,step,key,events}=s;
    // The launcher caps one step at 90 ms. Start from a stationary highlight
    // in both scenes, including the launcher's velocity after opening More.
    const settle=()=>step(12,.085);
    function sweep(name,x,top,pitch,slot) {
        point(x,top,false);settle();
        close(slot ? item('UI band',slot)/pitch : num('App band')-.5,.5);
        close(slot ? item('UI band speed',slot) : num('App band speed'),0);
        const start=events();
        const trace=[];
        // Skip a row, reverse in flight, then move down one row and pause.
        for (const [row,frames] of [[2,4],[0,3],[1,10]]) {
            for(let j=0;j<frames;j++) {
                point(x,top-row*pitch,false);
                const active=slot?item('UI part',slot):num('App hit')-200;
                assert.ok(active>0,name+' lost pointer contact');
                trace.push(slot?item('UI band',slot)/pitch-.5:num('App band')-1);
            }
        }
        assert.equal(events(),start,name+' fired while hovering');
        assert.ok(trace[0]>0 && trace[0]<trace[1] && trace[4]>trace[5],name+' missing glide');
        return trace;
    }
    click(-204,-144);settle();
    const reference=sweep('More',-140,-75,34,0);
    run.reference=reference;
    run.traces={};
    click(170,150);settle();key('u');settle();
    for(const [name,dot,x,y,pitch,slot] of [
        ['Browse',127,-110,29,34,6],['Intervals',206,-120,84,38,2],
        ['Finish',191,118,39,42,6],['Presets',96,94,-16,36,6]
    ]) {
        click(dot,-136);settle();
        if(name==='Finish') {
            point(68,84,false);settle();
            close(num('UI head lift'),.45);assert.equal(item('UI open',6),0);
            point(68,84,true);step(2,.2);assert.ok(num('UI head lift')>.85);
            point(68,84,false);settle();assert.equal(item('UI open',6),1);
        }
        if(name==='Presets') {click(x,y);settle();}
        const selected=item('UI value',slot);
        const trace=sweep(name,x,y,pitch,slot);
        assert.equal(item('UI value',slot),selected);
        const error=Math.max(...trace.map((v,j)=>Math.abs(v-reference[j])));
        run.traces[name]={trace,maxErrorRows:error};
        assert.ok(error<.001,name+' differs from More by '+error+' rows');
        if(name==='Finish') {
            click(181,84);settle();assert.equal(item('UI open',6),0);
            point(-42,70,false);settle();close(item('UI view focus',5),.45);
            click(-42,70);settle();assert.equal(num('Library swatch'),2);
        }
    }
    run.checks.push('Measured row offsets through a two-row skip, an interrupted reverse and a one-row move at 30 Hz. All four examples followed More without changing the selection.');
}

module.exports={apiChecks,galleryChecks,compareListMotion};
