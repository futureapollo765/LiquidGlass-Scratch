/** Interaction tests shared by Studio and the imported sprite.
 * All gestures target the native Scratch blocks. No helper sets control state.
 */
const assert = require('node:assert/strict');

async function galleryChecks(vm, s, run) {
    const {get,num,item,click,key,step,point}=s;
    const settle=()=>step(2,.75);
    click(127,-136);settle();
    assert.equal(get('UI kind')[4],'Search Field');
    assert.equal(get('UI kind')[5],'Hierarchical List');
    click(0,85);settle();
    assert.equal(num('UI text focus'),5);
    for(const c of ['u','n','g','r',' ','2','ArrowLeft','l']) key(c);
    assert.equal(num('Library open'),1);
    assert.equal(num('Library page'),4);
    assert.equal(get('Library filter'),'ungr l');
    assert.equal(get('LG lens profile'),'Liquid','Typing l switched the profile');
    settle();assert.equal(item('UI section',6),0);
    click(101,85);settle();
    assert.equal(get('UI action'),'Clear');
    assert.equal(get('Library filter'),'');
    assert.equal(num('UI text focus'),5);
    for(const c of 'post') key(c);
    settle();
    assert.equal(get('Library filter'),'post');
    assert.equal(item('UI section',6),102);
    key('Enter');settle();assert.equal(num('UI text focus'),0);
    assert.equal(get('UI action'),'Search');
    click(0,-39);settle();
    assert.equal(num('Library folder'),3);
    assert.equal(get('UI action'),'Posters');
    // The magnifier uses Scratch's built-in ask and wait on a separate stack.
    let prompt;
    vm.runtime.once('QUESTION',q=>{prompt=q;});
    click(-135,85);step(3);
    assert.equal(num('UI keyboard'),2);
    assert.equal(prompt,'Search folders');
    vm.runtime.emit('ANSWER','Sketch');
    await new Promise(r=>setImmediate(r));
    step(3);settle();
    assert.equal(num('UI keyboard'),0);
    assert.equal(get('Library filter'),'Sketch');
    assert.equal(item('UI section',6),102);
    click(0,-39);settle();
    assert.equal(num('Library folder'),4);
    click(0,85);settle();click(142,85);settle();
    assert.equal(get('Library filter'),'');
    assert.equal(get('UI action'),'Cancel');
    assert.equal(num('UI text focus'),0);
    assert.equal(item('UI section',6),136);
    click(0,-5);step(2);
    const partial=item('UI unfold',5*64+3);
    assert.ok(partial>0 && partial<1,'Missing expansion animation');
    settle();assert.equal(item('UI section',6),204);
    point(0,-55,true);point(0,42,true);point(0,42,false);settle();
    assert.equal(item('UI indicator',6),68);
    assert.equal(num('Library folder'),4);
    run.checks.push('Typed all four launcher keys, space, number, erase, search and cancel. The native question accepted a mixed-case answer and selected the matching grandchild.');
    click(143,-136);settle();
    key('l');assert.equal(get('LG lens profile'),'EffOnly');
    key('l');assert.equal(get('LG lens profile'),'Liquid');
    assert.deepEqual(get('UI kind').slice(0,3),['Date Picker','Time Picker','Context Menu']);
    click(-94,57);settle();
    assert.equal(num('UI modal'),1);
    click(-68,85);settle();
    assert.equal(num('UI month index'),2026*12);
    click(-79,-9);settle();
    assert.equal(num('Library day'),20270106);
    click(94,57);settle();
    assert.equal(num('UI modal'),2);
    point(93,-51,true);point(93,-19,true,9);point(93,-19,false);settle();
    assert.equal(num('UI draft'),575);assert.equal(num('Library time'),570);
    click(196,56);settle();assert.equal(num('Library time'),575);
    click(0,-10);settle();assert.equal(num('Library done'),1);
    point(0,-10,true);step(2,.55);
    assert.equal(num('UI modal'),3);
    point(0,-105,true);point(0,-105,false);settle();
    assert.equal(num('Library time'),720);assert.equal(num('Library done'),1);
    point(0,-10,true);step(2,.55);point(0,-10,false);settle();
    assert.equal(num('UI modal'),3);
    click(0,-141);settle();
    assert.equal(num('Library time'),570);assert.equal(num('Library day'),20261211);
    assert.equal(num('Library done'),0);
    run.checks.push('Changed day and minutes, used the primary tap, swept to noon and reset the event with a second context gesture.');
    click(159,-136);settle();
    assert.deepEqual(get('UI kind').slice(3,5),['Text Field','Color Well']);
    click(0,67);settle();click(101,67);settle();
    for (const k of 'team sync') key(k);
    click(141,67);settle();
    assert.equal(get('UI action'),'Submit');assert.equal(get('Library name'),'team sync');
    click(0,5);settle();assert.equal(num('UI modal'),5);
    point(-112,-70,true);point(67,-70,true);
    assert.equal(get('UI preview')[4],'#157CFF');
    assert.equal(get('Library tint'),'#26384F');
    point(112,-70,false);settle();
    assert.equal(get('Library tint'),'#9763FF');
    click(0,-60);settle();
    assert.equal(num('Library page'),5);
    assert.equal(get('UI label')[2],'team sync');
    assert.equal(get('matToken')[2],'@#9763FF');
    run.checks.push('Customized the real event title and glass tint. Swatch changes stay in preview until release.');
}

function apiChecks({s,run,call,setup,frame,tap,settle,value,replace}) {
    const {get,num,item,events}=s;
    const label=()=>get('UI label')[0];
    const close=(a,b,tol=.001)=>assert.ok(Math.abs(a-b)<tol,'Expected '+b+', received '+a);
    const field='Search Field',tree='Hierarchical List',date='Date Picker',clock='Time Picker',context='Context Menu';
    const source=()=>get('UI value')[0];
    const text={value:'abcdef',limit:4,width:-245,height:-30,'focused width':310};
    setup(field,text);
    assert.equal(source(),'abcd');
    tap(0,0);assert.equal(num('UI text focus'),1);
    assert.ok(item('w')>245&&item('w')<310);settle();close(item('w'),310);
    for(const k of ['x','erase','z'])call('UI type %s',k);
    frame(0,0,false);
    assert.equal(source(),'abcz');
    tap(82,0);assert.equal(source(),'');
    call('UI type %s','erase');frame(0,0,false);
    assert.equal(source(),'');
    call('UI type %s','0');frame(0,0,false);
    assert.equal(String(source()),'0');
    tap(-213,132);settle();
    assert.equal(num('UI text focus'),0);assert.equal(String(source()),'0');
    const a={id:1,y:60,value:'A'}, b={id:2,y:-60,value:'B'};
    replace([[field,a],[field,b]]);settle();
    tap(0,60);call('UI type %s','1');settle();
    tap(0,-60);call('UI type %s','2');settle();
    assert.deepEqual(get('UI value').slice(0,2),['A1','B2']);
    b.enabled=0;settle();assert.equal(num('UI text focus'),0);
    b.enabled=1;tap(0,-60);assert.equal(num('UI text focus'),2);
    replace([]);settle();assert.equal(num('UI text focus'),0);
    run.checks.push('Field focus transfers, explicit limits, zero, empty erase, outside blur, disabled and removed controls.');
    const forest={height:148,width:300,items:'Projects|>Art|>>Red|>>Blue|>Notes|Misc|>More',expanded:'1',filter:'',value:5};
    setup(tree,forest);
    const sum=()=>item('UI section');
    assert.equal(sum(),136);
    const before=events();
    tap(0,17);frame(0,17,false,.035);
    assert.ok(sum()>136 && sum()<204);
    assert.equal(events(),before);
    settle();assert.equal(sum(),204);
    assert.equal(item('UI ancestor',3),2);
    assert.equal(item('UI row depth',4),2);
    tap(0,-17);assert.equal(value(),3);assert.equal(get('UI action'),'Red');
    const chosen=events();
    frame(0,-50,true);frame(0,80,true);frame(0,80,false);settle();
    assert.equal(item('UI indicator'),68);
    assert.equal(events(),chosen);
    frame(0,45,true);frame(0,-72,true);frame(0,-72,false);settle();
    assert.equal(item('UI indicator'),0);
    forest.filter='moRE';settle();
    assert.equal(sum(),68);assert.equal(item('UI matching',6),1);
    assert.equal(item('UI matching',7),1);
    tap(0,51);settle();assert.equal(sum(),34);
    tap(0,51);settle();assert.equal(sum(),68);
    forest.filter='Blue';settle();
    assert.equal(item('UI first child',2),4);assert.equal(sum(),102);
    tap(0,17);settle();assert.equal(sum(),68);
    forest.filter='missing';settle();assert.equal(sum(),0);
    tap(0,51);assert.equal(events(),chosen);
    forest.filter='';settle();assert.equal(sum(),204);
    forest.expanded='6';settle();assert.equal(sum(),102);
    assert.equal(item('UI expanded rows',1),0);assert.equal(item('UI expanded rows',6),1);
    forest.items='>>>Root|>>Child|>>>>Grandchild|Other';forest.expanded='1|2';settle();
    assert.deepEqual(get('UI row depth').slice(0,4).map(Number),[0,1,2,0]);
    forest.items=Array.from({length:75},(_,j)=>'Row '+j).join('|');
    forest.filter='';settle();assert.equal(item('UI choices'),64);assert.equal(sum(),64*34);
    frame(0,-48,true);frame(0,100,true);frame(0,100,false);settle();
    assert.ok(item('UI indicator')>0&&item('UI indicator')<=sum()-136);
    forest.items='';settle();assert.equal(sum(),0);
    assert.equal(item('UI indicator'),0);
    run.checks.push('Three-level outline, animated disclosure, original leaf index, reverse scroll, filter ancestors, preserved disclosure, malformed depth, empty and 64-row boundaries.');

    const cal={value:19000229,'week start':2,'panel width':310};
    setup(date,cal);assert.equal(value(),19000228);
    cal.value=20000229;settle();assert.equal(value(),20000229);
    assert.equal(label(),'Feb 29, 2000');
    cal.value=20241399;settle();assert.equal(value(),20241231);
    cal.value=20240219;settle();
    tap(0,0);settle();settle();
    assert.equal(num('UI month days'),29);
    assert.equal(num('UI first day'),4);
    assert.equal(num('UI week offset'),3);
    const X=()=>num('UI panel x'),Y=()=>num('UI panel y'),W=()=>num('UI panel w');
    const top=()=>num('UI panel top');
    const nav=offset=>{tap(X()+offset*W(),top()-26);settle();};
    nav(.41);assert.equal(num('UI month days'),28);
    nav(.17);assert.equal(num('UI month days'),29);
    const swipe=(from,to)=>{
        frame(from,Y(),true);frame(to,Y(),true);frame(to,Y(),false);settle();
    };
    swipe(42,-42);assert.equal(num('UI month index'),2023*12+2);
    swipe(-42,42);assert.equal(num('UI month index'),2023*12+1);
    assert.equal(value(),20240219);
    tap(X(),top()-85-4*34);
    assert.equal(value(),20240229);assert.equal(num('UI path'),20240229);
    assert.equal(get('UI action'),'Feb 29, 2024');
    settle();
    cal.value=10101;settle();tap(0,0);settle();
    nav(-.41);
    assert.equal(num('UI month index'),0);
    tap(221,0);settle();assert.equal(value(),10101);
    cal.value=99991231;settle();tap(0,0);settle();
    nav(.04);assert.equal(num('UI month index'),119987);
    nav(.41);assert.equal(num('UI month index'),119987);
    tap(X()-W()/2+1,top()-1);settle();assert.equal(num('UI modal'),0);
    // Independently compare calendar lengths and weekday offsets with UTC
    // for all months at representative century and 400-year boundaries.
    let months=0;
    for (const y of [1582,1600,1700,1800,1900,1999,2000,2024,2100,2400,9999]) {
        for(let m=0;m<12;m++){
            call('UI calendar month %s',(y-1)*12+m);
            assert.equal(num('UI first day'),new Date(Date.UTC(y,m,1)).getUTCDay());
            assert.equal(num('UI month days'),new Date(Date.UTC(y,m+1,0)).getUTCDate());
            months++;
        }
    }
    run.monthsChecked=months;
    run.checks.push('Gregorian weekday and month lengths against UTC, leap-day selection, Monday start, year and month controls, reverse swipe, outside dismissal and bounds for years 1 through 9999.');
    const time={value:697,'minute step':5,'24 hour':0,'panel width':282};
    setup(clock,time);assert.equal(value(),695);assert.equal(label(),'11:35 AM');
    tap(0,0);settle();settle();
    const lane=j=>X()+(j-(num('UI clock columns')+1)/2)*num('UI dial step');
    const mid=()=>num('UI wheel center');
    const row=(col,index)=>tap(lane(col),mid()-32*index);
    const done=()=>tap(X()+W()/2-38,top()-25);
    const cancel=()=>tap(X()-W()/2+38,top()-25);
    row(1,1);assert.equal(num('UI draft'),755);
    assert.ok(item('UI wheel pose')>11&&item('UI wheel pose')<12);
    settle();assert.equal(item('UI wheel pose',3),1);
    row(1,-1);settle();assert.equal(num('UI draft'),695);
    row(3,1);settle();assert.equal(num('UI draft'),1415);
    assert.equal(value(),695);
    cancel();assert.equal(num('UI presenting'),0);assert.equal(value(),695);
    frame(0,0,true);frame(0,0,false);settle();settle();
    assert.equal(num('UI presenting'),1);assert.equal(num('UI draft'),695);
    const drag=(col,dy)=>{
        frame(lane(col),mid(),true);
        frame(lane(col),mid()+dy,true);
        assert.equal(item('UI wheel target',col),Math.round(item('UI wheel pose',col)));
        for(let j=0;j<8;j++)frame(lane(col),mid()+dy,true);
        frame(lane(col),mid()+dy,false);
        settle();
    };
    drag(2,64);assert.equal(num('UI draft'),705);
    drag(2,-32);assert.equal(num('UI draft'),700);
    row(3,1);settle();assert.equal(num('UI draft'),1420);
    done();settle();assert.equal(value(),1420);assert.equal(label(),'11:40 PM');
    time.value=1450;time['24 hour']=1;time['minute step']=7;settle();
    assert.equal(value(),1439);assert.equal(item('UI step'),1);assert.equal(label(),'23:59');
    time['minute step']=15;settle();assert.equal(value(),1425);
    tap(0,0);settle();settle();assert.equal(num('UI clock columns'),2);
    row(1,1);settle();assert.equal(num('UI draft'),45);
    row(2,1);settle();assert.equal(num('UI draft'),0);
    done();settle();assert.equal(value(),0);assert.equal(label(),'00:00');
    run.checks.push('Three independently sprung time wheels, slow drag, midnight and noon rollovers in both directions, minute intervals, cancel, reopen and Done.');
    for (const [kind,x,y] of [[date,167,147],[clock,-172,-147],[context,171,-150]]) {
        setup(kind,{x,y,width:-135,height:-44,'panel width':-480});
        if (kind===context) {
            frame(x,y,true);frame(x,y,true,.31);
            assert.equal(num('UI modal'),0);
            frame(x,y,true,.11);frame(x,y,false);
        } else tap(x,y);
        assert.equal(num('UI modal'),1);
        const first=[X(),Y(),W(),num('UI panel h'),num('UI panel radius')];
        assert.ok(first[2]>135&&first[2]<452);
        for(let j=0;j<8;j++)frame(x,y,false);
        settle();
        const atRest=[X(),Y(),W(),num('UI panel h'),num('UI panel radius')];
        assert.equal(W(),452);
        run.poses.push({kind,first,atRest});
        replace([]);settle();assert.equal(num('UI modal'),0);
        assert.equal(get('UI layer owner').length,0);
    }
    const menu={items:'Open|Copy|Delete',label:'Card',hold:.4,destructive:3,width:212,height:50};
    setup(context,menu);
    tap(0,0);assert.equal(get('UI action'),'Card');assert.equal(num('UI path'),0);
    assert.equal(num('UI modal'),0);
    const sequence=events();
    frame(0,0,true);frame(30,0,true,.5);frame(0,0,false);settle();
    assert.equal(events(),sequence);assert.equal(num('UI modal'),0);
    frame(0,0,true);frame(0,0,true,.31);
    assert.equal(num('UI modal'),0);
    frame(0,0,true,.15);frame(0,0,true,.95);
    assert.equal(num('UI modal'),1);assert.ok(top()<-25);
    const rowY=num('UI row origin')-1.5*num('UI row pitch');
    frame(0,rowY,true);frame(0,rowY,false);
    assert.equal(events(),sequence+1);
    assert.equal(get('UI action'),'Copy');assert.equal(num('UI path'),2);
    assert.equal(num('UI presenting'),0);
    tap(0,0);settle();assert.equal(num('UI modal'),0);
    frame(0,0,true);frame(0,0,true,.7);frame(0,0,false);settle();
    assert.equal(num('UI modal'),1);
    tap(220,130);settle();assert.equal(num('UI modal'),0);assert.equal(events(),sequence+1);
    menu.items='';settle();tap(0,0);assert.equal(events(),sequence+1);
    run.checks.push('Held context preview, movement cancellation, threshold, primary tap, sweep to commit, outside and disabled dismissal. New overlays fit stage corners and disappear on removal.');
    setup('Text Field',{value:'Note',width:210,'focused width':300});
    tap(0,0);call('UI type %s','s');settle();
    tap(116,0);assert.equal(source(),'Notes');assert.equal(get('UI action'),'Submit');
    const palette={items:'#111111|#445566|#AABBCC',value:'#445566',label:'Tint','panel width':288};
    setup('Color Well',palette);
    const old=events();
    tap(0,0);settle();
    assert.equal(num('UI visible rows'),1);
    const chip=i=>X()+(i-3.5)*num('UI swatch step');
    tap(chip(4),top()-61);
    assert.equal(num('UI presenting'),1);
    frame(chip(1),top()-61,true);frame(chip(3),top()-61,true);
    assert.equal(get('UI preview')[0],'#AABBCC');
    frame(219,155,false);settle();
    assert.equal(source(),'#445566');assert.equal(events(),old);
    tap(0,0);settle();tap(chip(3),top()-61);settle();
    assert.equal(source(),'#AABBCC');assert.equal(get('UI path'),'#AABBCC');
    palette.items=Array.from({length:42},(_,j)=>'#'+j.toString(16).padStart(6,'0')).join('|');
    tap(0,0);settle();assert.equal(item('UI choices'),36);
    assert.equal(num('UI visible rows'),6);
    tap(chip(6),top()-61-5*38);settle();assert.equal(source(),'#000023');
    palette.items='';settle();tap(0,0);assert.equal(num('UI modal'),0);
    run.checks.push('Field submission, palette limits, empty final cells, cancellation outside, single color commit and disabled empty palette.');
}

function mixedChecks({s,run,call,frame,tap,settle,replace,byteLength}) {
    const {get, num, mouse} = s;
    // Schedule next to a live filter, one whole page in a single frame.
    // Exercise the original eight slots together, including one existing control.
    mouse(228,170,false);call('LG initialize');
    const controls=[
        ['Search Field',{id:1,x:-114,y:138,width:198,height:44,'focused width':218,value:''}],
        ['Text Field',{id:2,x:116,y:138,width:198,height:44,'focused width':218,value:'Review'}],
        ['Hierarchical List',{id:3,x:-114,y:12,width:206,height:182,items:'Studio|>Artwork|>>Sketches|>>Posters|>Notes|Archive',expanded:'1',value:5,filter:''}],
        ['Date Picker',{id:4,x:116,y:80,width:198,height:44,value:20240229}],
        ['Time Picker',{id:5,x:116,y:20,width:198,height:44,value:575,'minute step':5}],
        ['Context Menu',{id:6,x:116,y:-40,width:198,height:44,label:'Review',items:'Open|Copy|Delete',destructive:3}],
        ['Color Well',{id:7,x:-114,y:-131,width:206,height:44,label:'Accent',value:'#26384F'}],
        ['Stepper',{id:8,x:116,y:-131,width:198,height:44,label:'Copies',value:2}]
    ];
    replace(controls);
    let peak=0;
    const check = () => {
        assert.deepEqual(get('UI kind'),[...controls.map(c=>c[0]),'','','','']);
        assert.deepEqual(get('active').slice(8).map(Number),[0,0,0,0]);
        const bytes=byteLength();
        assert.ok(bytes<5000000,'Mixed scene exceeds 5 MB at '+bytes);
        peak=Math.max(peak,bytes);
    };
    settle();check();
    tap(-114,138);settle();
    assert.equal(num('UI text focus'),1);
    for(const key of 'sket')call('UI type %s',key);
    settle();controls[2][1].filter=get('UI value')[0];settle();check();
    assert.equal(controls[2][1].filter,'sket');
    const original=get('UI value').slice(0,7);
    assert.deepEqual(original.slice(0,2),['sket','Review']);
    // Scratch keeps untouched numeric inputs as strings in the interpreter.
    assert.deepEqual(original.slice(2,5).map(Number),[5,20240229,575]);
    tap(116,80);settle();check();
    assert.equal(num('UI modal'),4);assert.equal(num('UI text focus'),0);
    assert.equal(get('UI value')[3],20240229);
    tap(-227,-170);settle();check();
    assert.equal(num('UI modal'),0);
    tap(116,20);settle();check();
    assert.equal(num('UI modal'),5);
    tap(-227,-170);settle();assert.equal(get('UI value')[4],575);
    frame(116,-40,true);frame(116,-40,true,.65);frame(116,-40,false);settle();check();
    assert.equal(num('UI modal'),6);
    tap(-227,170);settle();assert.equal(num('UI modal'),0);
    tap(-114,-131);settle();check();assert.equal(num('UI modal'),7);
    tap(226,170);settle();assert.equal(num('UI modal'),0);
    tap(190,-131);settle();check();
    assert.equal(get('UI value')[7],3);
    assert.deepEqual(get('UI value').slice(0,7),original);
    run.mixedPeakVmJsonBytes=peak;
    run.checks.push('Seven field controls and a Stepper kept four unused slots inactive. Search focus released to the calendar. Opened and dismissed the time, context and color panels and incremented the Stepper. The other slots retained their values.');
}
module.exports={galleryChecks,apiChecks,mixedChecks};
