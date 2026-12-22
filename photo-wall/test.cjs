const {chromium}=require('playwright-core');
(async()=>{const b=await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader']});try{
 const p=await b.newPage({viewport:{width:1040,height:780}});const errors=[];p.on('pageerror',e=>errors.push(String(e)));
 await p.goto('file://'+process.cwd()+'/Inspect.html');await p.waitForSelector('button',{timeout:10000});
 if(await p.isChecked('#corner'))throw Error('corner enabled on load')
 for(const i of [0,1,2,3,4,5,6,7,8,9,10,11,12,13]){
 await p.locator('button').nth(i).click();
 if(i===1){
 if(!await p.isChecked('#corner'))throw Error('3078 missing corner')
 await p.waitForSelector('#guides',{state:'visible'})
 await p.locator('#photo').evaluate(x=>x.decode())
 await p.screenshot({path:'/tmp/new3078.png'})
 await p.uncheck('#skin')
 await p.screenshot({path:'/tmp/withoutSheet.png'})
 await p.check('#skin')
 await p.selectOption('#route','old')
 if(!await p.isDisabled('#skin'))throw Error('sheet available for old rail')
 if(!(await p.getAttribute('#guides path','d')).startsWith('M56'))throw Error('first guide missing')
 await p.selectOption('#route','new')
 if(await p.isDisabled('#skin'))throw Error('sheet disabled for revised rail')
 if(!(await p.getAttribute('#guides path','d')).startsWith('M60'))throw Error('latest guide missing')
 }
 if(i===8){
 if(!await p.isChecked('#corner'))throw Error('corner missing')
 await p.screenshot({path:'/tmp/railcorner.png'})
 await p.getByText('Photo 3078',{exact:true}).click()
 await p.waitForSelector('#guides',{state:'visible'})
 await p.screenshot({path:'/tmp/railphoto.png'})
 await p.uncheck('#corner')
 await p.waitForSelector('#guides',{state:'hidden'})
 }
 if(i===7)await p.screenshot({path:"/tmp/fold.png"});if(i<5){await p.locator('#photo').evaluate(x=>x.decode());await p.locator('#blend').evaluate(x=>{x.value=68;x.dispatchEvent(new Event('input'))});await p.screenshot({path:'/tmp/registered'+i+'.png'})}
 }
 for(const id of ['extend','rib','scan','evidence','fill','pipe','wall','shield'])await p.locator('#'+id).click()
 if(errors.length)throw new Error(errors.join());console.log('14 cameras, 5 images, opacity slider and 10 toggles passed')
}finally{await b.close()}})()
